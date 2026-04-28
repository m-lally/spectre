"""
Tests for logging configuration.
"""

import structlog
from rich.console import Console
from spectre.logger import setup_logging, get_logger, ProgressLogger


def test_setup_logging_verbose():
    """Test logging setup with verbose mode."""
    logger = setup_logging(verbose=True)
    assert logger is not None


def test_setup_logging_non_verbose():
    """Test logging setup with non-verbose mode."""
    logger = setup_logging(verbose=False)
    assert logger is not None


def test_get_logger():
    """Test getting a logger instance."""
    logger = get_logger("test")
    assert logger is not None


def test_get_logger_default_name():
    """Test getting logger with default name."""
    logger = get_logger()
    assert logger is not None


class TestProgressLogger:
    """Test ProgressLogger class."""
    
    def test_initialization(self):
        """Test ProgressLogger initialization."""
        logger = get_logger()
        console = Console()
        progress_logger = ProgressLogger(logger, console)
        
        assert progress_logger.logger == logger
        assert progress_logger.console == console
        assert progress_logger.total_modules == 0
        assert progress_logger.completed_modules == 0
    
    def test_start_search(self):
        """Test starting a search."""
        logger = get_logger()
        console = Console()
        progress_logger = ProgressLogger(logger, console)
        
        progress_logger.start_search(5)
        
        assert progress_logger.total_modules == 5
        assert progress_logger.completed_modules == 0
    
    def test_module_start(self):
        """Test starting a module."""
        logger = get_logger()
        console = Console()
        progress_logger = ProgressLogger(logger, console)
        
        progress_logger.module_start("test_module")
        
        assert progress_logger.completed_modules == 0
    
    def test_module_complete_with_results(self):
        """Test completing a module with results."""
        logger = get_logger()
        console = Console()
        progress_logger = ProgressLogger(logger, console)
        
        progress_logger.module_complete("test_module", results_count=5)
        
        assert progress_logger.completed_modules == 1
    
    def test_module_complete_no_results(self):
        """Test completing a module with no results."""
        logger = get_logger()
        console = Console()
        progress_logger = ProgressLogger(logger, console)
        
        progress_logger.module_complete("test_module", results_count=0)
        
        assert progress_logger.completed_modules == 1
    
    def test_module_error(self):
        """Test module error."""
        logger = get_logger()
        console = Console()
        progress_logger = ProgressLogger(logger, console)
        
        progress_logger.module_error("test_module", "Test error")
        
        assert progress_logger.completed_modules == 1
    
    def test_search_complete(self):
        """Test search completion."""
        logger = get_logger()
        console = Console()
        progress_logger = ProgressLogger(logger, console)
        
        progress_logger.search_complete(1.5)
        
        # Should not raise any errors
        assert True
    
    def test_full_workflow(self):
        """Test full workflow of progress logging."""
        logger = get_logger()
        console = Console()
        progress_logger = ProgressLogger(logger, console)
        
        # Start search
        progress_logger.start_search(3)
        assert progress_logger.total_modules == 3
        
        # Complete modules
        progress_logger.module_start("module1")
        progress_logger.module_complete("module1", results_count=5)
        assert progress_logger.completed_modules == 1
        
        progress_logger.module_start("module2")
        progress_logger.module_complete("module2", results_count=0)
        assert progress_logger.completed_modules == 2
        
        progress_logger.module_start("module3")
        progress_logger.module_error("module3", "API error")
        assert progress_logger.completed_modules == 3
        
        # Complete search
        progress_logger.search_complete(2.5)
        
        assert progress_logger.completed_modules == 3
