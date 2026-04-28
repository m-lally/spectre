"""
CLI graphics and styling utilities for Spectre.

This module provides ASCII art, icons, colors, and visual enhancements
to improve the look and feel of the CLI tool.
"""

from rich.console import Console
from rich.panel import Panel
from rich.progress import (
    BarColumn,
    DownloadColumn,
    Progress,
    SpinnerColumn,
    TaskID,
    TextColumn,
    TimeElapsedColumn,
    TimeRemainingColumn,
    TransferSpeedColumn,
)
from rich.style import Style
from rich.text import Text


# ASCII Art Logo
SPECTRE_LOGO = """
███████╗██╗   ██╗███████╗████████╗███████╗███╗   ███╗
██╔════╝╚██╗ ██╔╝██╔════╝╚══██╔══╝██╔════╝████╗ ████║
███████╗ ╚████╔╝ ███████╗   ██║   █████╗  ██╔████╔██║
╚════██║  ╚██╔╝  ╚════██║   ██║   ██╔══╝  ██║╚██╔╝██║
███████║   ██║   ███████║   ██║   ███████╗██║ ╚═╝ ██║
╚══════╝   ╚═╝   ╚══════╝   ╚═╝   ╚══════╝╚═╝     ╚═╝
"""

SPECTRE_LOGO_SMALL = """
╔══════════════════════════════════════╗
║     ███████╗██████╗ ███████╗        ║
║     ██╔════╝██╔══██╗██╔════╝        ║
║     █████╗  ██████╔╝███████╗        ║
║     ██╔══╝  ██╔══██╗╚════██║        ║
║     ██║     ██║  ██║███████║        ║
║     ╚═╝     ╚═╝  ╚═╝╚══════╝        ║
╚══════════════════════════════════════╝
"""


# Status Icons
ICONS = {
    "success": "✓",
    "error": "✗",
    "warning": "⚠",
    "info": "ℹ",
    "search": "🔍",
    "loading": "⏳",
    "database": "🗄️",
    "network": "🌐",
    "security": "🔒",
    "user": "👤",
    "email": "📧",
    "phone": "📱",
    "location": "📍",
    "time": "⏱️",
    "shield": "🛡️",
    "chart": "📊",
    "file": "📄",
    "folder": "📁",
    "gear": "⚙️",
    "rocket": "🚀",
    "sparkle": "✨",
}


# Color Styles
class Colors:
    """Color constants for consistent theming."""
    
    PRIMARY = "cyan"
    SECONDARY = "blue"
    SUCCESS = "green"
    ERROR = "red"
    WARNING = "yellow"
    INFO = "blue"
    DIM = "dim"
    BOLD = "bold"
    
    # Module-specific colors
    MODULE_DATA_BREACHES = "red"
    MODULE_DNS_DOMAIN = "blue"
    MODULE_EMAIL_REPUTATION = "green"
    MODULE_IP_LOOKUP = "magenta"
    MODULE_SOCIAL_MEDIA = "yellow"
    MODULE_SEARCH_ENGINES = "cyan"
    MODULE_PHONE_LOOKUP = "blue"
    MODULE_PEOPLE_SEARCH = "green"
    MODULE_CVE_LOOKUP = "red"
    MODULE_CRYPTO_ADDRESS = "yellow"
    MODULE_MAC_ADDRESS = "magenta"
    MODULE_SSL_CERT = "green"
    MODULE_USERNAME_SEARCH = "cyan"
    MODULE_IP_REPUTATION = "red"


def print_logo(console: Console, small: bool = False) -> None:
    """
    Print the Spectre ASCII art logo.
    
    Args:
        console: Rich console instance
        small: Use smaller logo version
    """
    logo = SPECTRE_LOGO_SMALL if small else SPECTRE_LOGO
    console.print(logo, style=Colors.PRIMARY)


def print_header(console: Console, title: str, subtitle: str = "") -> None:
    """
    Print a styled header with title and optional subtitle.
    
    Args:
        console: Rich console instance
        title: Main header text
        subtitle: Optional subtitle text
    """
    if subtitle:
        text = Text()
        text.append(title, style=f"bold {Colors.PRIMARY}")
        text.append("\n")
        text.append(subtitle, style=Colors.DIM)
        console.print(Panel(text, border_style=Colors.PRIMARY))
    else:
        console.print(Panel(Text(title, style=f"bold {Colors.PRIMARY}"), border_style=Colors.PRIMARY))


def print_success(console: Console, message: str) -> None:
    """Print a success message with icon."""
    console.print(f"[{Colors.SUCCESS}]{ICONS['success']} {message}[/{Colors.SUCCESS}]")


def print_error(console: Console, message: str) -> None:
    """Print an error message with icon."""
    console.print(f"[{Colors.ERROR}]{ICONS['error']} {message}[/{Colors.ERROR}]")


def print_warning(console: Console, message: str) -> None:
    """Print a warning message with icon."""
    console.print(f"[{Colors.WARNING}]{ICONS['warning']} {message}[/{Colors.WARNING}]")


def print_info(console: Console, message: str) -> None:
    """Print an info message with icon."""
    console.print(f"[{Colors.INFO}]{ICONS['info']} {message}[/{Colors.INFO}]")


def print_module_status(console: Console, module_name: str, status: str, message: str = "") -> None:
    """
    Print module status with appropriate styling.
    
    Args:
        console: Rich console instance
        module_name: Name of the module
        status: Status string (success, error, running, etc.)
        message: Optional status message
    """
    icon = ICONS.get("loading" if status == "running" else status, "•")
    color = Colors.SUCCESS if status == "success" else Colors.ERROR if status == "error" else Colors.INFO
    
    status_text = f"[{color}]{icon} {module_name}[/{color}]"
    if message:
        status_text += f" [{Colors.DIM}]{message}[/{Colors.DIM}]"
    
    console.print(status_text)


def create_progress_bar(console: Console) -> Progress:
    """
    Create a styled progress bar for long-running operations.
    
    Args:
        console: Rich console instance
        
    Returns:
        Configured Progress instance
    """
    return Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(bar_width=40),
        TaskProgressColumn(),
        TimeElapsedColumn(),
        TimeRemainingColumn(),
        console=console,
    )


def create_download_progress(console: Console) -> Progress:
    """
    Create a progress bar for download operations.
    
    Args:
        console: Rich console instance
        
    Returns:
        Configured Progress instance for downloads
    """
    return Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(bar_width=40),
        DownloadColumn(),
        TransferSpeedColumn(),
        TimeElapsedColumn(),
        TimeRemainingColumn(),
        console=console,
    )


def print_separator(console: Console, char: str = "─", length: int = 80) -> None:
    """
    Print a separator line.
    
    Args:
        console: Rich console instance
        char: Character to use for separator
        length: Length of separator
    """
    console.print(char * length, style=Colors.DIM)


def print_box(console: Console, content: str, title: str = "", border_style: str = "cyan") -> None:
    """
    Print content in a styled box/panel.
    
    Args:
        console: Rich console instance
        content: Content to display
        title: Optional panel title
        border_style: Border color style
    """
    panel = Panel(content, title=title, border_style=border_style)
    console.print(panel)


def get_module_color(module_name: str) -> str:
    """
    Get the color for a specific module.
    
    Args:
        module_name: Name of the module
        
    Returns:
        Color string for Rich styling
    """
    color_map = {
        "data_breaches": Colors.MODULE_DATA_BREACHES,
        "dns_domain": Colors.MODULE_DNS_DOMAIN,
        "email_reputation": Colors.MODULE_EMAIL_REPUTATION,
        "ip_lookup": Colors.MODULE_IP_LOOKUP,
        "social_media": Colors.MODULE_SOCIAL_MEDIA,
        "search_engines": Colors.MODULE_SEARCH_ENGINES,
        "phone_lookup": Colors.MODULE_PHONE_LOOKUP,
        "people_search": Colors.MODULE_PEOPLE_SEARCH,
        "cve_lookup": Colors.MODULE_CVE_LOOKUP,
        "crypto_address": Colors.MODULE_CRYPTO_ADDRESS,
        "mac_address": Colors.MODULE_MAC_ADDRESS,
        "ssl_cert": Colors.MODULE_SSL_CERT,
        "username_search": Colors.MODULE_USERNAME_SEARCH,
        "ip_reputation": Colors.MODULE_IP_REPUTATION,
    }
    return color_map.get(module_name, Colors.PRIMARY)


def print_result_summary(console: Console, total_results: int, execution_time: float, modules_run: int) -> None:
    """
    Print a summary of search results.
    
    Args:
        console: Rich console instance
        total_results: Total number of results found
        execution_time: Total execution time in seconds
        modules_run: Number of modules that ran
    """
    console.print()
    print_separator(console)
    
    summary = Text()
    summary.append(f"{ICONS['chart']} Results Summary\n\n", style=f"bold {Colors.PRIMARY}")
    summary.append(f"  {ICONS['database']} Total Results: ", style=Colors.DIM)
    summary.append(f"{total_results}\n\n", style=f"bold {Colors.SUCCESS}")
    summary.append(f"  {ICONS['time']} Execution Time: ", style=Colors.DIM)
    summary.append(f"{execution_time:.2f}s\n\n", style=f"bold {Colors.INFO}")
    summary.append(f"  {ICONS['gear']} Modules Run: ", style=Colors.DIM)
    summary.append(f"{modules_run}\n", style=f"bold {Colors.PRIMARY}")
    
    console.print(Panel(summary, border_style=Colors.PRIMARY, padding=(1, 2)))


def print_welcome(console: Console) -> None:
    """Print welcome message with logo."""
    print_logo(console, small=True)
    console.print()
    console.print(f"[{Colors.PRIMARY}]Welcome to Spectre OSINT Tool[/]")
    console.print(f"[{Colors.DIM}]Production-ready OSINT CLI for deep analysis[/]")
    console.print()
