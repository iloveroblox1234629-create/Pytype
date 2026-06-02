"""
config_manager.py — Configuration load/save for AutoTyper Pro.
"""

import json
import os
from config import CONFIG_FILE, DEFAULT_WPM, DEFAULT_DELAY, DEFAULT_VARIATION, \
    DEFAULT_SPECIAL_KEYS, DEFAULT_BURST_RANGE, DEFAULT_BURST_LENGTH


class ConfigManager:
    """Manages persistent configuration for AutoTyper Pro."""

    def __init__(self, config_file=None):
        self.config_file = config_file or CONFIG_FILE
        self.config = self._load()

    def _load(self):
        """Load configuration from file, or return defaults."""
        try:
            with open(self.config_file, 'r') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return self._defaults()

    def _defaults(self):
        """Return default configuration."""
        return {
            "wpm": DEFAULT_WPM,
            "delay": DEFAULT_DELAY,
            "variation": DEFAULT_VARIATION,
            "special_keys": DEFAULT_SPECIAL_KEYS,
            "burst_range": DEFAULT_BURST_RANGE,
            "burst_length": DEFAULT_BURST_LENGTH,
            "tray": True,
        }

    def save(self):
        """Save current configuration to file."""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception as e:
            print(f"Warning: Could not save config: {e}")

    def get(self, key, default=None):
        """Get a configuration value."""
        return self.config.get(key, default)

    def set(self, key, value):
        """Set a configuration value."""
        self.config[key] = value

    def update(self, updates):
        """Update multiple configuration values."""
        self.config.update(updates)
