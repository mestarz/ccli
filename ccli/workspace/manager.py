import os
import yaml
import json
from pathlib import Path
from ccli.config.default_settings import DEFAULT_CONFIG

class Workspace:
    """Manages the CCLI workspace, including configuration and data files."""

    def __init__(self, path=None):
        self._path = self._find_workspace(path)
        if not self._path:
            raise FileNotFoundError("CCLI workspace (.ccli) not found.")
        
        self._config = None
        self._securities = None

    @staticmethod
    def _find_workspace(start_path=None):
        """Find the .ccli workspace directory by searching up from the current directory."""
        current_dir = Path(start_path) if start_path else Path.cwd()
        while current_dir != current_dir.parent:
            workspace_dir = current_dir / '.ccli'
            if workspace_dir.is_dir():
                return workspace_dir
            current_dir = current_dir.parent
        return None

    @property
    def path(self):
        return self._path

    @property
    def config_path(self):
        return self.path / 'config.yml'

    @property
    def securities_path(self):
        return self.path / 'securities.json'

    @property
    def db_path(self):
        return self.path / 'cache.db'

    @property
    def config(self):
        if self._config is None:
            self._config = self.load_config()
        return self._config

    @property
    def securities(self):
        if self._securities is None:
            self._securities = self.load_securities()
        return self._securities

    def load_config(self):
        """Load the workspace configuration."""
        with open(self.config_path, 'r') as f:
            return yaml.safe_load(f)

    def save_config(self):
        """Save the current configuration back to config.yml."""
        with open(self.config_path, 'w') as f:
            yaml.dump(self.config, f, default_flow_style=False, sort_keys=False)

    def load_securities(self):
        """Load the securities watchlist."""
        with open(self.securities_path, 'r') as f:
            return json.load(f)

    def save_securities(self):
        """Save the current watchlist back to securities.json."""
        with open(self.securities_path, 'w') as f:
            json.dump(self.securities, f, indent=2)
            
    # Quant Model Helpers
    def add_quant_model(self, name, model_type, scene, params):
        model = {
            "name": name,
            "type": model_type,
            "scene": scene,
            "params": params
        }
        self.config['quant_models'].append(model)
        self.save_config()

    def remove_quant_model(self, name):
        self.config['quant_models'] = [
            m for m in self.config['quant_models'] if m['name'] != name
        ]
        self.save_config()
        
    def get_quant_model(self, name):
        for model in self.config.get('quant_models', []):
            if model['name'] == name:
                return model
        return None

    # Securities Watchlist Helpers
    def add_security(self, security_type, symbol):
        if security_type not in self.securities:
            self.securities[security_type] = []
        if symbol not in self.securities[security_type]:
            self.securities[security_type].append(symbol)
            self.save_securities()

    def remove_security(self, security_type, symbol):
        if symbol in self.securities.get(security_type, []):
            self.securities[security_type].remove(symbol)
            self.save_securities()


def init_workspace(path_str):
    """Initialize a new workspace at the given path."""
    path = Path(path_str)
    if not path.exists():
        path.mkdir(parents=True)
    
    config_path = path / 'config.yml'
    if not config_path.exists():
        with open(config_path, 'w') as f:
            yaml.dump(DEFAULT_CONFIG, f, default_flow_style=False, sort_keys=False)

    securities_path = path / 'securities.json'
    if not securities_path.exists():
        with open(securities_path, 'w') as f:
            json.dump({"stock": [], "crypto": []}, f, indent=2)

    db_path = path / 'cache.db'
    if not db_path.exists():
        from ccli.db.connection import get_db_connection
        from ccli.db.schema import DB_SCHEMA
        conn = get_db_connection(db_path)
        conn.executescript(DB_SCHEMA)
        conn.close()

    return path
