"""
Base module class for OSINT modules.

All OSINT modules should inherit from this base class to ensure
consistent interface and behavior across different data sources.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional

import httpx
from pydantic import BaseModel


class ModuleResult(BaseModel):
    """
    Standardized result object returned by all OSINT modules.
    
    This class encapsulates the output from any OSINT module, providing
    a consistent structure for the framework to process and display results.
    
    Attributes:
        module_name: Name of the module that produced this result
        success: Whether the search operation completed successfully
        data: The actual search results (varies by module)
        error: Error message if the search failed
        results_count: Number of results found
        execution_time_ms: Time taken to execute the search in milliseconds
    """
    
    module_name: str  # Identifier for the source module
    success: bool  # True if search completed without errors
    data: Optional[Dict[str, Any]] = None  # Actual search results
    error: Optional[str] = None  # Error description if failed
    results_count: int = 0  # Number of individual results returned
    execution_time_ms: float = 0.0  # Performance metric


class BaseModule(ABC):
    """
    Abstract base class for all OSINT modules.
    
    This class defines the interface that all OSINT modules must implement.
    It provides common functionality like HTTP client management and API key
    validation, while requiring subclasses to implement module-specific logic.
    
    Subclasses must implement:
    - name property: Unique identifier for the module
    - description property: Human-readable description
    - search method: The actual OSINT search logic
    """
    
    def __init__(self, api_keys: Dict[str, Optional[str]]):
        """
        Initialize the module with API keys and HTTP client.
        
        Args:
            api_keys: Dictionary mapping service names to their API keys.
                      Modules can access these via self.api_keys
        """
        self.api_keys = api_keys  # Store API keys for module use
        # Create async HTTP client with 30s timeout for all requests
        self.client = httpx.AsyncClient(timeout=30.0)
    
    @property
    @abstractmethod
    def name(self) -> str:
        """
        Return the module's unique identifier.
        
        This is used for logging, configuration, and result identification.
        Should be lowercase with underscores (e.g., 'email_reputation').
        """
        pass
    
    @property
    @abstractmethod
    def description(self) -> str:
        """
        Return a human-readable description of the module.
        
        This should explain what the module does and what data it provides.
        Used in help text and UI displays.
        """
        pass
    
    @abstractmethod
    async def search(
        self,
        query: Dict[str, Optional[str]],
    ) -> ModuleResult:
        """
        Perform the OSINT search for this module.
        
        This is the core method that each module must implement. It should:
        1. Extract relevant query parameters from the query dict
        2. Make API calls or perform lookups
        3. Return results in a ModuleResult object
        
        Args:
            query: Dictionary containing search parameters (email, phone, name, etc.)
                   Modules should only use parameters relevant to their function
        
        Returns:
            ModuleResult with success status, data, and metadata
        """
        pass
    
    async def close(self) -> None:
        """
        Clean up resources by closing the HTTP client.
        
        This should be called when the module is no longer needed to prevent
        resource leaks. The framework handles this automatically in most cases.
        """
        await self.client.aclose()
    
    def has_required_api_key(self, required_key: str) -> bool:
        """
        Check if a required API key is available and non-empty.
        
        This is a convenience method for modules to validate they have the
        necessary credentials before attempting API calls.
        
        Args:
            required_key: The key name to check in self.api_keys
        
        Returns:
            True if the key exists and is not an empty string
        """
        api_key = self.api_keys.get(required_key)
        # Check both existence and non-empty string
        return api_key is not None and len(api_key) > 0
