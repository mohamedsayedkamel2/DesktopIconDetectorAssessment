import json
import os

class AppConfigManager:
    def __init__(self, config_path="apps_config.json"):
        self.config_path = os.path.expanduser(config_path)
        self._load_config()

    def _load_config(self):
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"Config file not found: {self.config_path}")
        with open(self.config_path, "r", encoding="utf-8") as f:
            self._config = json.load(f)

    def get_app_config(self, app_name):
        if app_name not in self._config:
            raise ValueError(f"App '{app_name}' not found in config")
        return self._config[app_name]