import os
import socket
import logging
from functools import lru_cache
from openai import AsyncOpenAI
import httpx
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger("llm_client")

OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://genailab.tcs.in/v1")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "sk-Nae1UqI4XTO0HQqBKutnnw")
PRIMARY_MODEL = os.getenv("PRIMARY_MODEL", "azure/genailab-maas-gpt-4o")
FALLBACK_MODEL = os.getenv("FALLBACK_MODEL", "azure/genailab-maas-gpt-4o-mini")
REASONING_MODEL = os.getenv("REASONING_MODEL", "azure_ai/genailab-maas-DeepSeek-R1")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "azure/genailab-maas-text-embedding-3-large")
LLM_TIMEOUT = float(os.getenv("LLM_TIMEOUT", "6.0"))

def is_gateway_reachable() -> bool:
    """
    Fast pre-flight check to determine if the GenAILab LLM gateway is reachable.
    If offline, air-gapped, or sandboxed without network, gracefully returns False
    allowing instantaneous deterministic mock mode without waiting for socket timeouts.
    """
    if os.getenv("MOCK_LLM", "").lower() in ["1", "true", "yes"]:
        return False
    try:
        host = OPENAI_BASE_URL.replace("https://", "").replace("http://", "").split("/")[0]
        port = 443 if "https://" in OPENAI_BASE_URL else 80
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.3)
        s.connect((host, port))
        s.close()
        return True
    except Exception:
        return False

def get_llm_client() -> AsyncOpenAI:
    """
    Returns AsyncOpenAI client with self-signed SSL verification disabled.
    """
    transport = httpx.AsyncHTTPTransport(verify=False)
    client = AsyncOpenAI(
        base_url=OPENAI_BASE_URL,
        api_key=OPENAI_API_KEY,
        http_client=httpx.AsyncClient(transport=transport, verify=False, timeout=LLM_TIMEOUT),
        max_retries=0
    )
    return client
