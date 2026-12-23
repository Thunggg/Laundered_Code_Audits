"""
Unified LLM client supporting:
  1. Amazon Bedrock Converse API (`BedrockConverseClient`)
     - Supports `AWS_BEARER_TOKEN_BEDROCK` (Amazon Bedrock API Key / Bearer Token)
       via HTTPS Converse endpoint, OR standard AWS IAM credentials via `boto3`.
  2. OpenAI-compatible HTTP endpoints (`OpenAICompatClient`)
     - Works with OpenAI API, OpenRouter, local vLLM, and local Ollama.

Automatically loads key=value pairs from `<repo_root>/.env` (without overwriting
already-exported environment variables).
"""

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from typing import Dict, List, Optional


_CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_REPO_ROOT = os.path.dirname(_CODE_ROOT)


def load_dotenv(env_path: Optional[str] = None) -> None:
    """Load simple KEY=VALUE lines from .env into os.environ if not already set."""
    path = env_path or os.path.join(_REPO_ROOT, ".env")
    if not os.path.exists(path):
        return
    with open(path, "r", encoding="utf-8") as f:
        for raw in f:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = val


load_dotenv()


class OpenAICompatClient:
    def __init__(
        self,
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        timeout: int = 120,
    ):
        load_dotenv()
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


class BedrockConverseClient:
    """
    Amazon Bedrock Converse API client.

    Supports both:
      - `AWS_BEARER_TOKEN_BEDROCK` (Bedrock API key via `boto3` if supported or direct HTTPS)
      - Standard IAM credentials (`AWS_ACCESS_KEY_ID` / EC2 instance role) via `boto3`
    """

    def __init__(
        self,
        region_name: Optional[str] = None,
        bearer_token: Optional[str] = None,
        timeout: int = 120,
    ):
        load_dotenv()
        self.region_name = (
            region_name
            or os.getenv("AWS_DEFAULT_REGION")
            or os.getenv("AWS_REGION")
            or "us-east-1"
        )
        self.bearer_token = bearer_token or os.getenv("AWS_BEARER_TOKEN_BEDROCK") or os.getenv("BEDROCK_API_KEY")
        self.timeout = timeout
        self._boto_client = None
        self._mode = self._init_mode()

    def _init_mode(self) -> str:
        # Prefer boto3 if available and either IAM creds exist or boto3 handles bearer token
        try:
            import boto3  # type: ignore
            from botocore.config import Config  # type: ignore

            cfg = Config(read_timeout=self.timeout, connect_timeout=30, retries={"max_attempts": 3})
            self._boto_client = boto3.client("bedrock-runtime", region_name=self.region_name, config=cfg)
            # If no IAM credentials and bearer token is set, check whether botocore version supports bearer env
            if self.bearer_token:
                # boto3>=1.39 supports AWS_BEARER_TOKEN_BEDROCK natively, but HTTPS bearer fallback works on any version
                return "boto3_or_bearer_http"
            return "boto3"
        except ImportError:
            if self.bearer_token:
                return "bearer_http"
            raise RuntimeError(
                "Neither `boto3` is installed nor `AWS_BEARER_TOKEN_BEDROCK` is set."
            )

    @staticmethod
    def _to_converse_messages(messages: List[Dict[str, str]]):
        system_blocks = []
        conv_msgs = []
        for msg in messages:
            role = msg.get("role", "user")
            content = msg.get("content", "")
            if role == "system":
                system_blocks.append({"text": content})
            else:
                conv_role = "assistant" if role == "assistant" else "user"
                conv_msgs.append({"role": conv_role, "content": [{"text": content}]})
        return system_blocks, conv_msgs

    def _call_bearer_http(
        self,
        model: str,
        system_blocks: List[Dict[str, str]],
        conv_msgs: List[Dict[str, object]],
        temperature: float,
        max_tokens: int,
    ) -> str:
        if not self.bearer_token:
            raise RuntimeError("AWS_BEARER_TOKEN_BEDROCK is not set for bearer HTTP Bedrock call.")
        encoded_model = urllib.parse.quote(model, safe="")
        url = f"https://bedrock-runtime.{self.region_name}.amazonaws.com/model/{encoded_model}/converse"
        payload: Dict[str, object] = {
            "messages": conv_msgs,
            "inferenceConfig": {
                "maxTokens": max_tokens,
                "temperature": temperature,
            },
        }
        if system_blocks:
            payload["system"] = system_blocks

        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json",
            "Authorization": f"Bearer {self.bearer_token}",
        }
        data = json.dumps(payload).encode("utf-8")
        req = urllib.request.Request(url, data=data, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = json.loads(resp.read().decode("utf-8"))
        except urllib.error.HTTPError as exc:
            err_body = exc.read().decode("utf-8", errors="replace")[:500]
            raise RuntimeError(f"Bedrock HTTP {exc.code}: {err_body}") from exc

        blocks = body.get("output", {}).get("message", {}).get("content", [])
        return "".join(b.get("text", "") for b in blocks if "text" in b)

    def _call_boto3(
        self,
        model: str,
        system_blocks: List[Dict[str, str]],
        conv_msgs: List[Dict[str, object]],
        temperature: float,
        max_tokens: int,
    ) -> str:
        kwargs: Dict[str, object] = {
            "modelId": model,
            "messages": conv_msgs,
            "inferenceConfig": {
                "maxTokens": max_tokens,
                "temperature": temperature,
            },
        }
        if system_blocks:
            kwargs["system"] = system_blocks
        resp = self._boto_client.converse(**kwargs)
        blocks = resp.get("output", {}).get("message", {}).get("content", [])
        return "".join(b.get("text", "") for b in blocks if "text" in b)

    def chat_one(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.0,
        max_tokens: int = 1024,
        retries: int = 3,
    ) -> str:
        system_blocks, conv_msgs = self._to_converse_messages(messages)
        last_err = None
        for attempt in range(retries):
            try:
                if self._mode == "bearer_http":
                    return self._call_bearer_http(model, system_blocks, conv_msgs, temperature, max_tokens)
                if self._mode == "boto3_or_bearer_http":
                    try:
                        return self._call_boto3(model, system_blocks, conv_msgs, temperature, max_tokens)
                    except Exception:
                        return self._call_bearer_http(model, system_blocks, conv_msgs, temperature, max_tokens)
                return self._call_boto3(model, system_blocks, conv_msgs, temperature, max_tokens)
            except Exception as e:
                last_err = e
                time.sleep(min(10, 2 ** attempt))
        raise RuntimeError(f"Bedrock converse failed after {retries} attempts: {last_err}")

    def chat(
        self,
        model: str,
        messages: List[Dict[str, str]],
        temperature: float = 0.0,
        max_tokens: int = 1024,
        n: int = 1,
        retries: int = 3,
    ) -> List[str]:
        return [
            self.chat_one(model, messages, temperature=temperature, max_tokens=max_tokens, retries=retries)
            for _ in range(n)
        ]

    def ping(self, model: str) -> str:
        """Send a minimal 1-token ping to verify Bedrock credentials and model access."""
        return self.chat_one(
            model=model,
            messages=[{"role": "user", "content": "Reply with OK."}],
            temperature=0.0,
            max_tokens=1,
            retries=1,
        )
