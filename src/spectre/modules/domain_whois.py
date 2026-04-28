"""
Domain WHOIS lookup module for Spectre OSINT tool.

This module provides WHOIS information for domains including registrar details,
registration dates, expiration dates, and nameserver information. It supports
two data sources:
1. WHOIS XML API (requires API key) - More comprehensive data
2. RDAP (Registration Data Access Protocol) - Free, standard protocol
"""

import httpx
from typing import Dict, Optional

from .base import BaseModule, ModuleResult


class DomainWhoisModule(BaseModule):
    """
    Module for domain WHOIS and registration information lookup.
    
    This module retrieves domain registration data including:
    - Registrar information
    - Creation, update, and expiration dates
    - Nameserver details
    - Registrant contact information (when available)
    - Domain availability status
    """
    
    name = "domain_whois"
    description = "Domain WHOIS and registration information lookup"
    
    def __init__(self, config: Dict):
        """
        Initialize domain WHOIS module.
        
        Args:
            config: Module configuration dictionary containing:
                    - enabled: Whether the module is enabled
                    - api_key: Optional WHOIS XML API key for enhanced data
        """
        super().__init__(config)
        self.enabled = config.get("enabled", True)
        self.api_key = config.get("api_key")
    
    async def search(self, query: Dict[str, Optional[str]]) -> ModuleResult:
        """
        Search for domain WHOIS information.
        
        This method routes the request to either the paid API (if key provided)
        or the free RDAP service based on configuration.
        
        Args:
            query: Search query dictionary containing:
                   - domain: The domain name to look up (required)
        
        Returns:
            ModuleResult with WHOIS data or error information
        """
        domain = query.get("domain")
        
        # Validate that domain was provided
        if not domain:
            return ModuleResult(
                module_name=self.name,
                success=False,
                error="No domain provided in query",
                results_count=0,
                execution_time_ms=0.0,
            )
        
        try:
            # Choose data source based on API key availability
            if self.api_key:
                return await self._search_with_api(domain)
            else:
                return await self._search_with_rdap(domain)
        except Exception as e:
            return ModuleResult(
                module_name=self.name,
                success=False,
                error=str(e),
                results_count=0,
                execution_time_ms=0.0,
            )
    
    async def _search_with_api(self, domain: str) -> ModuleResult:
        """
        Search using WHOIS XML API (paid service).
        
        This method provides more comprehensive data including registrant
        contact information when available.
        
        Args:
            domain: Domain name to look up
        
        Returns:
            ModuleResult with detailed WHOIS information
        """
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                url = f"https://www.whoisxmlapi.com/whoisserver/WhoisService"
                params = {
                    "apiKey": self.api_key,
                    "domainName": domain,
                    "outputFormat": "JSON",
                }
                
                response = await client.get(url, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Check if domain is available for registration
                    if data.get("DomainInfo", {}).get("domainAvailability") == "AVAILABLE":
                        return ModuleResult(
                            module_name=self.name,
                            success=True,
                            data={"domain": domain, "available": True},
                            results_count=1,
                            execution_time_ms=0.0,
                        )
                    
                    # Extract domain information from API response
                    domain_info = data.get("DomainInfo", {})
                    result = {
                        "domain": domain,
                        "available": False,
                        "registrar": domain_info.get("registrarName"),
                        "created_date": domain_info.get("createdDate"),
                        "expires_date": domain_info.get("expiresDate"),
                        "updated_date": domain_info.get("updatedDate"),
                        "status": domain_info.get("status"),
                        "name_servers": domain_info.get("nameServers", {}).get("hostNames", []),
                        "registrant": {
                            "name": domain_info.get("registrant", {}).get("name"),
                            "organization": domain_info.get("registrant", {}).get("organization"),
                            "country": domain_info.get("registrant", {}).get("country"),
                        },
                    }
                    
                    return ModuleResult(
                        module_name=self.name,
                        success=True,
                        data=result,
                        results_count=1,
                        execution_time_ms=0.0,
                    )
                else:
                    return ModuleResult(
                        module_name=self.name,
                        success=False,
                        error=f"API returned status {response.status_code}",
                        results_count=0,
                        execution_time_ms=0.0,
                    )
        except Exception as e:
            return ModuleResult(
                module_name=self.name,
                success=False,
                error=str(e),
                results_count=0,
                execution_time_ms=0.0,
            )
    
    async def _search_with_rdap(self, domain: str) -> ModuleResult:
        """
        Search using RDAP (Registration Data Access Protocol) - Free service.
        
        RDAP is the modern replacement for WHOIS, providing standardized
        registration data access. This method uses the public RDAP service
        at rdap.org.
        
        Args:
            domain: Domain name to look up
        
        Returns:
            ModuleResult with WHOIS information from RDAP
        """
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                # Query the RDAP service for the domain
                url = f"https://rdap.org/domain/{domain}"
                
                response = await client.get(url)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    # Extract event dates (registration, last changed, expiration)
                    events = data.get("events", [])
                    created = None
                    updated = None
                    expires = None
                    
                    for event in events:
                        if event.get("eventAction") == "registration":
                            created = event.get("eventDate")
                        elif event.get("eventAction") == "last changed":
                            updated = event.get("eventDate")
                        elif event.get("eventAction") == "expiration":
                            expires = event.get("eventDate")
                    
                    # Extract nameserver information
                    nameservers = []
                    for entity in data.get("nameservers", []):
                        nameservers.append(entity.get("ldhName"))
                    
                    # Extract registrar information from entities
                    registrar = None
                    for entity in data.get("entities", []):
                        if entity.get("roles") and "registrar" in entity.get("roles", []):
                            # Parse vCard to get registrar name
                            registrar = entity.get("vcardArray", [])[1][0][3][-1] if entity.get("vcardArray") else None
                    
                    result = {
                        "domain": domain,
                        "available": False,
                        "registrar": registrar,
                        "created_date": created,
                        "expires_date": expires,
                        "updated_date": updated,
                        "name_servers": nameservers,
                        "status": data.get("status"),
                    }
                    
                    return ModuleResult(
                        module_name=self.name,
                        success=True,
                        data=result,
                        results_count=1,
                        execution_time_ms=0.0,
                    )
                elif response.status_code == 404:
                    # Domain not found - likely available for registration
                    return ModuleResult(
                        module_name=self.name,
                        success=True,
                        data={"domain": domain, "available": True},
                        results_count=1,
                        execution_time_ms=0.0,
                    )
                else:
                    return ModuleResult(
                        module_name=self.name,
                        success=False,
                        error=f"RDAP returned status {response.status_code}",
                        results_count=0,
                        execution_time_ms=0.0,
                    )
        except Exception as e:
            return ModuleResult(
                module_name=self.name,
                success=False,
                error=str(e),
                results_count=0,
                execution_time_ms=0.0,
            )
