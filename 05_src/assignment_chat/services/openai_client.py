import os
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

DEFAULT_BASE_URL = "https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1"

def get_openai_client() -> OpenAI:
    # This resolves to .../05_src/.secrets from .../05_src/assignment_chat/services/openai_client.py
    secrets_path = Path(__file__).resolve().parents[2] / ".secrets"
    env_path = Path(__file__).resolve().parents[2] / ".env"

    load_dotenv(secrets_path)
    load_dotenv(env_path)

    gateway_key = os.getenv("API_GATEWAY_KEY")
    if not gateway_key:
        raise RuntimeError(f"API_GATEWAY_KEY not found after loading: {secrets_path}")

    base_url = os.getenv("OPENAI_BASE_URL", DEFAULT_BASE_URL)

    return OpenAI(
        base_url=base_url,
        api_key="any value",  # required by SDK; auth is via x-api-key header
        default_headers={"x-api-key": gateway_key},
    )