from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    # AWS Bedrock settings (uses ~/.aws/credentials automatically)
    aws_region: str = "us-east-1"
    upload_dir: str = str(Path(__file__).parent.parent / "uploads")
    datasets_dir: str = str(Path(__file__).parent.parent.parent / "datasets")
    max_upload_size_mb: int = 50
    # All agents on Sonnet 4 — single model, no split
    claude_model_fast: str = "us.anthropic.claude-sonnet-4-20250514-v1:0"
    claude_model_quality: str = "us.anthropic.claude-sonnet-4-20250514-v1:0"
    max_agent_turns: int = 8

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
