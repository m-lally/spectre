"""
Search templates/presets management for Spectre OSINT tool.

This module allows users to save and reuse common search configurations as templates.
Templates include query parameters, enabled modules, output format, and other settings.
This helps streamline repetitive searches and ensures consistency across investigations.

Templates are stored as JSON files in ~/.spectre/templates/ by default.
"""

import json
from pathlib import Path
from typing import Dict, List, Optional

from pydantic import BaseModel, Field


class SearchTemplate(BaseModel):
    """
    A search template/preset configuration.
    
    This class encapsulates all settings for a reusable search configuration,
    including which modules to use, what parameters to search for, and how
    to format the output.
    
    Attributes:
        name: Unique identifier for the template
        description: Human-readable description of what the template does
        query: Dictionary of query parameters (email, phone, etc.)
        modules: List of module names to enable (empty = all modules)
        format: Output format (json, html, csv, pdf)
        scoring_enabled: Whether result scoring is enabled
        deduplication_enabled: Whether result deduplication is enabled
        parallel: Whether to run modules in parallel
    """
    
    name: str = Field(..., description="Template name")
    description: str = Field(default="", description="Template description")
    query: Dict[str, Optional[str]] = Field(default_factory=dict, description="Query parameters")
    modules: List[str] = Field(default_factory=list, description="Enabled modules")
    format: str = Field(default="json", description="Output format")
    scoring_enabled: bool = Field(default=True, description="Enable scoring")
    deduplication_enabled: bool = Field(default=True, description="Enable deduplication")
    parallel: bool = Field(default=True, description="Enable parallel execution")


class TemplateManager:
    """
    Manages search templates (save, load, list, delete).
    
    This class handles all CRUD operations for search templates, storing them
    as JSON files in the configured templates directory.
    """
    
    def __init__(self, templates_dir: Optional[str] = None):
        """
        Initialize template manager.
        
        Args:
            templates_dir: Directory to store templates. If not provided,
                          defaults to ~/.spectre/templates/
        """
        if templates_dir:
            self.templates_dir = Path(templates_dir)
        else:
            self.templates_dir = Path.home() / ".spectre" / "templates"
        
        # Create templates directory if it doesn't exist
        self.templates_dir.mkdir(parents=True, exist_ok=True)
    
    def save_template(self, template: SearchTemplate) -> bool:
        """
        Save a template to disk.
        
        Args:
            template: SearchTemplate object to save
        
        Returns:
            True if successful, False on error
        """
        try:
            template_file = self.templates_dir / f"{template.name}.json"
            with open(template_file, "w") as f:
                json.dump(template.model_dump(), f, indent=2)
            return True
        except Exception:
            return False
    
    def load_template(self, name: str) -> Optional[SearchTemplate]:
        """
        Load a template by name from disk.
        
        Args:
            name: Template name (without .json extension)
        
        Returns:
            SearchTemplate object if found, None otherwise
        """
        try:
            template_file = self.templates_dir / f"{name}.json"
            if not template_file.exists():
                return None
            
            with open(template_file, "r") as f:
                data = json.load(f)
            
            return SearchTemplate(**data)
        except Exception:
            return None
    
    def list_templates(self) -> List[SearchTemplate]:
        """
        List all available templates in the templates directory.
        
        Returns:
            List of SearchTemplate objects
        """
        templates = []
        
        try:
            for template_file in self.templates_dir.glob("*.json"):
                with open(template_file, "r") as f:
                    data = json.load(f)
                templates.append(SearchTemplate(**data))
        except Exception:
            pass
        
        return templates
    
    def delete_template(self, name: str) -> bool:
        """
        Delete a template by name.
        
        Args:
            name: Template name to delete
        
        Returns:
            True if successful, False if template not found or error
        """
        try:
            template_file = self.templates_dir / f"{name}.json"
            if template_file.exists():
                template_file.unlink()
                return True
            return False
        except Exception:
            return False
    
    def get_template_path(self) -> str:
        """
        Get the templates directory path.
        
        Returns:
            String path to the templates directory
        """
        return str(self.templates_dir)


# Built-in default templates that ship with Spectre
DEFAULT_TEMPLATES = [
    SearchTemplate(
        name="basic_person",
        description="Basic person search with email, phone, and name",
        query={"email": None, "phone": None, "name": None},
        modules=["email_reputation", "phone_lookup", "people_search", "search_engines"],
        format="json",
    ),
    SearchTemplate(
        name="digital_footprint",
        description="Comprehensive digital footprint search",
        query={"email": None, "username": None, "ip": None},
        modules=["email_reputation", "username_search", "ip_lookup", "social_media", "search_engines"],
        format="json",
    ),
    SearchTemplate(
        name="security_research",
        description="Security-focused search with IP reputation and CVE lookup",
        query={"ip": None, "domain": None, "cve_id": None, "software": None},
        modules=["ip_lookup", "ip_reputation", "domain_whois", "ssl_cert", "cve_lookup"],
        format="json",
    ),
    SearchTemplate(
        name="crypto_investigation",
        description="Cryptocurrency address investigation",
        query={"crypto_address": None, "crypto_type": "btc"},
        modules=["crypto_address"],
        format="json",
    ),
    SearchTemplate(
        name="full_osint",
        description="Full OSINT sweep with all modules",
        query={},
        modules=[],  # Empty list means all modules
        format="json",
        parallel=True,
    ),
]


def initialize_default_templates(templates_dir: Optional[str] = None) -> None:
    """
    Initialize default templates if they don't exist.
    
    This function checks if the default templates are present in the templates
    directory and creates them if they're missing. This ensures new users
    have useful templates available immediately.
    
    Args:
        templates_dir: Directory to store templates (uses default if None)
    """
    manager = TemplateManager(templates_dir)
    
    for template in DEFAULT_TEMPLATES:
        # Only save if template doesn't already exist
        if not manager.load_template(template.name):
            manager.save_template(template)
