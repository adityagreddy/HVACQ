"""
GPT Client for Queriosity
Handles communication with OpenAI API.
"""

import os
from typing import List, Dict, Optional
from openai import OpenAI


class GPTClient:
    """OpenAI GPT client for Queriosity."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "gpt-4o",
        temperature: float = 0.3,
        max_tokens: int = 600
    ):
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens

        self._client = None
        self._initialized = False

        if self.api_key:
            self._initialize_client()

    def _initialize_client(self):
        """Initialize the OpenAI client."""
        try:
            self._client = OpenAI(api_key=self.api_key)
            self._initialized = True
        except Exception as e:
            print(f"Failed to initialize OpenAI client: {e}")
            self._initialized = False

    def set_api_key(self, api_key: str):
        """Set or update the API key."""
        self.api_key = api_key
        self._initialize_client()

    def chat(
        self,
        messages: List[Dict[str, str]],
        system_prompt: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None
    ) -> Optional[str]:
        """
        Send a chat completion request.

        Args:
            messages: List of message dicts with 'role' and 'content'
            system_prompt: Optional system prompt to prepend
            temperature: Override default temperature
            max_tokens: Override default max tokens

        Returns:
            Response text or None if failed
        """
        if not self._initialized:
            return None

        try:
            full_messages = []

            if system_prompt:
                full_messages.append({
                    "role": "system",
                    "content": system_prompt
                })

            full_messages.extend(messages)

            response = self._client.chat.completions.create(
                model=self.model,
                messages=full_messages,
                temperature=temperature or self.temperature,
                max_tokens=max_tokens or self.max_tokens
            )

            return response.choices[0].message.content

        except Exception as e:
            print(f"GPT API error: {e}")
            return None

    def simple_query(
        self,
        user_message: str,
        system_prompt: Optional[str] = None
    ) -> Optional[str]:
        """
        Simple single-turn query.

        Args:
            user_message: The user's message
            system_prompt: Optional system prompt

        Returns:
            Response text or None if failed
        """
        messages = [{"role": "user", "content": user_message}]
        return self.chat(messages, system_prompt=system_prompt)

    @property
    def is_initialized(self) -> bool:
        return self._initialized

    def test_connection(self) -> bool:
        """Test if the API connection works."""
        if not self._initialized:
            return False

        try:
            response = self.simple_query("Say 'connection successful' in exactly two words.")
            return response is not None
        except:
            return False
