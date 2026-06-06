"""
TUI Dashboard - Rich-based terminal user interface for AgentDeck.
"""

import os
import time
from typing import List, Optional, Dict

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.layout import Layout
from rich.text import Text
from rich.columns import Columns
from rich.box import ROUNDED, HEAVY
from rich.prompt import Prompt, Confirm
from rich import box

from ..core.session import AgentSession, AgentType, SessionStatus, AGENT_REGISTRY
from ..core.manager import SessionManager


# Status display configuration
STATUS_STYLES = {
    SessionStatus.CREATED: ("⬜", "dim white"),
    SessionStatus.RUNNING: ("🟢", "bold green"),
    SessionStatus.PAUSED: ("🟡", "bold yellow"),
    SessionStatus.COMPLETED: ("✅", "bold cyan"),
    SessionStatus.FAILED: ("🔴", "bold red"),
    SessionStatus.TERMINATED: ("⬛", "dim"),
}


class Dashboard:
    """Rich-based TUI dashboard for managing agent sessions."""

    def __init__(self, manager: SessionManager):
        self.console = Console()
        self.manager = manager
        self.running = True
        self.current_filter: Optional[SessionStatus] = None

    def clear(self):
        """Clear the terminal screen."""
        os.system("clear" if os.name != "nt" else "cls")

    def render_header(self):
        """Render the dashboard header."""
        stats = self.manager.get_session_stats()
        header_text = Text()
        header_text.append("🦞 AgentDeck-CLI", style="bold magenta")
        header_text.append("  ", style="default")
        header_text.append(f"v1.0.0", style="dim")
        header_text.append("  |  ", style="dim")
        header_text.append(f"Sessions: ", style="default")
        header_text.append(f"{stats['running']}", style="bold green")
        header_text.append("/", style="default")
        header_text.append(f"{stats['total']}", style="bold")

        panel = Panel(
            header_text,
            box=box.DOUBLE_EDGE,
            style="magenta",
            padding=(0, 2),
        )
        self.console.print(panel)

    def render_sessions_table(self, sessions: List[AgentSession]):
        """Render the sessions table."""
        if not sessions:
            self.console.print(
                Panel(
                    "[dim]No sessions found. Press [bold cyan]'n'[/] to create a new session.[/dim]",
                    box=ROUNDED,
                    style="dim",
                )
            )
            return

        table = Table(
            title="📋 Active Sessions",
            box=ROUNDED,
            show_lines=True,
            title_style="bold cyan",
            header_style="bold white",
            border_style="cyan",
        )
        table.add_column("#", style="dim", width=3, justify="center")
        table.add_column("ID", style="bold", width=8)
        table.add_column("Agent", width=18)
        table.add_column("Name", width=28)
        table.add_column("Status", width=12, justify="center")
        table.add_column("PID", width=6, justify="right")
        table.add_column("Uptime", width=8, justify="right")
        table.add_column("Working Dir", width=30, overflow="ellipsis")

        for i, session in enumerate(sessions, 1):
            icon, style = STATUS_STYLES.get(session.status, ("❓", "default"))
            config = session.agent_config

            status_text = Text()
            status_text.append(icon, style=style)
            status_text.append(f" {session.status.value}", style=style)

            agent_text = Text()
            agent_text.append(f"{config.icon} ", style="default")
            agent_text.append(config.name, style=f"bold {config.color}")

            table.add_row(
                str(i),
                session.session_id,
                agent_text,
                session.name,
                status_text,
                str(session.pid or "-"),
                session.uptime_str,
                session.working_dir,
            )

        self.console.print(table)

    def render_stats_panel(self):
        """Render the statistics summary panel."""
        stats = self.manager.get_session_stats()

        # Agent type distribution
        agent_lines = []
        for agent_type, count in sorted(stats["by_agent"].items(), key=lambda x: -x[1]):
            config = AGENT_REGISTRY.get(
                AgentType(agent_type), AGENT_REGISTRY[AgentType.CUSTOM]
            )
            bar = "█" * count
            agent_lines.append(
                f"  {config.icon} {config.name:<20} {bar} {count}"
            )

        agent_text = "\n".join(agent_lines) if agent_lines else "  [dim]No sessions yet[/dim]"

        stats_content = Text()
        stats_content.append("📊 Session Statistics\n\n", style="bold cyan")
        stats_content.append(f"  Total:     {stats['total']}\n", style="default")
        stats_content.append(f"  Running:   {stats['running']}\n", style="green")
        stats_content.append(f"  Completed: {stats['completed']}\n", style="cyan")
        stats_content.append(f"  Failed:    {stats['failed']}\n", style="red")
        stats_content.append(f"  Terminated:{stats['terminated']}\n\n", style="dim")
        stats_content.append("🔧 Agent Distribution\n\n", style="bold cyan")
        stats_content.append(agent_text, style="default")

        self.console.print(Panel(stats_content, box=ROUNDED, border_style="cyan", title="📈 Overview"))

    def render_available_agents(self):
        """Show which agents are available on the system."""
        available = self.manager.detect_available_agents()

        lines = []
        for agent_type, config in AGENT_REGISTRY.items():
            is_avail = available.get(agent_type.value, False)
            status = "✅" if is_avail else "❌"
            name = config.name
            lines.append(f"  {status} {config.icon} {name:<25} [{agent_type.value}]")

        content = "\n".join(lines)
        self.console.print(
            Panel(content, box=ROUNDED, border_style="green", title="🔍 Detected Agents")
        )

    def render_help(self):
        """Render the help panel."""
        help_text = """
[bold cyan]🦞 AgentDeck-CLI - Keyboard Shortcuts[/bold cyan]

[bold]Navigation:[/bold]
  [cyan]d[/] / [cyan]D[/]     Dashboard view (default)
  [cyan]s[/] / [cyan]S[/]     Statistics view
  [cyan]a[/] / [cyan]A[/]     Available agents detection
  [cyan]r[/] / [cyan]R[/]     Refresh / Reload sessions

[bold]Session Management:[/bold]
  [cyan]n[/] / [cyan]N[/]     New session (create)
  [cyan]k[/] / [cyan]K[/]     Kill session (stop)
  [cyan]x[/] / [cyan]X[/]     Remove session (delete)
  [cyan]i[/] / [cyan]I[/]     Session info (details)

[bold]Filter:[/bold]
  [cyan]f[/] / [cyan]F[/]     Filter by status
  [cyan]0[/]             Show all (clear filter)

[bold]General:[/bold]
  [cyan]e[/] / [cyan]E[/]     Export sessions to JSON
  [cyan]h[/] / [cyan]?[/]     Show this help
  [cyan]q[/] / [cyan]Q[/]     Quit AgentDeck
"""
        self.console.print(Panel(help_text, box=ROUNDED, border_style="yellow", title="📖 Help"))

    def prompt_new_session(self) -> Optional[AgentSession]:
        """Interactive prompt for creating a new session."""
        self.console.print("\n[bold cyan]🆕 Create New Agent Session[/bold cyan]\n")

        # Select agent type
        agent_types = list(AgentType)
        for i, at in enumerate(agent_types):
            config = AGENT_REGISTRY[at]
            self.console.print(f"  [cyan]{i + 1}[/]. {config.icon} {config.name} [{at.value}]")

        choice = Prompt.ask(
            "\n  Select agent type",
            choices=[str(i + 1) for i in range(len(agent_types))],
            default="1",
        )
        selected_type = agent_types[int(choice) - 1]

        # Session name
        config = AGENT_REGISTRY[selected_type]
        default_name = f"{config.name} #{len(self.manager.sessions) + 1}"
        name = Prompt.ask("  Session name", default=default_name)

        # Working directory
        work_dir = Prompt.ask("  Working directory", default=os.getcwd())

        # Custom command (optional)
        custom_cmd = ""
        if selected_type == AgentType.CUSTOM:
            custom_cmd = Prompt.ask("  Command to run")
            custom_args_str = Prompt.ask("  Arguments (space-separated)", default="")
            custom_args = custom_args_str.split() if custom_args_str else []
        else:
            custom_args = []

        session = self.manager.create_session(
            agent_type=selected_type,
            name=name,
            working_dir=work_dir,
            command=custom_cmd or None,
            args=custom_args or None,
        )

        # Ask whether to start immediately
        if Confirm.ask("  Start session now?", default=True):
            success = self.manager.start_session(session.session_id)
            if success:
                self.console.print(
                    f"  [bold green]✅ Session '{session.name}' started! (PID: {session.pid})[/bold green]"
                )
            else:
                self.console.print(
                    f"  [bold red]❌ Failed to start session '{session.name}'[/bold red]"
                )
        else:
            self.console.print(
                f"  [dim]Session '{session.name}' created (not started). Press 'i' to view details.[/dim]"
            )

        return session

    def prompt_kill_session(self) -> Optional[str]:
        """Interactive prompt for killing a session."""
        running = self.manager.get_running_sessions()
        if not running:
            self.console.print("[yellow]⚠️ No running sessions to kill.[/yellow]")
            return None

        self.console.print("\n[bold red]🔪 Kill Running Session[/bold red]\n")
        for i, s in enumerate(running):
            config = s.agent_config
            self.console.print(
                f"  [cyan]{i + 1}[/]. {config.icon} {s.name} [{s.session_id}] (PID: {s.pid}, uptime: {s.uptime_str})"
            )

        choice = Prompt.ask(
            "\n  Select session to kill",
            choices=[str(i + 1) for i in range(len(running))],
        )
        selected = running[int(choice) - 1]

        force = Confirm.ask(f"  Force kill '{selected.name}'?", default=False)
        success = self.manager.stop_session(selected.session_id, force=force)
        if success:
            self.console.print(f"  [bold green]✅ Session '{selected.name}' stopped.[/bold green]")
        else:
            self.console.print(f"  [bold red]❌ Failed to stop session.[/bold red]")

        return selected.session_id

    def prompt_remove_session(self) -> Optional[str]:
        """Interactive prompt for removing a session."""
        sessions = self.manager.list_sessions()
        if not sessions:
            self.console.print("[yellow]⚠️ No sessions to remove.[/yellow]")
            return None

        self.console.print("\n[bold red]🗑️ Remove Session[/bold red]\n")
        for i, s in enumerate(sessions):
            config = s.agent_config
            self.console.print(
                f"  [cyan]{i + 1}[/]. {config.icon} {s.name} [{s.session_id}] ({s.status.value})"
            )

        choice = Prompt.ask(
            "\n  Select session to remove",
            choices=[str(i + 1) for i in range(len(sessions))],
        )
        selected = sessions[int(choice) - 1]

        if Confirm.ask(f"  Confirm remove '{selected.name}'?", default=False):
            self.manager.remove_session(selected.session_id)
            self.console.print(f"  [bold green]✅ Session '{selected.name}' removed.[/bold green]")
            return selected.session_id
        return None

    def show_session_info(self):
        """Show detailed information about a session."""
        sessions = self.manager.list_sessions()
        if not sessions:
            self.console.print("[yellow]⚠️ No sessions to inspect.[/yellow]")
            return

        self.console.print("\n[bold cyan]ℹ️ Session Details[/bold cyan]\n")
        for i, s in enumerate(sessions):
            config = s.agent_config
            self.console.print(
                f"  [cyan]{i + 1}[/]. {config.icon} {s.name} [{s.session_id}]"
            )

        choice = Prompt.ask(
            "\n  Select session",
            choices=[str(i + 1) for i in range(len(sessions))],
        )
        session = sessions[int(choice) - 1]
        config = session.agent_config

        info_text = f"""
[bold cyan]📋 Session Details[/bold cyan]

  [bold]ID:[/bold]           {session.session_id}
  [bold]Name:[/bold]         {session.name}
  [bold]Agent:[/bold]        {config.icon} {config.name}
  [bold]Type:[/bold]         {session.agent_type.value}
  [bold]Status:[/bold]       {STATUS_STYLES[session.status][0]} {session.status.value}
  [bold]PID:[/bold]          {session.pid or 'N/A'}
  [bold]Uptime:[/bold]       {session.uptime_str}
  [bold]Working Dir:[/bold]  {session.working_dir}
  [bold]Command:[/bold]      {session.command} {' '.join(session.args)}
  [bold]Created:[/bold]      {time.ctime(session.created_at)}
  [bold]Started:[/bold]      {time.ctime(session.started_at) if session.started_at else 'N/A'}
  [bold]Stopped:[/bold]      {time.ctime(session.stopped_at) if session.stopped_at else 'N/A'}
  [bold]Is Alive:[/bold]     {'🟢 Yes' if session.is_alive else '🔴 No'}
"""
        if session.error_log:
            info_text += f"\n  [bold red]Error Log:[/bold]\n    {session.error_log}\n"
        if session.metadata:
            info_text += f"\n  [bold]Metadata:[/bold]\n"
            for k, v in session.metadata.items():
                info_text += f"    {k}: {v}\n"

        self.console.print(Panel(info_text, box=ROUNDED, border_style="cyan"))

    def export_sessions(self):
        """Export all sessions to a JSON file."""
        sessions = self.manager.list_sessions()
        if not sessions:
            self.console.print("[yellow]⚠️ No sessions to export.[/yellow]")
            return

        export_data = {
            "exported_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "total_sessions": len(sessions),
            "sessions": [s.to_dict() for s in sessions],
        }

        export_path = self.manager.data_dir / "sessions_export.json"
        import json
        export_path.write_text(
            json.dumps(export_data, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        self.console.print(
            f"  [bold green]✅ Exported {len(sessions)} sessions to:[/bold green]"
        )
        self.console.print(f"  [dim]{export_path}[/dim]")

    def prompt_filter(self):
        """Interactive filter by status."""
        self.console.print("\n[bold cyan]🔍 Filter by Status[/bold cyan]\n")
        statuses = list(SessionStatus)
        for i, s in enumerate(statuses):
            icon, style = STATUS_STYLES[s]
            self.console.print(f"  [cyan]{i + 1}[/]. {icon} {s.value}")

        choice = Prompt.ask(
            "\n  Select status (0 = show all)",
            choices=[str(i) for i in range(len(statuses) + 1)],
            default="0",
        )
        if choice == "0":
            self.current_filter = None
            self.console.print("  [dim]Filter cleared.[/dim]")
        else:
            self.current_filter = statuses[int(choice) - 1]
            self.console.print(
                f"  [dim]Filtering by: {self.current_filter.value}[/dim]"
            )

    def run(self):
        """Main dashboard loop."""
        while self.running:
            self.clear()
            self.render_header()

            sessions = self.manager.list_sessions(self.current_filter)
            self.render_sessions_table(sessions)
            self.render_stats_panel()

            # Footer with available commands
            self.console.print(
                "\n[dim][n]New [k]Kill [x]Remove [i]Info [f]Filter [r]Refresh [a]Agents [e]Export [h]Help [q]Quit[/dim]"
            )

            key = Prompt.ask("\n[bold cyan]🦞[/bold cyan]", default="").strip().lower()

            if key in ("q", "quit", "exit"):
                self.running = False
            elif key in ("n", "new"):
                self.prompt_new_session()
            elif key in ("k", "kill"):
                self.prompt_kill_session()
            elif key in ("x", "remove", "delete"):
                self.prompt_remove_session()
            elif key in ("i", "info"):
                self.show_session_info()
            elif key in ("f", "filter"):
                self.prompt_filter()
            elif key in ("r", "refresh", "reload"):
                self.manager._load_sessions()
                self.console.print("[dim]Sessions reloaded.[/dim]")
            elif key in ("a", "agents", "detect"):
                self.clear()
                self.render_header()
                self.render_available_agents()
                Prompt.ask("\n[dim]Press Enter to continue...[/dim]")
            elif key in ("e", "export"):
                self.export_sessions()
            elif key in ("h", "help", "?"):
                self.clear()
                self.render_help()
                Prompt.ask("\n[dim]Press Enter to continue...[/dim]")
            elif key == "0":
                self.current_filter = None
            elif key == "":
                pass  # Empty input, just refresh

        self.console.print("\n[bold magenta]🦞 AgentDeck-CLI - Goodbye![/bold magenta]\n")
