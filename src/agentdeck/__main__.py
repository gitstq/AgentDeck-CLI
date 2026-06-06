#!/usr/bin/env python3
"""
AgentDeck-CLI - Lightweight Terminal AI Agent Session Manager
轻量级终端AI Agent会话管理器

Usage:
    agentdeck              Launch interactive TUI dashboard
    agentdeck list         List all sessions
    agentdeck new          Create a new session (interactive)
    agentdeck start <id>   Start a session by ID
    agentdeck stop <id>    Stop a session by ID
    agentdeck kill <id>    Force kill a session by ID
    agentdeck remove <id>  Remove a session
    agentdeck info <id>    Show session details
    agentdeck detect       Detect available AI agents
    agentdeck export       Export sessions to JSON
    agentdeck stats        Show session statistics
    agentdeck version      Show version info
    agentdeck help         Show help message
"""

import sys
import os

# Add src to path for development
src_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "src")
if os.path.exists(src_dir):
    sys.path.insert(0, src_dir)

from agentdeck import __version__
from agentdeck.core import SessionManager, AgentType, SessionStatus
from agentdeck.ui import Dashboard
from agentdeck.utils import load_config, ensure_config_dir


def cmd_list(manager: SessionManager, args):
    """List all sessions."""
    sessions = manager.list_sessions()
    if not sessions:
        print("  No sessions found.")
        return

    print(f"\n  📋 AgentDeck Sessions ({len(sessions)} total)\n")
    print(f"  {'ID':<10} {'Agent':<22} {'Name':<30} {'Status':<12} {'PID':<8} {'Uptime':<10}")
    print(f"  {'─' * 10} {'─' * 22} {'─' * 30} {'─' * 12} {'─' * 8} {'─' * 10}")

    for s in sessions:
        config = s.agent_config
        print(
            f"  {s.session_id:<10} {config.icon} {config.name:<20} "
            f"{s.name:<30} {s.status.value:<12} "
            f"{str(s.pid or '-'):<8} {s.uptime_str:<10}"
        )
    print()


def cmd_new(manager: SessionManager, args):
    """Create a new session via command line."""
    import argparse
    parser = argparse.ArgumentParser(prog="agentdeck new")
    parser.add_argument("-t", "--type", default="claude-code",
                        help="Agent type (claude-code, codex, aider, cursor, custom)")
    parser.add_argument("-n", "--name", default=None, help="Session name")
    parser.add_argument("-d", "--dir", default=None, help="Working directory")
    parser.add_argument("-c", "--command", default=None, help="Custom command")
    parser.add_argument("--start", action="store_true", help="Start immediately")
    parsed = parser.parse_args(args)

    try:
        agent_type = AgentType(parsed.type)
    except ValueError:
        print(f"  ❌ Unknown agent type: {parsed.type}")
        print(f"  Available: {', '.join(t.value for t in AgentType)}")
        return

    session = manager.create_session(
        agent_type=agent_type,
        name=parsed.name,
        working_dir=parsed.dir,
        command=parsed.command,
    )

    print(f"  ✅ Session created: {session.name} [{session.session_id}]")

    if parsed.start:
        success = manager.start_session(session.session_id)
        if success:
            print(f"  🚀 Session started (PID: {session.pid})")
        else:
            print(f"  ❌ Failed to start session")


def cmd_start(manager: SessionManager, args):
    """Start a session."""
    if not args:
        print("  ❌ Please provide a session ID")
        return
    success = manager.start_session(args[0])
    if success:
        session = manager.get_session(args[0])
        print(f"  🚀 Session started: {session.name} (PID: {session.pid})")
    else:
        print(f"  ❌ Failed to start session {args[0]}")


def cmd_stop(manager: SessionManager, args):
    """Stop a session gracefully."""
    if not args:
        print("  ❌ Please provide a session ID")
        return
    success = manager.stop_session(args[0], force=False)
    if success:
        print(f"  ✅ Session stopped: {args[0]}")
    else:
        print(f"  ❌ Failed to stop session {args[0]}")


def cmd_kill(manager: SessionManager, args):
    """Force kill a session."""
    if not args:
        print("  ❌ Please provide a session ID")
        return
    success = manager.stop_session(args[0], force=True)
    if success:
        print(f"  🔪 Session killed: {args[0]}")
    else:
        print(f"  ❌ Failed to kill session {args[0]}")


def cmd_remove(manager: SessionManager, args):
    """Remove a session."""
    if not args:
        print("  ❌ Please provide a session ID")
        return
    success = manager.remove_session(args[0])
    if success:
        print(f"  🗑️ Session removed: {args[0]}")
    else:
        print(f"  ❌ Failed to remove session {args[0]}")


def cmd_info(manager: SessionManager, args):
    """Show session details."""
    if not args:
        print("  ❌ Please provide a session ID")
        return
    session = manager.get_session(args[0])
    if not session:
        print(f"  ❌ Session not found: {args[0]}")
        return

    config = session.agent_config
    print(f"\n  📋 Session Details\n")
    print(f"  ID:           {session.session_id}")
    print(f"  Name:         {session.name}")
    print(f"  Agent:        {config.icon} {config.name}")
    print(f"  Type:         {session.agent_type.value}")
    print(f"  Status:       {session.status.value}")
    print(f"  PID:          {session.pid or 'N/A'}")
    print(f"  Uptime:       {session.uptime_str}")
    print(f"  Working Dir:  {session.working_dir}")
    print(f"  Command:      {session.command} {' '.join(session.args)}")
    print(f"  Is Alive:     {'Yes' if session.is_alive else 'No'}")
    print()


def cmd_detect(manager: SessionManager, args):
    """Detect available AI agents."""
    available = manager.detect_available_agents()
    print("\n  🔍 Detected AI Agents\n")
    for agent_type, config in AGENT_REGISTRY.items():
        is_avail = available.get(agent_type.value, False)
        status = "✅" if is_avail else "❌"
        print(f"  {status} {config.icon} {config.name:<25} [{agent_type.value}]")
    print()


def cmd_export(manager: SessionManager, args):
    """Export sessions to JSON."""
    sessions = manager.list_sessions()
    if not sessions:
        print("  ⚠️ No sessions to export")
        return

    import json
    export_data = {
        "exported_at": __import__("time").strftime("%Y-%m-%d %H:%M:%S"),
        "total_sessions": len(sessions),
        "sessions": [s.to_dict() for s in sessions],
    }

    export_path = manager.data_dir / "sessions_export.json"
    export_path.write_text(
        json.dumps(export_data, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"  ✅ Exported {len(sessions)} sessions to: {export_path}")


def cmd_stats(manager: SessionManager, args):
    """Show session statistics."""
    stats = manager.get_session_stats()
    print("\n  📊 Session Statistics\n")
    print(f"  Total:      {stats['total']}")
    print(f"  Running:    {stats['running']}")
    print(f"  Completed:  {stats['completed']}")
    print(f"  Failed:     {stats['failed']}")
    print(f"  Terminated: {stats['terminated']}")
    if stats["by_agent"]:
        print("\n  By Agent:")
        for at, count in sorted(stats["by_agent"].items(), key=lambda x: -x[1]):
            config = AGENT_REGISTRY.get(
                AgentType(at), AGENT_REGISTRY[AgentType.CUSTOM]
            )
            print(f"    {config.icon} {config.name:<22} {count}")
    print()


def cmd_version(args):
    """Show version info."""
    print(f"  🦞 AgentDeck-CLI v{__version__}")
    print(f"  Lightweight Terminal AI Agent Session Manager")


def cmd_help(args=None):
    """Show help message."""
    print(__doc__)


def main():
    """Main entry point."""
    # Ensure config directory exists
    ensure_config_dir()
    config = load_config()

    # Initialize session manager
    manager = SessionManager(data_dir=config.get("data_dir"))

    # Parse command
    args = sys.argv[1:]
    if not args:
        # Launch interactive dashboard
        try:
            dashboard = Dashboard(manager)
            dashboard.run()
        except KeyboardInterrupt:
            print("\n\n  🦞 AgentDeck-CLI - Interrupted. Goodbye!\n")
        return

    command = args[0].lower()
    sub_args = args[1:]

    commands = {
        "list": cmd_list,
        "ls": cmd_list,
        "new": cmd_new,
        "create": cmd_new,
        "start": cmd_start,
        "run": cmd_start,
        "stop": cmd_stop,
        "kill": cmd_kill,
        "remove": cmd_remove,
        "rm": cmd_remove,
        "delete": cmd_remove,
        "info": cmd_info,
        "show": cmd_info,
        "detect": cmd_detect,
        "check": cmd_detect,
        "export": cmd_export,
        "stats": cmd_stats,
        "stat": cmd_stats,
        "version": cmd_version,
        "v": cmd_version,
        "--version": cmd_version,
        "help": cmd_help,
        "--help": cmd_help,
        "-h": cmd_help,
    }

    handler = commands.get(command)
    if handler:
        if command in ("version", "--version", "v", "help", "--help", "-h"):
            handler(sub_args)
        else:
            handler(manager, sub_args)
    else:
        print(f"  ❌ Unknown command: {command}")
        print(f"  Run 'agentdeck help' for available commands")


if __name__ == "__main__":
    main()
