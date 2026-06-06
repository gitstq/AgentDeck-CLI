"""
Agent session model - represents a single AI agent session.
"""

import os
import time
import json
import subprocess
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Optional, List


class AgentType(Enum):
    """Supported AI agent types."""
    CLAUDE_CODE = "claude-code"
    CODEX = "codex"
    CURSOR = "cursor"
    AIDER = "aider"
    COPilot = "copilot"
    CHATGPT_CLI = "chatgpt-cli"
    GEMINI_CLI = "gemini-cli"
    CUSTOM = "custom"


class SessionStatus(Enum):
    """Session lifecycle states."""
    CREATED = "created"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    TERMINATED = "terminated"


@dataclass
class AgentConfig:
    """Configuration for an agent type."""
    name: str
    command: str
    args: List[str] = field(default_factory=list)
    env_vars: dict = field(default_factory=dict)
    working_dir: Optional[str] = None
    icon: str = "🤖"
    color: str = "cyan"
    detect_command: Optional[str] = None  # Command to check if agent is installed


# Built-in agent configurations
AGENT_REGISTRY = {
    AgentType.CLAUDE_CODE: AgentConfig(
        name="Claude Code",
        command="claude",
        args=[],
        icon="🟣",
        color="magenta",
        detect_command="claude --version",
    ),
    AgentType.CODEX: AgentConfig(
        name="OpenAI Codex CLI",
        command="codex",
        args=[],
        icon="🟢",
        color="green",
        detect_command="codex --version",
    ),
    AgentType.CURSOR: AgentConfig(
        name="Cursor",
        command="cursor",
        args=["--cli"],
        icon="🟡",
        color="yellow",
        detect_command="cursor --version",
    ),
    AgentType.AIDER: AgentConfig(
        name="Aider",
        command="aider",
        args=[],
        icon="🔵",
        color="blue",
        detect_command="aider --version",
    ),
    AgentType.COPilot: AgentConfig(
        name="GitHub Copilot CLI",
        command="gh",
        args=["copilot"],
        icon="⬛",
        color="white",
        detect_command="gh copilot --version",
    ),
    AgentType.CHATGPT_CLI: AgentConfig(
        name="ChatGPT CLI",
        command="chatgpt",
        args=[],
        icon="🟠",
        color="bright_green",
        detect_command="chatgpt --version",
    ),
    AgentType.GEMINI_CLI: AgentConfig(
        name="Gemini CLI",
        command="gemini",
        args=[],
        icon="💎",
        color="blue",
        detect_command="gemini --version",
    ),
    AgentType.CUSTOM: AgentConfig(
        name="Custom Agent",
        command="",
        args=[],
        icon="⚙️",
        color="white",
    ),
}


@dataclass
class AgentSession:
    """Represents a single agent session with full lifecycle tracking."""
    session_id: str
    agent_type: AgentType
    name: str
    working_dir: str
    status: SessionStatus = SessionStatus.CREATED
    pid: Optional[int] = None
    created_at: float = field(default_factory=time.time)
    started_at: Optional[float] = None
    stopped_at: Optional[float] = None
    command: str = ""
    args: List[str] = field(default_factory=list)
    env_vars: dict = field(default_factory=dict)
    output_log: str = ""
    error_log: str = ""
    metadata: dict = field(default_factory=dict)
    tab_index: int = 0

    @property
    def uptime(self) -> float:
        """Calculate session uptime in seconds."""
        if self.started_at is None:
            return 0.0
        end = self.stopped_at or time.time()
        return end - self.started_at

    @property
    def uptime_str(self) -> str:
        """Human-readable uptime string."""
        uptime = self.uptime
        if uptime < 60:
            return f"{uptime:.0f}s"
        elif uptime < 3600:
            return f"{uptime / 60:.1f}m"
        else:
            hours = int(uptime // 3600)
            minutes = int((uptime % 3600) // 60)
            return f"{hours}h {minutes}m"

    @property
    def is_alive(self) -> bool:
        """Check if the session process is still running."""
        if self.pid is None:
            return False
        try:
            os.kill(self.pid, 0)
            return True
        except (OSError, ProcessLookupError):
            return False

    @property
    def agent_config(self) -> AgentConfig:
        """Get the agent configuration for this session."""
        return AGENT_REGISTRY.get(self.agent_type, AGENT_REGISTRY[AgentType.CUSTOM])

    def to_dict(self) -> dict:
        """Serialize session to dictionary."""
        data = asdict(self)
        data["agent_type"] = self.agent_type.value
        data["status"] = self.status.value
        return data

    @classmethod
    def from_dict(cls, data: dict) -> "AgentSession":
        """Deserialize session from dictionary."""
        data["agent_type"] = AgentType(data["agent_type"])
        data["status"] = SessionStatus(data["status"])
        return cls(**data)
