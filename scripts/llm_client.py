"""
Unified LLM client for content generation
Supports OpenAI, Anthropic, DeepSeek with automatic failover
"""

import json
import os
import random
from typing import Optional, Dict, Any
from datetime import datetime

class LLMClient:
    def __init__(self, config_path: str = "config/llm-config.json"):
        with open(config_path) as f:
            self.config = json.load(f)
        self.default_provider = self.config["default_provider"]
        self.routing = self.config["routing"]
        self.stats = {"total_tokens": 0, "total_cost": 0, "calls": 0}

    def _call_openai(self, model: str, prompt: str, temperature: float = 0.7) -> Dict:
        import httpx
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY not set")
        resp = httpx.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": temperature,
                "max_tokens": 4096
            },
            timeout=60
        )
        resp.raise_for_status()
        data = resp.json()
        return {
            "content": data["choices"][0]["message"]["content"],
            "model": data["model"],
            "provider": "openai",
            "usage": {"input": data["usage"]["prompt_tokens"], "output": data["usage"]["completion_tokens"]}
        }

    def _call_anthropic(self, model: str, prompt: str, temperature: float = 0.7) -> Dict:
        import httpx
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY not set")
        resp = httpx.post(
            "https://api.anthropic.com/v1/messages",
            headers={"x-api-key": api_key, "anthropic-version": "2023-06-01", "Content-Type": "application/json"},
            json={
                "model": model,
                "max_tokens": 4096,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": temperature
            },
            timeout=120
        )
        resp.raise_for_status()
        data = resp.json()
        return {
            "content": data["content"][0]["text"],
            "model": data["model"],
            "provider": "anthropic",
            "usage": {"input": data["usage"]["input_tokens"], "output": data["usage"]["output_tokens"]}
        }

    def _call_deepseek(self, model: str, prompt: str, temperature: float = 0.7) -> Dict:
        import httpx
        api_key = os.getenv("DEEPSEEK_API_KEY")
        if not api_key:
            raise ValueError("DEEPSEEK_API_KEY not set")
        resp = httpx.post(
            "https://api.deepseek.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": temperature,
                "max_tokens": 4096
            },
            timeout=60
        )
        resp.raise_for_status()
        data = resp.json()
        return {
            "content": data["choices"][0]["message"]["content"],
            "model": data["model"],
            "provider": "deepseek",
            "usage": {"input": data["usage"]["prompt_tokens"], "output": data["usage"]["completion_tokens"]}
        }

    def complete(self, prompt: str, task: str = "blog_writing", temperature: Optional[float] = None) -> str:
        route = self.routing.get(task, self.routing["blog_writing"])
        provider = route["provider"]
        model = route["model"]
        temp = temperature if temperature is not None else route["temperature"]

        providers_order = [provider, "openai", "anthropic", "deepseek"]
        last_error = None

        for p in providers_order:
            try:
                if p == "openai":
                    result = self._call_openai(model if provider == p else "gpt-4o-mini", prompt, temp)
                elif p == "anthropic":
                    result = self._call_anthropic(model if provider == p else "claude-haiku-3-5", prompt, temp)
                elif p == "deepseek":
                    result = self._call_deepseek(model if provider == p else "deepseek-chat", prompt, temp)
                else:
                    continue

                self.stats["total_tokens"] += result["usage"]["input"] + result["usage"]["output"]
                self.stats["total_cost"] += self._estimate_cost(result)
                self.stats["calls"] += 1
                return result["content"]
            except Exception as e:
                last_error = e
                continue

        raise Exception(f"All providers failed: {last_error}")

    def _estimate_cost(self, result: Dict) -> float:
        rates = {
            "gpt-4o": (2.50, 10.00),
            "gpt-4o-mini": (0.15, 0.60),
            "claude-sonnet-4-5": (3.00, 15.00),
            "claude-haiku-3-5": (0.80, 4.00),
            "deepseek-chat": (0.27, 1.10)
        }
        model = result["model"]
        rate = rates.get(model, rates["gpt-4o-mini"])
        input_tokens = result["usage"]["input"]
        output_tokens = result["usage"]["output"]
        return (input_tokens / 1000 * rate[0] + output_tokens / 1000 * rate[1]) / 100

    def get_stats(self) -> Dict:
        return self.stats
