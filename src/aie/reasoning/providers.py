"""AI Provider implementations"""

import os
from abc import abstractmethod
from typing import Any, Dict, Optional

from aie.reasoning.engine import AIProvider


class OpenAIProvider(AIProvider):
    """OpenAI GPT provider"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4")
        self._client = None

    def _get_client(self):
        if not self._client:
            try:
                from openai import OpenAI
                self._client = OpenAI(api_key=self.api_key)
            except ImportError:
                raise ImportError("OpenAI package not installed. Run: pip install openai")
        return self._client

    async def complete(self, prompt: str, system: Optional[str] = None) -> str:
        """Generate completion using OpenAI"""
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        response = self._get_client().chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.7,
        )

        return response.choices[0].message.content

    async def analyze(self, knowledge: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze knowledge using OpenAI"""
        import json

        prompt = f"""Analyze this web application knowledge graph and provide insights.

{json.dumps(knowledge, indent=2)}

Provide analysis in JSON format with:
- summary: Brief application summary
- insights: Array of {{
    type: string,
    title: string,
    description: string,
    severity: "low" | "medium" | "high",
    recommendation: string
}}
"""

        result = await self.complete(prompt)
        return {"result": result}


class AnthropicProvider(AIProvider):
    """Anthropic Claude provider"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        self.model = model or os.getenv("ANTHROPIC_MODEL", "claude-3-sonnet-20240229")
        self._client = None

    def _get_client(self):
        if not self._client:
            try:
                from anthropic import Anthropic
                self._client = Anthropic(api_key=self.api_key)
            except ImportError:
                raise ImportError("Anthropic package not installed. Run: pip install anthropic")
        return self._client

    async def complete(self, prompt: str, system: Optional[str] = None) -> str:
        """Generate completion using Anthropic"""
        messages = []
        messages.append({"role": "user", "content": prompt})

        response = self._get_client().messages.create(
            model=self.model,
            max_tokens=1024,
            system=system or "You are a helpful assistant.",
            messages=messages,
        )

        return response.content[0].text

    async def analyze(self, knowledge: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze knowledge using Anthropic"""
        import json

        prompt = f"""Analyze this web application knowledge graph:

{json.dumps(knowledge, indent=2)}

Provide structured insights about this application."""

        result = await self.complete(prompt)
        return {"result": result}


class MiniMaxProvider(AIProvider):
    """MiniMax provider"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.api_key = api_key or os.getenv("MINIMAX_API_KEY")
        self.model = model or os.getenv("MINIMAX_MODEL", "abab6-chat")
        self.group_id = os.getenv("MINIMAX_GROUP_ID")

    async def complete(self, prompt: str, system: Optional[str] = None) -> str:
        """Generate completion using MiniMax"""
        try:
            import requests

            url = "https://api.minimax.chat/v1/text/chatcompletion_pro"
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }

            messages = []
            if system:
                messages.append({"role": "system", "content": system})
            messages.append({"role": "user", "content": prompt})

            data: Dict[str, Any] = {
                "model": self.model,
                "messages": messages,
                "temperature": 0.7,
            }

            if self.group_id:
                data["group_id"] = self.group_id

            response = requests.post(url, headers=headers, json=data, timeout=30)
            response.raise_for_status()

            result = response.json()
            choices = result.get("choices", [{}])
            if choices and len(choices) > 0:
                msgs = choices[0].get("messages", [{}])
                if msgs and len(msgs) > 0:
                    return msgs[0].get("text", "")
            return ""

        except ImportError:
            raise ImportError("requests package required for MiniMax")
        except Exception as e:
            return f"MiniMax API error: {str(e)}"

    async def analyze(self, knowledge: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze knowledge using MiniMax"""
        prompt = f"Analyze this application and provide insights: {knowledge}"
        result = await self.complete(prompt)
        return {"result": result}


class SumoPodProvider(AIProvider):
    """SumoPod provider - OpenAI-compatible API"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        base_url: Optional[str] = None,
    ):
        self.api_key = api_key or os.getenv("SUMOPOD_API_KEY")
        self.model = model or os.getenv("SUMOPOD_MODEL", "gpt-4o-mini")
        self.base_url = base_url or "https://ai.sumopod.com/v1"
        self._client = None

    def _get_client(self):
        if not self._client:
            try:
                from openai import OpenAI
                self._client = OpenAI(
                    api_key=self.api_key,
                    base_url=self.base_url,
                )
            except ImportError:
                raise ImportError("OpenAI package not installed. Run: pip install openai")
        return self._client

    async def complete(self, prompt: str, system: Optional[str] = None) -> str:
        """Generate completion using SumoPod"""
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        response = self._get_client().chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.7,
            max_tokens=1024,
        )

        return response.choices[0].message.content

    async def analyze(self, knowledge: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze knowledge using SumoPod"""
        import json

        prompt = f"""Analyze this web application knowledge graph and provide insights.

{json.dumps(knowledge, indent=2)}

Provide analysis in JSON format with:
- summary: Brief application summary
- insights: Array of {{
    type: string,
    title: string,
    description: string,
    severity: "low" | "medium" | "high",
    recommendation: string
}}
"""

        result = await self.complete(prompt)
        return {"result": result}


def get_provider(name: str, **kwargs) -> AIProvider:
    """Factory to get AI provider by name"""
    providers = {
        "openai": OpenAIProvider,
        "anthropic": AnthropicProvider,
        "minimax": MiniMaxProvider,
        "sumopod": SumoPodProvider,
    }

    if name.lower() not in providers:
        raise ValueError(f"Unknown provider: {name}. Available: {list(providers.keys())}")

    return providers[name.lower()](**kwargs)


def get_default_provider() -> Optional[AIProvider]:
    """Get the default AI provider from environment"""
    provider_name = os.getenv("DEFAULT_AI_PROVIDER")
    if not provider_name:
        return None
    return get_provider(provider_name)


def check_provider_configured(name: str) -> bool:
    """Check if a provider has its required API key configured"""
    key_map = {
        "openai": "OPENAI_API_KEY",
        "anthropic": "ANTHROPIC_API_KEY",
        "minimax": "MINIMAX_API_KEY",
        "sumopod": "SUMOPOD_API_KEY",
    }
    key = key_map.get(name.lower())
    if key is None:
        return False
    value = os.getenv(key)
    return value is not None and value.strip() != ""
