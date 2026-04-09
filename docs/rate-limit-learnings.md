# Rate Limit Problem & Solution — OctaSense AI

## The Problem

When running the 8-agent pipeline, we consistently hit AWS Bedrock's **tokens-per-minute (TPM)** quota, causing `429 RateLimitError` and `503 ServiceUnavailableError` across all agents.

## Root Cause Analysis

Every API call to Claude sends tokens for:

| Component | Tokens | Notes |
|-----------|--------|-------|
| System prompt | ~200 | Per agent |
| Tool definitions | ~1,500-4,000 | EDA agent had 14 tools = ~4,000 tokens |
| Conversation history | Grows each turn | Tool results accumulate across iterations |
| Max output reserved | 16,000 (original) | Reserved even if unused |

**Original token budget per API call:** ~18,000-25,000 tokens

**With 8 agents × 10-15 iterations each:** 500K-1M+ tokens/minute

**Bedrock Sonnet TPM quota:** Typically 100K-300K

We were exceeding quota within the first 2 agents.

### Compounding factors:
1. **Parallel execution** — Stage 2 ran 3 agents simultaneously = 3x burst
2. **Full tool output** — Correlation matrices, stats dumps sent back untruncated (5000+ chars)
3. **Verbose tool descriptions** — Each tool had 2-3 sentence descriptions
4. **System prompt rebuilt every turn** — Formatting rules appended on each iteration
5. **Agents over-exploring** — Profiler called `get_value_counts` on every categorical column
6. **No retry logic** — First rate limit = agent failure = pipeline failure

## Solutions Applied (7 Layers)

### Layer 1: Reduce tokens per API call

| Change | Before | After | Savings |
|--------|--------|-------|---------|
| max_tokens | 16,000 | 2,048-4,096 | ~12K tokens reserved per call |
| Tool output truncation | Unlimited | 1,500 chars | Prevents history explosion |
| EDA tools | 14 tools | 8 tools | ~2,000 tokens per call |
| Tool descriptions | 2-3 sentences each | 1 sentence each | ~1,500 tokens per call |
| System prompt | Rebuilt every turn | Built once | ~80 tokens × 8 turns per agent |

### Layer 2: Reduce number of API calls

| Change | Before | After |
|--------|--------|-------|
| Max agent turns | 15 | 8 |
| Profiler tool calls | 7+ (every column) | 5 max |
| EDA charts | 10-20 | 6-8 |
| Insights tool calls | 5-8 | 3 max |
| Anomaly tool calls | 6+ with charts | 4 max, no charts |

### Layer 3: Smarter prompts

- System prompts and user messages **aligned** — previously contradicted each other (system said "6-8 charts", user message said "10-15")
- Explicit tool call limits in prompts: "Max 3 tool calls, then IMMEDIATELY call store_insights"
- Last turn drops tools — forces Claude to write summary instead of calling more tools

### Layer 4: Pre-computed context

- 4 sample datasets have cached profiles in `datasets/cache/`
- Domain context passed in user message so agents skip discovery
- Profiler has guaranteed fallback if agent fails to produce summary

### Layer 5: Rate limit handling

- **Exponential backoff retry**: 15s, 30s, 60s, 120s, 240s, 480s (6 retries)
- **BadRequestError** fails immediately (no retry for invalid model/params)
- **InternalServerError** (503) also retried
- User-visible "Rate limited — waiting Xs..." message streamed to UI

### Layer 6: Inter-stage delays

- 2-second pause between pipeline stages
- Prevents burst of parallel agents hitting quota simultaneously

### Layer 7: Model selection (optional)

We implemented a hybrid model approach that can be toggled:

```python
# config.py
claude_model_fast: str = "..."    # For data-heavy agents (profiler, EDA, anomaly, feature)
claude_model_quality: str = "..."  # For quality agents (insights, model rec, business, report)
```

- **All Sonnet** (current): Best quality, works if token budget is managed
- **Hybrid Haiku+Sonnet**: Haiku for data-heavy agents (separate TPM quota), Sonnet for reasoning
- **All Haiku**: Fastest, most generous rate limits, slightly lower quality

Each agent has a `model` property that reads from config — switchable without code changes.

## Results

| Metric | Before | After |
|--------|--------|-------|
| Tokens per API call | ~18,000-25,000 | ~4,000-6,000 |
| API calls per pipeline | ~80-120 | ~30-50 |
| Total tokens per pipeline | ~1M+ | ~150K-250K |
| Rate limit hits | Every run | Rare |
| Pipeline completion | ~20% success | ~95% success |
| Pipeline time (Sonnet) | 5-10 min (with retries) | 2-4 min |

## Key Learnings

1. **Token reservation matters** — `max_tokens` reserves capacity even if unused. Setting it to 16K when you only need 2K wastes quota.
2. **Tool definitions are expensive** — 14 tools × verbose descriptions = 4,000 tokens per call. Trim to essentials.
3. **Conversation history compounds** — Each tool result stays in history. By iteration 8, you're sending 8 tool results + 8 responses. Truncate tool output aggressively.
4. **System prompt + user message must align** — Claude follows the user message more than the system prompt when they conflict.
5. **Parallel execution multiplies burst** — 3 agents in parallel = 3x the TPM hit. Add delays or use separate model quotas.
6. **Pre-computation saves tokens** — Every fact you give the agent upfront is a tool call it doesn't need to make.
7. **Last-turn trick** — Dropping tools on the final iteration forces the model to write text instead of calling more tools. Prevents the "used all turns on tool calls, no summary" problem.
