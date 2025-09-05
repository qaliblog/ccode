"""
API Manager for handling multiple AI providers with cycling and rate limiting
"""

import asyncio
import time
from typing import Dict, List, Optional, Any, AsyncGenerator
from dataclasses import dataclass
from datetime import datetime, timedelta
import httpx
import google.generativeai as genai
import openai
import anthropic
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from .config import APIConfig, GeminiConfig, Config

@dataclass
class APIUsage:
    """Track API usage for rate limiting"""
    requests: int = 0
    last_reset: datetime = None
    rpm_limit: int = 60
    
    def __post_init__(self):
        if self.last_reset is None:
            self.last_reset = datetime.now()
    
    def can_make_request(self) -> bool:
        """Check if we can make a request within RPM limits"""
        now = datetime.now()
        if now - self.last_reset >= timedelta(minutes=1):
            self.requests = 0
            self.last_reset = now
        
        return self.requests < self.rpm_limit
    
    def record_request(self):
        """Record a request"""
        self.requests += 1

class APIError(Exception):
    """Base API error"""
    pass

class RateLimitError(APIError):
    """Rate limit exceeded error"""
    pass

class APIManager:
    """Manages multiple AI APIs with cycling and rate limiting"""
    
    def __init__(self, config: Config):
        self.config = config
        self.usage_trackers: Dict[str, APIUsage] = {}
        self.current_gemini_index = 0
        self.gemini_apis: List[APIConfig] = []
        self._setup_apis()
    
    def _setup_apis(self):
        """Setup API clients"""
        # Setup Gemini APIs
        if self.config.gemini.apis:
            self.gemini_apis = [api for api in self.config.gemini.apis if api.enabled]
            for api in self.gemini_apis:
                self.usage_trackers[api.name] = APIUsage(rpm_limit=api.rpm_limit or 60)
        
        # Setup OpenAI
        if self.config.openai and self.config.openai.enabled:
            openai.api_key = self.config.openai.api_key
            if self.config.openai.base_url:
                openai.api_base = self.config.openai.base_url
            self.usage_trackers["openai"] = APIUsage(
                rpm_limit=self.config.openai.rpm_limit or 500
            )
        
        # Setup Anthropic
        if self.config.anthropic and self.config.anthropic.enabled:
            self.anthropic_client = anthropic.Anthropic(
                api_key=self.config.anthropic.api_key
            )
            self.usage_trackers["anthropic"] = APIUsage(
                rpm_limit=self.config.anthropic.rpm_limit or 50
            )
    
    def _get_next_gemini_api(self) -> Optional[APIConfig]:
        """Get next available Gemini API in cycle"""
        if not self.gemini_apis:
            return None
        
        # Find next available API
        for _ in range(len(self.gemini_apis)):
            api = self.gemini_apis[self.current_gemini_index]
            usage = self.usage_trackers[api.name]
            
            if usage.can_make_request():
                return api
            
            # Move to next API
            self.current_gemini_index = (self.current_gemini_index + 1) % len(self.gemini_apis)
        
        return None
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        retry=retry_if_exception_type((RateLimitError, httpx.RequestError))
    )
    async def _call_gemini(self, api: APIConfig, messages: List[Dict[str, str]], **kwargs) -> str:
        """Call Gemini API with retry logic"""
        usage = self.usage_trackers[api.name]
        
        if not usage.can_make_request():
            raise RateLimitError(f"Rate limit exceeded for {api.name}")
        
        try:
            genai.configure(api_key=api.api_key)
            model = genai.GenerativeModel(api.model or "gemini-pro")
            
            # Convert messages to Gemini format
            prompt = self._messages_to_prompt(messages)
            
            response = model.generate_content(prompt)
            usage.record_request()
            
            return response.text
        
        except Exception as e:
            if "quota" in str(e).lower() or "rate" in str(e).lower():
                raise RateLimitError(f"Rate limit exceeded for {api.name}: {e}")
            raise APIError(f"Gemini API error: {e}")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        retry=retry_if_exception_type((RateLimitError, httpx.RequestError))
    )
    async def _call_openai(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Call OpenAI API with retry logic"""
        usage = self.usage_trackers["openai"]
        
        if not usage.can_make_request():
            raise RateLimitError("Rate limit exceeded for OpenAI")
        
        try:
            client = openai.AsyncOpenAI(api_key=self.config.openai.api_key)
            
            response = await client.chat.completions.create(
                model=self.config.openai.model or "gpt-4",
                messages=messages,
                max_tokens=kwargs.get("max_tokens", self.config.openai.max_tokens),
                temperature=kwargs.get("temperature", self.config.openai.temperature or 0.7)
            )
            
            usage.record_request()
            return response.choices[0].message.content
        
        except Exception as e:
            if "rate" in str(e).lower() or "quota" in str(e).lower():
                raise RateLimitError(f"Rate limit exceeded for OpenAI: {e}")
            raise APIError(f"OpenAI API error: {e}")
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=4, max=10),
        retry=retry_if_exception_type((RateLimitError, httpx.RequestError))
    )
    async def _call_anthropic(self, messages: List[Dict[str, str]], **kwargs) -> str:
        """Call Anthropic API with retry logic"""
        usage = self.usage_trackers["anthropic"]
        
        if not usage.can_make_request():
            raise RateLimitError("Rate limit exceeded for Anthropic")
        
        try:
            # Convert messages to Anthropic format
            system_message = ""
            user_messages = []
            
            for msg in messages:
                if msg["role"] == "system":
                    system_message = msg["content"]
                else:
                    user_messages.append(msg)
            
            response = await self.anthropic_client.messages.create(
                model=self.config.anthropic.model or "claude-3-sonnet-20240229",
                max_tokens=kwargs.get("max_tokens", 4000),
                temperature=kwargs.get("temperature", 0.7),
                system=system_message,
                messages=user_messages
            )
            
            usage.record_request()
            return response.content[0].text
        
        except Exception as e:
            if "rate" in str(e).lower() or "quota" in str(e).lower():
                raise RateLimitError(f"Rate limit exceeded for Anthropic: {e}")
            raise APIError(f"Anthropic API error: {e}")
    
    def _messages_to_prompt(self, messages: List[Dict[str, str]]) -> str:
        """Convert messages to a single prompt for Gemini"""
        prompt_parts = []
        for msg in messages:
            role = msg["role"]
            content = msg["content"]
            if role == "system":
                prompt_parts.append(f"System: {content}")
            elif role == "user":
                prompt_parts.append(f"User: {content}")
            elif role == "assistant":
                prompt_parts.append(f"Assistant: {content}")
        
        return "\n\n".join(prompt_parts)
    
    async def generate_response(
        self, 
        messages: List[Dict[str, str]], 
        provider: Optional[str] = None,
        **kwargs
    ) -> str:
        """Generate response using the specified provider or auto-select"""
        provider = provider or self.config.default_provider
        
        if provider == "gemini":
            return await self._generate_with_gemini_cycling(messages, **kwargs)
        elif provider == "openai" and self.config.openai and self.config.openai.enabled:
            return await self._call_openai(messages, **kwargs)
        elif provider == "anthropic" and self.config.anthropic and self.config.anthropic.enabled:
            return await self._call_anthropic(messages, **kwargs)
        else:
            raise APIError(f"Provider {provider} not available or not configured")
    
    async def _generate_with_gemini_cycling(
        self, 
        messages: List[Dict[str, str]], 
        **kwargs
    ) -> str:
        """Generate response using Gemini with cycling"""
        if not self.gemini_apis:
            raise APIError("No Gemini APIs configured")
        
        last_error = None
        
        for attempt in range(self.config.gemini.max_retries):
            api = self._get_next_gemini_api()
            
            if api is None:
                if self.config.gemini.cycle_on_rpm_limit:
                    # All APIs are rate limited, wait and retry
                    await asyncio.sleep(self.config.gemini.retry_delay)
                    continue
                else:
                    raise RateLimitError("All Gemini APIs are rate limited")
            
            try:
                return await self._call_gemini(api, messages, **kwargs)
            
            except RateLimitError as e:
                last_error = e
                # Move to next API
                self.current_gemini_index = (self.current_gemini_index + 1) % len(self.gemini_apis)
                continue
            
            except APIError as e:
                last_error = e
                # Move to next API
                self.current_gemini_index = (self.current_gemini_index + 1) % len(self.gemini_apis)
                continue
        
        raise last_error or APIError("Failed to generate response after all retries")
    
    async def stream_response(
        self, 
        messages: List[Dict[str, str]], 
        provider: Optional[str] = None,
        **kwargs
    ) -> AsyncGenerator[str, None]:
        """Stream response from the API"""
        # For now, we'll simulate streaming by yielding chunks
        # In a real implementation, you'd use the streaming APIs
        response = await self.generate_response(messages, provider, **kwargs)
        
        # Split response into chunks for streaming effect
        words = response.split()
        chunk_size = 5
        
        for i in range(0, len(words), chunk_size):
            chunk = " ".join(words[i:i + chunk_size])
            if i + chunk_size < len(words):
                chunk += " "
            yield chunk
            await asyncio.sleep(0.1)  # Simulate streaming delay