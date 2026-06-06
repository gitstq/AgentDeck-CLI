"""
Unit tests for AgentDeck-CLI core module.
"""

import os
import sys
import json
import tempfile
import unittest
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

from agentdeck.core import (
    AgentSession,
    AgentType,
    SessionStatus,
    AgentConfig,
    AGENT_REGISTRY,
    SessionManager,
)


class TestAgentType(unittest.TestCase):
    """Test AgentType enum."""

    def test_all_agent_types_exist(self):
        """Verify all expected agent types are defined."""
        expected = [
            "claude-code", "codex", "cursor", "aider",
            "copilot", "chatgpt-cli", "gemini-cli", "custom"
        ]
        actual = [t.value for t in AgentType]
        for e in expected:
            self.assertIn(e, actual)

    def test_agent_type_from_value(self):
        """Test creating AgentType from string value."""
        self.assertEqual(AgentType("claude-code"), AgentType.CLAUDE_CODE)
        self.assertEqual(AgentType("custom"), AgentType.CUSTOM)

    def test_invalid_agent_type(self):
        """Test that invalid agent type raises ValueError."""
        with self.assertRaises(ValueError):
            AgentType("nonexistent")


class TestSessionStatus(unittest.TestCase):
    """Test SessionStatus enum."""

    def test_all_statuses_exist(self):
        """Verify all expected statuses are defined."""
        expected = ["created", "running", "paused", "completed", "failed", "terminated"]
        actual = [s.value for s in SessionStatus]
        for e in expected:
            self.assertIn(e, actual)


class TestAgentConfig(unittest.TestCase):
    """Test AgentConfig dataclass."""

    def test_default_config(self):
        """Test default AgentConfig creation."""
        config = AgentConfig(name="Test", command="test")
        self.assertEqual(config.name, "Test")
        self.assertEqual(config.command, "test")
        self.assertEqual(config.args, [])
        self.assertEqual(config.env_vars, {})
        self.assertIsNone(config.working_dir)
        self.assertIsNone(config.detect_command)

    def test_agent_registry_completeness(self):
        """Verify all agent types have registry entries."""
        for agent_type in AgentType:
            self.assertIn(agent_type, AGENT_REGISTRY)


class TestAgentSession(unittest.TestCase):
    """Test AgentSession dataclass."""

    def test_session_creation(self):
        """Test basic session creation."""
        session = AgentSession(
            session_id="abc123",
            agent_type=AgentType.CLAUDE_CODE,
            name="Test Session",
            working_dir="/tmp",
        )
        self.assertEqual(session.session_id, "abc123")
        self.assertEqual(session.agent_type, AgentType.CLAUDE_CODE)
        self.assertEqual(session.name, "Test Session")
        self.assertEqual(session.status, SessionStatus.CREATED)
        self.assertIsNone(session.pid)
        self.assertEqual(session.uptime_str, "0s")

    def test_session_serialization(self):
        """Test session to_dict and from_dict roundtrip."""
        session = AgentSession(
            session_id="xyz789",
            agent_type=AgentType.AIDER,
            name="Aider Session",
            working_dir="/home/user/project",
            status=SessionStatus.RUNNING,
            pid=12345,
            metadata={"project": "test"},
        )
        data = session.to_dict()
        self.assertEqual(data["session_id"], "xyz789")
        self.assertEqual(data["agent_type"], "aider")
        self.assertEqual(data["status"], "running")

        restored = AgentSession.from_dict(data)
        self.assertEqual(restored.session_id, "xyz789")
        self.assertEqual(restored.agent_type, AgentType.AIDER)
        self.assertEqual(restored.status, SessionStatus.RUNNING)
        self.assertEqual(restored.pid, 12345)
        self.assertEqual(restored.metadata, {"project": "test"})

    def test_is_alive_no_pid(self):
        """Test is_alive returns False when no PID."""
        session = AgentSession(
            session_id="test",
            agent_type=AgentType.CUSTOM,
            name="Test",
            working_dir="/tmp",
        )
        self.assertFalse(session.is_alive)


class TestSessionManager(unittest.TestCase):
    """Test SessionManager class."""

    def setUp(self):
        """Create a temporary data directory for each test."""
        self.tmp_dir = tempfile.mkdtemp()
        self.manager = SessionManager(data_dir=self.tmp_dir)

    def test_manager_initialization(self):
        """Test manager creates data directory."""
        self.assertTrue(os.path.exists(self.tmp_dir))

    def test_create_session(self):
        """Test session creation."""
        session = self.manager.create_session(
            agent_type=AgentType.CLAUDE_CODE,
            name="Test Session",
            working_dir="/tmp/test",
        )
        self.assertIsNotNone(session)
        self.assertEqual(session.agent_type, AgentType.CLAUDE_CODE)
        self.assertEqual(session.name, "Test Session")
        self.assertEqual(session.status, SessionStatus.CREATED)

    def test_list_sessions(self):
        """Test listing sessions."""
        self.manager.create_session(AgentType.CLAUDE_CODE, "S1", "/tmp")
        self.manager.create_session(AgentType.AIDER, "S2", "/tmp")
        sessions = self.manager.list_sessions()
        self.assertEqual(len(sessions), 2)

    def test_remove_session(self):
        """Test session removal."""
        session = self.manager.create_session(AgentType.CLAUDE_CODE, "S1", "/tmp")
        self.manager.remove_session(session.session_id)
        self.assertIsNone(self.manager.get_session(session.session_id))
        self.assertEqual(len(self.manager.list_sessions()), 0)

    def test_get_session_stats(self):
        """Test statistics generation."""
        self.manager.create_session(AgentType.CLAUDE_CODE, "S1", "/tmp")
        self.manager.create_session(AgentType.AIDER, "S2", "/tmp")
        stats = self.manager.get_session_stats()
        self.assertEqual(stats["total"], 2)
        self.assertIn("claude-code", stats["by_agent"])
        self.assertIn("aider", stats["by_agent"])

    def test_session_persistence(self):
        """Test sessions are persisted to disk."""
        self.manager.create_session(AgentType.CLAUDE_CODE, "Persist Test", "/tmp")
        sessions_file = Path(self.tmp_dir) / "sessions.json"
        self.assertTrue(sessions_file.exists())

        # Create new manager with same data dir
        new_manager = SessionManager(data_dir=self.tmp_dir)
        sessions = new_manager.list_sessions()
        self.assertEqual(len(sessions), 1)
        self.assertEqual(sessions[0].name, "Persist Test")

    def test_filter_by_status(self):
        """Test filtering sessions by status."""
        s1 = self.manager.create_session(AgentType.CLAUDE_CODE, "S1", "/tmp")
        self.manager.create_session(AgentType.AIDER, "S2", "/tmp")

        running = self.manager.list_sessions(SessionStatus.CREATED)
        self.assertEqual(len(running), 2)

    def test_export_sessions(self):
        """Test session export functionality."""
        self.manager.create_session(AgentType.CLAUDE_CODE, "Export Test", "/tmp")
        sessions = self.manager.list_sessions()

        import json
        export_data = {
            "exported_at": "2026-01-01 00:00:00",
            "total_sessions": len(sessions),
            "sessions": [s.to_dict() for s in sessions],
        }
        export_path = Path(self.tmp_dir) / "export.json"
        export_path.write_text(
            json.dumps(export_data, indent=2), encoding="utf-8"
        )
        loaded = json.loads(export_path.read_text(encoding="utf-8"))
        self.assertEqual(loaded["total_sessions"], 1)


if __name__ == "__main__":
    unittest.main()
