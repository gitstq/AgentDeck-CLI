"""
Utility functions for AgentDeck-CLI.
"""

import os
import sys
import json
import time
from pathlib import Path
from typing import Optional, Dict, Any


def get_config_path() -> Path:
    """Get the configuration directory path."""
    return Path(os.path.expanduser("~/.agentdeck"))


def ensure_config_dir() -> Path:
    """Ensure configuration directory exists."""
    config_dir = get_config_path()
    config_dir.mkdir(parents=True, exist_ok=True)
    return config_dir


def load_config() -> Dict[str, Any]:
    """Load user configuration from disk."""
    config_file = get_config_path() / "config.json"
    if config_file.exists():
        try:
            return json.loads(config_file.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            pass
    return get_default_config()


def save_config(config: Dict[str, Any]):
    """Save user configuration to disk."""
    config_file = get_config_path() / "config.json"
    ensure_config_dir()
    config_file.write_text(
        json.dumps(config, indent=2, ensure_ascii=False), encoding="utf-8"
    )


def get_default_config() -> Dict[str, Any]:
    """Get default configuration."""
    return {
        "default_agent": "claude-code",
        "auto_start": False,
        "data_dir": None,
        "log_level": "INFO",
        "theme": "default",
        "custom_agents": {},
        "max_sessions": 50,
        "session_timeout": 3600,
    }


def format_bytes(size: int) -> str:
    """Format byte size to human-readable string."""
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.1f} {unit}"
        size /= 1024
    return f"{size:.1f} TB"


def is_terminal_interactive() -> bool:
    """Check if running in an interactive terminal."""
    return sys.stdin.isatty() and sys.stdout.isatty()


def safe_path(path: str) -> str:
    """Sanitize a file path to prevent path traversal."""
    return os.path.realpath(os.path.expanduser(path))


def timestamp() -> str:
    """Get current timestamp string."""
    return time.strftime("%Y-%m-%d %H:%M:%S")


def session_summary_text(session_data: Dict) -> str:
    """Generate a one-line summary of a session."""
    status = session_data.get("status", "unknown")
    name = session_data.get("name", "unnamed")
    agent = session_data.get("agent_type", "custom")
    pid = session_data.get("pid", "-")
    return f"[{status}] {name} ({agent}) PID:{pid}"
