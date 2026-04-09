"""
BaseAgent — Abstract foundation for all 6 pipeline agents.

Each agent inherits from BaseAgent and implements:
  - name, system_prompt (properties)
  - get_tools(), get_tool_handlers(), build_user_message(context) (methods)

BaseAgent provides the Claude API tool-use loop via the `run` method.
"""

import asyncio
import json
import traceback
from abc import ABC, abstractmethod
from typing import Any, Callable

import anthropic

from app.config import settings

# Retry config for rate limits
MAX_RETRIES = 6
INITIAL_BACKOFF = 15  # seconds


class BaseAgent(ABC):
    """Base class that runs a Claude API agentic tool-use loop."""

    def __init__(
        self,
        client,
        on_event: Callable,
    ) -> None:
        """
        Args:
            client: An initialized Anthropic or AnthropicBedrock client.
            on_event: Async callback ``await on_event(event_type, data)``
                      used to push SSE events to the frontend.
        """
        self.client = client
        self.on_event = on_event

    # ------------------------------------------------------------------
    # Abstract interface — every agent must implement these
    # ------------------------------------------------------------------

    @property
    def model(self) -> str:
        """Claude model to use. Defaults to fast (Haiku). Override for quality (Sonnet)."""
        return settings.claude_model_fast

    @property
    def max_tokens(self) -> int:
        """Max output tokens per API call. Override in subclasses if needed."""
        return 2048

    @property
    @abstractmethod
    def name(self) -> str:
        """Short identifier for the agent (e.g. ``"data_profiler"``)."""
        ...

    @property
    @abstractmethod
    def system_prompt(self) -> str:
        """System prompt sent to Claude for this agent."""
        ...

    @abstractmethod
    def get_tools(self) -> list[dict[str, Any]]:
        """Return tool definitions in Claude API format.

        Each dict has keys: ``name``, ``description``, ``input_schema``.
        """
        ...

    @abstractmethod
    def get_tool_handlers(self) -> dict[str, Callable]:
        """Return a mapping of tool name -> async handler function.

        Handler signature::

            async def handler(input_data: dict, context: dict, results: dict) -> str
        """
        ...

    @abstractmethod
    def build_user_message(self, context: dict) -> str:
        """Build the initial user message from the pipeline context."""
        ...

    # ------------------------------------------------------------------
    # Main agentic loop
    # ------------------------------------------------------------------

    async def run(self, context: dict) -> dict:
        """Execute the agent's tool-use loop and return accumulated results.

        Args:
            context: Shared pipeline context (dataset path, previous results, etc.)

        Returns:
            Dictionary of results produced by this agent's tool calls,
            including a ``"summary"`` key with Claude's final text.
        """
        tools = self.get_tools()
        handlers = self.get_tool_handlers()
        user_message = self.build_user_message(context)

        messages: list[dict[str, Any]] = [
            {"role": "user", "content": user_message},
        ]
        results: dict[str, Any] = {}
        response = None

        max_turns = settings.max_agent_turns

        all_text_blocks: list[str] = []  # Collect ALL text across iterations

        # Build system prompt once (not per-turn)
        full_system = self.system_prompt + (
            "\n\nFORMATTING: Use bullet lists, not tables. Bold key numbers. "
            "Keep paragraphs under 3 sentences. Be concise."
        )

        for _iteration in range(max_turns):
            # On last iteration, don't offer tools — force a summary
            is_last_turn = _iteration == max_turns - 1
            current_tools = [] if is_last_turn else tools

            # ---- Call Claude (non-streaming) with retry on rate limit ----
            response = None
            for attempt in range(MAX_RETRIES):
                try:
                    create_kwargs = {
                        "model": self.model,
                        "max_tokens": self.max_tokens,
                        "system": full_system,
                        "messages": messages,
                    }
                    if current_tools:
                        create_kwargs["tools"] = current_tools
                    response = self.client.messages.create(**create_kwargs)
                    break  # success
                except anthropic.BadRequestError:
                    raise  # Invalid model, bad params — fail immediately, don't retry
                except (anthropic.RateLimitError, anthropic.InternalServerError):
                    wait = INITIAL_BACKOFF * (2 ** attempt)
                    if attempt == MAX_RETRIES - 1:
                        raise Exception(
                            f"Agent {self.name} failed after {MAX_RETRIES} retries due to rate limiting"
                        )
                    await self.on_event("reasoning", {
                        "agent": self.name,
                        "text": f"\n*Rate limited — waiting {wait}s before retry ({attempt + 1}/{MAX_RETRIES})...*\n",
                    })
                    await asyncio.sleep(wait)
            if response is None:
                raise Exception(f"Agent {self.name}: no response received")

            # ---- Emit any text blocks as "reasoning" events ----
            for block in response.content:
                if block.type == "text" and block.text:
                    all_text_blocks.append(block.text)
                    await self.on_event("reasoning", {
                        "agent": self.name,
                        "text": block.text,
                    })

            # ---- Check stop condition ----
            if response.stop_reason == "end_turn":
                break

            # ---- Extract tool_use blocks ----
            tool_use_blocks = [
                block for block in response.content if block.type == "tool_use"
            ]

            if not tool_use_blocks:
                # No tool calls and not end_turn — nothing more to do.
                break

            # ---- Append the assistant message (full content) ----
            messages.append({"role": "assistant", "content": response.content})

            # ---- Execute each tool call ----
            tool_results: list[dict[str, Any]] = []

            for tool_block in tool_use_blocks:
                tool_name = tool_block.name
                tool_input = tool_block.input

                handler = handlers.get(tool_name)
                if handler is None:
                    output = f"Error: unknown tool '{tool_name}'"
                else:
                    try:
                        output = await handler(tool_input, context, results)
                    except Exception:
                        output = f"Error executing {tool_name}: {traceback.format_exc()}"

                # Emit a tool_result event with truncated output
                truncated = (
                    output[:500] + "..." if len(output) > 500 else output
                )
                await self.on_event("tool_result", {
                    "agent": self.name,
                    "tool": tool_name,
                    "output": truncated,
                })

                # Truncate tool output sent back to Claude to control token usage
                max_tool_output = 1500
                tool_output = output if len(output) <= max_tool_output else output[:max_tool_output] + "\n... [truncated]"

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": tool_block.id,
                    "content": tool_output,
                })

            # ---- Append tool results as user message ----
            messages.append({"role": "user", "content": tool_results})

        # ---- Extract summary: use the LAST text block (which is the final summary)
        #      but fall back to all collected text if no final summary ----
        if response is not None:
            final_parts = [
                block.text for block in response.content
                if block.type == "text" and block.text
            ]
            if final_parts:
                results["summary"] = "\n".join(final_parts)
            elif all_text_blocks:
                # Agent ran out of turns but produced text along the way
                results["summary"] = "\n".join(all_text_blocks)
            else:
                results["summary"] = ""

        return results
