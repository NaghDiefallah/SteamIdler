import json
import os
import threading
import logging
from typing import Any, Dict

# Configure logging for the logic layer
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Managers")

class BaseManager:
    """Handles thread-safe, atomic JSON operations."""
    def __init__(self, filename: str, default_data: Any):
        # Path resolution: Ensures data is stored in a 'data' folder relative to project root
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        self.path = os.path.join(base_dir, "data", filename)
        self.default_data = default_data
        self._lock = threading.Lock()
        
        os.makedirs(os.path.dirname(self.path), exist_ok=True)

    def _safe_save(self, data: Any):
        """Atomic write to prevent file corruption during crashes."""
        with self._lock:
            temp_path = f"{self.path}.tmp"
            try:
                with open(temp_path, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=4)
                os.replace(temp_path, self.path)
            except Exception as e:
                logger.error(f"Failed to save {self.path}: {e}")

    def _safe_load(self) -> Any:
        """Loads data with a guaranteed fallback to default_data."""
        if not os.path.exists(self.path):
            return self.default_data
        
        with self._lock:
            try:
                with open(self.path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                logger.warning(f"Corrupt file {self.path}. Resetting to defaults.")
                return self.default_data

class SettingsManager(BaseManager):
    """Manages application configuration with key-based access."""
    def __init__(self):
        # Fixed Key: Use 'max_idlers' to match your main.py call
        defaults = {
            "theme": "vanta_black",
            "max_idlers": 32,
            "auto_save": True,
            "portable_mode": True
        }
        super().__init__("settings.json", defaults)
        self.config = self._safe_load()

    def get(self, key: str, fallback=None) -> Any:
        """Returns setting value. Uses internal default if key is missing."""
        val = self.config.get(key)
        if val is None:
            return self.default_data.get(key, fallback)
        return val

    def update(self, key: str, value: Any):
        """Updates a setting and persists to disk immediately."""
        self.config[key] = value
        self._safe_save(self.config)

class SessionManager(BaseManager):
    """Handles saving and restoring active AppID sessions."""
    def __init__(self):
        super().__init__("session.json", {"active_ids": []})

    def persist_session(self, workers: Dict):
        """Saves current worker IDs. Matches main.py call."""
        data = {
            "active_ids": list(workers.keys()),
            "timestamp": os.times()[4]
        }
        self._safe_save(data)

    def restore_session(self) -> Dict:
        """Loads the last session. Matches main.py call."""
        return self._safe_load()