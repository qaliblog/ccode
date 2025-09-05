"""
Configuration management for CCode
"""

import os
import yaml
from pathlib import Path
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from dotenv import load_dotenv

load_dotenv()

class APIConfig(BaseModel):
    """Configuration for a single API"""
    name: str
    api_key: str
    base_url: Optional[str] = None
    model: Optional[str] = None
    max_tokens: Optional[int] = None
    temperature: Optional[float] = None
    rpm_limit: Optional[int] = None
    enabled: bool = True

class GeminiConfig(BaseModel):
    """Configuration for Gemini API cycling"""
    apis: List[APIConfig] = Field(default_factory=list)
    cycle_on_rpm_limit: bool = True
    retry_delay: int = 60  # seconds
    max_retries: int = 3

class Config(BaseModel):
    """Main configuration class"""
    gemini: GeminiConfig = Field(default_factory=GeminiConfig)
    openai: Optional[APIConfig] = None
    anthropic: Optional[APIConfig] = None
    default_provider: str = "gemini"
    max_context_length: int = 8192
    output_format: str = "markdown"
    theme: str = "cursor"

class ConfigManager:
    """Manages configuration loading and saving"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = Path(config_path or os.path.expanduser("~/.ccode/config.yaml"))
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        self._config: Optional[Config] = None
    
    def load_config(self) -> Config:
        """Load configuration from file or environment"""
        if self._config is not None:
            return self._config
        
        if self.config_path.exists():
            with open(self.config_path, 'r') as f:
                data = yaml.safe_load(f) or {}
        else:
            data = {}
        
        # Load from environment variables
        env_config = self._load_from_env()
        data.update(env_config)
        
        self._config = Config(**data)
        return self._config
    
    def _load_from_env(self) -> Dict[str, Any]:
        """Load configuration from environment variables"""
        config = {}
        
        # Gemini APIs
        gemini_apis = []
        i = 1
        while True:
            api_key = os.getenv(f"GEMINI_API_KEY_{i}")
            if not api_key:
                break
            
            gemini_apis.append({
                "name": f"gemini-{i}",
                "api_key": api_key,
                "rpm_limit": int(os.getenv(f"GEMINI_RPM_LIMIT_{i}", "60")),
                "enabled": True
            })
            i += 1
        
        # Fallback to single GEMINI_API_KEY
        if not gemini_apis and os.getenv("GEMINI_API_KEY"):
            gemini_apis.append({
                "name": "gemini-default",
                "api_key": os.getenv("GEMINI_API_KEY"),
                "rpm_limit": int(os.getenv("GEMINI_RPM_LIMIT", "60")),
                "enabled": True
            })
        
        if gemini_apis:
            config["gemini"] = {"apis": gemini_apis}
        
        # OpenAI
        if os.getenv("OPENAI_API_KEY"):
            config["openai"] = {
                "name": "openai",
                "api_key": os.getenv("OPENAI_API_KEY"),
                "base_url": os.getenv("OPENAI_BASE_URL"),
                "model": os.getenv("OPENAI_MODEL", "gpt-4"),
                "rpm_limit": int(os.getenv("OPENAI_RPM_LIMIT", "500")),
                "enabled": True
            }
        
        # Anthropic
        if os.getenv("ANTHROPIC_API_KEY"):
            config["anthropic"] = {
                "name": "anthropic",
                "api_key": os.getenv("ANTHROPIC_API_KEY"),
                "model": os.getenv("ANTHROPIC_MODEL", "claude-3-sonnet-20240229"),
                "rpm_limit": int(os.getenv("ANTHROPIC_RPM_LIMIT", "50")),
                "enabled": True
            }
        
        return config
    
    def save_config(self, config: Config) -> None:
        """Save configuration to file"""
        with open(self.config_path, 'w') as f:
            yaml.dump(config.dict(), f, default_flow_style=False)
    
    def get_config(self) -> Config:
        """Get current configuration"""
        return self.load_config()

# Global config manager instance
config_manager = ConfigManager()