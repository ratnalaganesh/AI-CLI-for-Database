"""
Configuration Management
Handles loading and managing configuration settings
"""

import os
import yaml
from typing import Dict, Any
from pathlib import Path

def load_config(config_path: str = None) -> Dict[str, Any]:
    """Load configuration from environment variables and config file"""
    
    config = {}
    
    # Load from environment variables
    config.update(_load_from_env())
    
    # Load from config file if specified
    if config_path and os.path.exists(config_path):
        config.update(_load_from_file(config_path))
    
    # Load from default config file
    default_config_path = Path.home() / '.ai_db_cli' / 'config.yaml'
    if default_config_path.exists():
        config.update(_load_from_file(str(default_config_path)))
    
    # Set defaults for missing values
    config = _set_defaults(config)
    
    return config

def _load_from_env() -> Dict[str, Any]:
    """Load configuration from environment variables"""
    
    env_config = {}
    
    # Google Cloud Configuration
    env_config['GOOGLE_CLOUD_PROJECT_ID'] = os.getenv('GOOGLE_CLOUD_PROJECT_ID')
    env_config['GOOGLE_APPLICATION_CREDENTIALS'] = os.getenv('GOOGLE_APPLICATION_CREDENTIALS')
    
    # Gemini API Configuration
    env_config['GEMINI_API_KEY'] = os.getenv('GEMINI_API_KEY')
    
    # AI Platform Configuration
    env_config['VERTEX_AI_LOCATION'] = os.getenv('VERTEX_AI_LOCATION', 'us-central1')
    env_config['VERTEX_AI_MODEL'] = os.getenv('VERTEX_AI_MODEL', 'gemini-1.5-flash')
    
    # Database Configuration
    env_config['DEFAULT_DB_TYPE'] = os.getenv('DEFAULT_DB_TYPE', 'postgresql')
    env_config['DEFAULT_DB_HOST'] = os.getenv('DEFAULT_DB_HOST', 'localhost')
    env_config['DEFAULT_DB_PORT'] = int(os.getenv('DEFAULT_DB_PORT', '5432'))
    env_config['DEFAULT_DB_NAME'] = os.getenv('DEFAULT_DB_NAME')
    env_config['DEFAULT_DB_USER'] = os.getenv('DEFAULT_DB_USER')
    env_config['DEFAULT_DB_PASSWORD'] = os.getenv('DEFAULT_DB_PASSWORD')
    
    # Google Cloud SQL Configuration
    env_config['CLOUD_SQL_INSTANCE'] = os.getenv('CLOUD_SQL_INSTANCE')
    env_config['CLOUD_SQL_REGION'] = os.getenv('CLOUD_SQL_REGION', 'us-central1')
    
    # CLI Configuration
    env_config['CLI_THEME'] = os.getenv('CLI_THEME', 'default')
    env_config['MAX_RESULTS'] = int(os.getenv('MAX_RESULTS', '1000'))
    env_config['QUERY_TIMEOUT'] = int(os.getenv('QUERY_TIMEOUT', '30'))
    env_config['HISTORY_FILE'] = os.getenv('HISTORY_FILE', '.query_history.json')
    
    # Security Configuration
    env_config['ENABLE_QUERY_VALIDATION'] = os.getenv('ENABLE_QUERY_VALIDATION', 'true').lower() == 'true'
    env_config['ENABLE_SENSITIVE_DATA_DETECTION'] = os.getenv('ENABLE_SENSITIVE_DATA_DETECTION', 'true').lower() == 'true'
    
    return env_config

def _load_from_file(config_path: str) -> Dict[str, Any]:
    """Load configuration from YAML file"""
    
    try:
        with open(config_path, 'r') as file:
            config = yaml.safe_load(file)
            return config or {}
    except (yaml.YAMLError, FileNotFoundError) as e:
        print(f"Warning: Could not load config file {config_path}: {e}")
        return {}

def _set_defaults(config: Dict[str, Any]) -> Dict[str, Any]:
    """Set default values for missing configuration options"""
    
    defaults = {
        'GEMINI_API_KEY': None,
        'VERTEX_AI_LOCATION': 'us-central1',
        'VERTEX_AI_MODEL': 'gemini-1.5-flash',
        'DEFAULT_DB_TYPE': 'postgresql',
        'DEFAULT_DB_HOST': 'localhost',
        'DEFAULT_DB_PORT': 5432,
        'CLI_THEME': 'default',
        'MAX_RESULTS': 1000,
        'QUERY_TIMEOUT': 30,
        'HISTORY_FILE': '.query_history.json',
        'ENABLE_QUERY_VALIDATION': True,
        'ENABLE_SENSITIVE_DATA_DETECTION': True
    }
    
    for key, default_value in defaults.items():
        if key not in config or config[key] is None:
            config[key] = default_value
    
    return config

def save_config(config: Dict[str, Any], config_path: str = None) -> None:
    """Save configuration to file"""
    
    if not config_path:
        config_dir = Path.home() / '.ai_db_cli'
        config_dir.mkdir(exist_ok=True)
        config_path = config_dir / 'config.yaml'
    
    try:
        with open(config_path, 'w') as file:
            yaml.dump(config, file, default_flow_style=False, indent=2)
    except Exception as e:
        print(f"Error saving config to {config_path}: {e}")

def validate_config(config: Dict[str, Any]) -> Dict[str, Any]:
    """Validate configuration and return any issues"""
    
    issues = []
    
    # Check required Google Cloud settings
    if not config.get('GOOGLE_CLOUD_PROJECT_ID'):
        issues.append("GOOGLE_CLOUD_PROJECT_ID is required")
    
    # Check database settings if provided
    if config.get('DEFAULT_DB_NAME') and not config.get('DEFAULT_DB_USER'):
        issues.append("DEFAULT_DB_USER is required when DEFAULT_DB_NAME is set")
    
    if config.get('DEFAULT_DB_NAME') and not config.get('DEFAULT_DB_PASSWORD'):
        issues.append("DEFAULT_DB_PASSWORD is required when DEFAULT_DB_NAME is set")
    
    # Check Cloud SQL settings
    if config.get('CLOUD_SQL_INSTANCE') and not config.get('GOOGLE_CLOUD_PROJECT_ID'):
        issues.append("GOOGLE_CLOUD_PROJECT_ID is required for Cloud SQL connections")
    
    return {
        'valid': len(issues) == 0,
        'issues': issues
    }

def get_config_value(config: Dict[str, Any], key: str, default: Any = None) -> Any:
    """Get configuration value with fallback to default"""
    
    # Check environment variables first
    env_value = os.getenv(key)
    if env_value is not None:
        return env_value
    
    # Check config dictionary
    return config.get(key, default)

def update_config(config: Dict[str, Any], updates: Dict[str, Any]) -> Dict[str, Any]:
    """Update configuration with new values"""
    
    config.update(updates)
    return config 