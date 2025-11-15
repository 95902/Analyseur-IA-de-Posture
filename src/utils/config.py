"""
Configuration management for Golf Swing Analyzer
"""

import os
import yaml
from pathlib import Path
from typing import Any, Dict
from dotenv import load_dotenv


class Config:
    """Configuration loader and manager"""

    def __init__(self, config_path: str = None):
        """
        Initialize configuration

        Args:
            config_path: Path to config.yaml file
        """
        # Load environment variables
        load_dotenv()

        # Determine config path
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / "config" / "config.yaml"

        self.config_path = Path(config_path)
        self._config = self._load_config()

    def _load_config(self) -> Dict[str, Any]:
        """Load configuration from YAML file"""
        if not self.config_path.exists():
            raise FileNotFoundError(f"Config file not found: {self.config_path}")

        with open(self.config_path, 'r') as f:
            config = yaml.safe_load(f)

        return config

    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value by dot-notation key

        Args:
            key: Configuration key (e.g., 'mediapipe.model_complexity')
            default: Default value if key not found

        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self._config

        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default

        return value

    def get_env(self, key: str, default: Any = None) -> Any:
        """
        Get environment variable

        Args:
            key: Environment variable name
            default: Default value if not found

        Returns:
            Environment variable value
        """
        return os.getenv(key, default)

    @property
    def app(self) -> Dict[str, Any]:
        """Get app configuration"""
        return self._config.get('app', {})

    @property
    def mediapipe(self) -> Dict[str, Any]:
        """Get MediaPipe configuration"""
        return self._config.get('mediapipe', {})

    @property
    def video(self) -> Dict[str, Any]:
        """Get video processing configuration"""
        return self._config.get('video', {})

    @property
    def posture(self) -> Dict[str, Any]:
        """Get posture analysis configuration"""
        return self._config.get('posture', {})

    @property
    def swing(self) -> Dict[str, Any]:
        """Get swing analysis configuration"""
        return self._config.get('swing', {})

    @property
    def scoring(self) -> Dict[str, Any]:
        """Get scoring configuration"""
        return self._config.get('scoring', {})

    @property
    def ml_models(self) -> Dict[str, Any]:
        """Get ML models configuration"""
        return self._config.get('ml_models', {})

    @property
    def visualization(self) -> Dict[str, Any]:
        """Get visualization configuration"""
        return self._config.get('visualization', {})

    @property
    def api(self) -> Dict[str, Any]:
        """Get API configuration"""
        return self._config.get('api', {})

    @property
    def database(self) -> Dict[str, Any]:
        """Get database configuration"""
        return self._config.get('database', {})

    @property
    def paths(self) -> Dict[str, Any]:
        """Get storage paths configuration"""
        return self._config.get('paths', {})


# Global config instance
config = Config()
