"""
Progress tracking utilities for Spectre OSINT tool.
"""

from typing import List

from ..modules.base import ModuleResult


class ProgressTracker:
    """Track progress of OSINT module execution."""
    
    def __init__(self, total_modules: int):
        """
        Initialize ProgressTracker.
        
        Args:
            total_modules: Total number of modules to run
        """
        self.total_modules = total_modules
        self.completed_modules = 0
        self.results: List[ModuleResult] = []
    
    def add_result(self, result: ModuleResult) -> None:
        """
        Add a module result.
        
        Args:
            result: Module result to add
        """
        self.results.append(result)
        self.completed_modules += 1
    
    def get_progress(self) -> float:
        """
        Get progress as percentage.
        
        Returns:
            Progress percentage (0-100)
        """
        if self.total_modules == 0:
            return 0.0
        return (self.completed_modules / self.total_modules) * 100
    
    def is_complete(self) -> bool:
        """
        Check if all modules are complete.
        
        Returns:
            True if all modules complete
        """
        return self.completed_modules >= self.total_modules
    
    def get_summary(self) -> dict:
        """
        Get summary of results.
        
        Returns:
            Summary dictionary
        """
        return {
            "total_modules": self.total_modules,
            "completed_modules": self.completed_modules,
            "modules_with_results": sum(1 for r in self.results if r.results_count > 0),
            "total_results": sum(r.results_count for r in self.results),
        }
