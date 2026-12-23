"""
Unified OpenAI-compatible LLM client.
Works seamlessly with:
  - OpenAI API      (OPENAI_BASE_URL=https://api.openai.com/v1)
  - OpenRouter      (OPENAI_BASE_URL=https://openrouter.ai/api/v1)
  - Local vLLM      (OPENAI_BASE_URL=http://localhost:8000/v1)
  - Local Ollama    (OPENAI_BASE_URL=http://localhost:11434/v1)
Uses only Python stdlib (`urllib.request`) so it has zero mandatory dependencies.
"""

import json
import os
import time
import urllib.request
from typing import Dict, List, Optional


class OpenAICompatClient:
    def __init__(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        timeout: int = 120,
    ):
        self.base_url = (base_url or os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")).rstrip("/")
        self.api_key = api_key or os.getenv("OPENAI_API_KEY", "EMPTY")
        self.timeout = timeout

    def chat(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.0,
        max_tokens: int = 1024,
        n: int = 1,
        retries: int = 3,
    ) -> List[str]:
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        payload = {
            "model": model,
            "messages": messages,
            "temperature": temperature,
            "max_tokens": max_tokens,
            "n": n,
        }
        data = json.dumps(payload).encode("utf-8")

        last_err = None
        for attempt in range(retries):
            try:
                req = urllib.request.Request(url, data=data, headers=headers, method="POST")
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    body = json.loads(resp.read().decode("utf-8"))
                return [choice["message"]["content"] for choice in body["choices"]]
            except Exception as e:
                last_err = e
                time.sleep(min(10, 2 ** attempt))
        raise RuntimeError(f"LLM API call failed after {retries} attempts: {last_err}")
