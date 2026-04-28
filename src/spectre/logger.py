"""
Logging configuration for Spectre OSINT tool.

Provides structured logging with JSON output and console formatting.
"""

import sys
from typing import Any

import structlog
from rich.console import Console


def setup_logging(verbose: bool = True) -> structlog.stdlib.BoundLogger:
    """
    Configure structured logging for Spectre.
    
    Args:
        verbose: Enable verbose logging
        
    Returns:
        Configured structlog logger
    """
    # Configure structlog
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.JSONRenderer() if not verbose else structlog.dev.ConsoleRenderer(),
        ],
        wrapper_class=structlog.stdlib.BoundLogger,
        context_class=dict,
        logger_factory=structlog.stdlib.LoggerFactory(),
        cache_logger_on_first_use=True,
    )
    
    return structlog.get_logger()


def get_logger(name: str = "spectre") -> structlog.stdlib.BoundLogger:
    """
    Get a logger instance.
    
    Args:
        name: Logger name
        
    Returns:
        Logger instance
    """
    return structlog.get_logger(name)


class ProgressLogger:
    """Logger for tracking progress of OSINT operations."""
    
    def __init__(self, logger: structlog.stdlib.BoundLogger, console: Console):
        """
        Initialize ProgressLogger.
        
        Args:
            logger: Structlog logger instance
            console: Rich console for output
        """
        self.logger = logger
        self.console = console
        self.total_modules = 0
        self.completed_modules = 0
    
    def start_search(self, total_modules: int) -> None:
        """
        Log the start of a search operation.
        
        Args:
            total_modules: Total number of modules to run
        """
        self.total_modules = total_modules
        self.completed_modules = 0
        self.logger.info(
            "Starting OSINT search",
            total_modules=total_modules,
        )
        self.console.print(f"[bold blue]Starting search across {total_modules} modules...[/bold blue]")
    
    def module_start(self, module_name: str) -> None:
        """
        Log the start of a module.
        
        Args:
            module_name: Name of the module
        """
        self.logger.info(
            "Starting module",
            module=module_name,
        )
        self.console.print(f"[dim]→ {module_name}[/dim]", end=" ")
    
    def module_complete(self, module_name: str, results_count: int = 0) -> None:
        """
        Log the completion of a module.
        
        Args:
            module_name: Name of the module
            results_count: Number of results found
        """
        self.completed_modules += 1
        self.logger.info(
            "Module complete",
            module=module_name,
            results_count=results_count,
            progress=f"{self.completed_modules}/{self.total_modules}",
        )
        
        if results_count > 0:
            self.console.print(f"[green]✓[/green] ({results_count} results)")
        else:
            self.console.print("[yellow]✓[/yellow] (no results)")
    
    def module_error(self, module_name: str, error: str) -> None:
        """
        Log an error in a module.
        
        Args:
            module_name: Name of the module
            error: Error message
        """
        self.completed_modules += 1
        self.logger.error(
            "Module error",
            module=module_name,
            error=error,
        )
        self.console.print(f"[red]✗[/red] ({error})")
    
    def search_complete(self, execution_time: float) -> None:
        """
        Log the completion of the entire search.
        
        Args:
            execution_time: Total execution time in seconds
        """
        self.logger.info(
            "Search complete",
            execution_time_seconds=execution_time,
            modules_completed=self.completed_modules,
        )
        self.console.print(
            f"\n[bold green]Search complete in {execution_time:.2f}s[/bold green]"
        )
