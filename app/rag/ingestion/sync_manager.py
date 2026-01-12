import json
import os
from typing import Dict

STATE_FILE = "sync_state.json"

class SyncManager:
    def __init__(self, state_dir: str):
        self.state_path = os.path.join(state_dir, STATE_FILE)
        self.state = self._load_state()

    def _load_state(self) -> Dict[str, str]:
        if os.path.exists(self.state_path):
            try:
                with open(self.state_path, 'r') as f:
                    return json.load(f)
            except Exception:
                return {} 
        return {}

    def get_last_updated(self, table_name: str):
        return self.state.get(table_name)

    def update_state(self, table_name: str, last_updated: str):
        if last_updated:
            self.state[table_name] = str(last_updated)
            self._save_state()

    def _save_state(self):
        with open(self.state_path, 'w') as f:
            json.dump(self.state, f, indent=2)
