"""
Session manager - handles creation, lifecycle, and persistence of agent sessions.
"""

import os
import json
import signal
import subprocess
import uuid
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime

from .session import AgentSession, AgentType, SessionStatus, AGENT_REGISTRY


class SessionManager:
    """Manages the full lifecycle of agent sessions."""

    def __init__(self, data_dir: Optional[str] = None):
        self.data_dir = Path(data_dir or os.path.expanduser("~/.agentdeck"))
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.sessions_file = self.data_dir / "sessions.json"
        self.sessions: Dict[str, AgentSession] = {}
        self._load_sessions()

    def _load_sessions(self):
        """Load persisted sessions from disk."""
        if self.sessions_file.exists():
            try:
                data = json.loads(self.sessions_file.read_text(encoding="utf-8"))
                for sid, sdata in data.items():
                    session = AgentSession.from_dict(sdata)
                    # Check if process is still alive
                    if session.status == SessionStatus.RUNNING and not session.is_alive:
                        session.status = SessionStatus.TERMINATED
                        session.stopped_at = datetime.now().timestamp()
                    self.sessions[sid] = session
            except (json.JSONDecodeError, KeyError, ValueError):
                pass

    def _save_sessions(self):
        """Persist sessions to disk."""
        data = {sid: s.to_dict() for sid, s in self.sessions.items()}
        self.sessions_file.write_text(
            json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    def create_session(
        self,
        agent_type: AgentType,
        name: Optional[str] = None,
        working_dir: Optional[str] = None,
        command: Optional[str] = None,
        args: Optional[list] = None,
        env_vars: Optional[dict] = None,
        metadata: Optional[dict] = None,
    ) -> AgentSession:
        """Create a new agent session."""
        config = AGENT_REGISTRY.get(agent_type, AGENT_REGISTRY[AgentType.CUSTOM])
        session_id = str(uuid.uuid4())[:8]

        session = AgentSession(
            session_id=session_id,
            agent_type=agent_type,
            name=name or f"{config.name} #{len(self.sessions) + 1}",
            working_dir=working_dir or os.getcwd(),
            command=command or config.command,
            args=args or config.args,
            env_vars=env_vars or config.env_vars,
            metadata=metadata or {},
            tab_index=len(self.sessions),
        )
        self.sessions[session_id] = session
        self._save_sessions()
        return session

    def start_session(self, session_id: str) -> bool:
        """Start an agent session by spawning its process."""
        session = self.sessions.get(session_id)
        if not session or session.status == SessionStatus.RUNNING:
            return False

        if not session.command:
            return False

        try:
            env = os.environ.copy()
            env.update(session.env_vars)

            proc = subprocess.Popen(
                [session.command] + session.args,
                cwd=session.working_dir,
                env=env,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                start_new_session=True,
            )
            session.pid = proc.pid
            session.status = SessionStatus.RUNNING
            session.started_at = datetime.now().timestamp()
            self._save_sessions()
            return True
        except (OSError, subprocess.SubprocessError) as e:
            session.status = SessionStatus.FAILED
            session.error_log = str(e)
            self._save_sessions()
            return False

    def stop_session(self, session_id: str, force: bool = False) -> bool:
        """Stop a running agent session."""
        session = self.sessions.get(session_id)
        if not session or session.status != SessionStatus.RUNNING:
            return False

        if session.pid is None:
            session.status = SessionStatus.TERMINATED
            session.stopped_at = datetime.now().timestamp()
            self._save_sessions()
            return True

        try:
            sig = signal.SIGKILL if force else signal.SIGTERM
            os.kill(session.pid, sig)
            session.status = SessionStatus.TERMINATED
            session.stopped_at = datetime.now().timestamp()
            self._save_sessions()
            return True
        except (OSError, ProcessLookupError):
            session.status = SessionStatus.TERMINATED
            session.stopped_at = datetime.now().timestamp()
            self._save_sessions()
            return True

    def remove_session(self, session_id: str) -> bool:
        """Remove a session from the manager."""
        if session_id in self.sessions:
            session = self.sessions[session_id]
            if session.status == SessionStatus.RUNNING:
                self.stop_session(session_id, force=True)
            del self.sessions[session_id]
            self._save_sessions()
            return True
        return False

    def get_session(self, session_id: str) -> Optional[AgentSession]:
        """Get a session by ID."""
        return self.sessions.get(session_id)

    def list_sessions(
        self, status_filter: Optional[SessionStatus] = None
    ) -> List[AgentSession]:
        """List all sessions, optionally filtered by status."""
        sessions = list(self.sessions.values())
        if status_filter:
            sessions = [s for s in sessions if s.status == status_filter]
        return sorted(sessions, key=lambda s: s.created_at, reverse=True)

    def get_running_sessions(self) -> List[AgentSession]:
        """Get all currently running sessions."""
        return self.list_sessions(SessionStatus.RUNNING)

    def get_session_stats(self) -> dict:
        """Get aggregate statistics about all sessions."""
        total = len(self.sessions)
        running = sum(1 for s in self.sessions.values() if s.status == SessionStatus.RUNNING)
        completed = sum(1 for s in self.sessions.values() if s.status == SessionStatus.COMPLETED)
        failed = sum(1 for s in self.sessions.values() if s.status == SessionStatus.FAILED)
        terminated = sum(1 for s in self.sessions.values() if s.status == SessionStatus.TERMINATED)

        # Count by agent type
        agent_counts = {}
        for s in self.sessions.values():
            at = s.agent_type.value
            agent_counts[at] = agent_counts.get(at, 0) + 1

        return {
            "total": total,
            "running": running,
            "completed": completed,
            "failed": failed,
            "terminated": terminated,
            "by_agent": agent_counts,
        }

    def detect_available_agents(self) -> Dict[str, bool]:
        """Detect which AI agents are installed on the system."""
        available = {}
        for agent_type, config in AGENT_REGISTRY.items():
            if config.detect_command:
                try:
                    result = subprocess.run(
                        config.detect_command.split(),
                        capture_output=True,
                        timeout=5,
                    )
                    available[agent_type.value] = result.returncode == 0
                except (OSError, subprocess.TimeoutExpired):
                    available[agent_type.value] = False
            else:
                available[agent_type.value] = False
        return available
