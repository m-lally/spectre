"""
IP reputation and threat intelligence module for Spectre OSINT tool.

This module provides threat intelligence and reputation information for IP addresses.
It supports two data sources:
1. VirusTotal API (requires API key) - Comprehensive threat intelligence
2. AbuseIPDB API (free tier) - Abuse reporting and confidence scores

This is useful for:
- Security investigations and threat hunting
- Checking if an IP has been reported for malicious activity
- Understanding the reputation and risk level of IP addresses
- Identifying ISP and geolocation information
"""

import httpx
from typing import Dict, Optional

from .base import BaseModule, ModuleResult


class IPReputationModule(BaseModule):
    """
    Module for IP reputation and threat intelligence lookup.
    
    This module queries threat intelligence APIs to determine if an IP address
    has been associated with malicious activity, and provides reputation scores,
    geolocation, and network information.
    """
    
    name = "ip_reputation"
    description = "IP reputation and threat intelligence lookup"
    
    def __init__(self, config: Dict):
        """
        Initialize IP reputation module.
        
        Args:
            config: Module configuration dictionary containing:
                    - enabled: Whether the module is enabled
                    - api_key: VirusTotal API key (optional, for enhanced data)
        """
        super().__init__(config)
        self.enabled = config.get("enabled", True)
        self.api_key = config.get("api_key")  # VirusTotal API key
    
    async def search(self, query: Dict[str, Optional[str]]) -> ModuleResult:
        """
        Search for IP reputation information.
        
        This method routes the request to either VirusTotal (if API key provided)
        or AbuseIPDB (free tier) based on configuration.
        
        Args:
            query: Search query dictionary containing:
                   - ip: The IP address to look up (required)
        
        Returns:
            ModuleResult with IP reputation and threat intelligence data
        """
        ip = query.get("ip")
        
        if not ip:
            return ModuleResult(
                module_name=self.name,
                success=False,
                error="No IP address provided in query",
                results_count=0,
                execution_time_ms=0.0,
            )
        
        try:
            # Choose data source based on API key availability
            if self.api_key:
                return await self._search_with_virustotal(ip)
            else:
                return await self._search_with_abuseipdb(ip)
        except Exception as e:
            return ModuleResult(
                module_name=self.name,
                success=False,
                error=str(e),
                results_count=0,
                execution_time_ms=0.0,
            )
    
    async def _search_with_virustotal(self, ip: str) -> ModuleResult:
        """
        Search using VirusTotal API (comprehensive threat intelligence).
        
        This method queries VirusTotal's extensive threat intelligence database
        to provide reputation scores, analysis results from multiple antivirus
        engines, and network information.
        
        Args:
            ip: IP address to look up
        
        Returns:
            ModuleResult with detailed threat intelligence from VirusTotal
        """
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                url = f"https://www.virustotal.com/api/v3/ip_addresses/{ip}"
                headers = {"x-apikey": self.api_key}
                
                response = await client.get(url, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    attributes = data.get("data", {}).get("attributes", {})
                    
                    # Extract comprehensive reputation and network data
                    result = {
                        "ip": ip,
                        "reputation": attributes.get("reputation"),  # Reputation score (-100 to 100)
                        "last_analysis_stats": attributes.get("last_analysis_stats", {}),
                        "country": attributes.get("country"),
                        "continent": attributes.get("continent"),
                        "network": attributes.get("network"),
                        "asn": attributes.get("asn"),
                        "as_owner": attributes.get("as_owner"),
                        "total_votes": attributes.get("total_votes", {}),
                        "last_https_certificate": attributes.get("last_https_certificate", {}).get("version"),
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
    
    async def _search_with_abuseipdb(self, ip: str) -> ModuleResult:
        """
        Search using AbuseIPDB API (free tier).
        
        This method queries AbuseIPDB's crowd-sourced database of IP addresses
        reported for malicious activity. It provides abuse confidence scores
        and basic network information.
        
        Args:
            ip: IP address to look up
        
        Returns:
            ModuleResult with abuse reporting information from AbuseIPDB
        """
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                url = "https://api.abuseipdb.com/api/v2/check"
                params = {"ipAddress": ip, "maxAgeInDays": 90}
                headers = {"Key": self.api_key or ""}  # Empty key uses free tier
                
                response = await client.get(url, params=params, headers=headers)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if data.get("data"):
                        ip_data = data["data"]
                        result = {
                            "ip": ip,
                            "abuse_confidence_score": ip_data.get("abuseConfidenceScore"),
                            "country_code": ip_data.get("countryCode"),
                            "country_name": ip_data.get("countryName"),
                            "isp": ip_data.get("isp"),
                            "domain": ip_data.get("domain"),
                            "total_reports": ip_data.get("totalReports", 0),
                            "last_reported_at": ip_data.get("lastReportedAt"),
                            "is_whitelisted": ip_data.get("isWhitelisted", False),
                            "usage_type": ip_data.get("usageType"),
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
                            error="IP not found in AbuseIPDB database",
                            results_count=0,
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
