"""
IP Address lookup module for Spectre OSINT tool.

Provides information about IP addresses including geolocation, ISP, and reputation.
"""

import httpx
from typing import Dict, Optional

from .base import BaseModule, ModuleResult


class IPLookupModule(BaseModule):
    """Module for IP address lookup and intelligence."""
    
    name = "ip_lookup"
    description = "IP address geolocation and reputation lookup"
    
    def __init__(self, config: Dict):
        """
        Initialize IP lookup module.
        
        Args:
            config: Module configuration
        """
        super().__init__(config)
        self.enabled = config.get("enabled", True)
        self.api_key = config.get("api_key")
    
    async def search(self, query: Dict[str, Optional[str]]) -> ModuleResult:
        """
        Search for IP address information.
        
        Args:
            query: Search query with 'ip' field
            
        Returns:
            ModuleResult with IP information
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
            async with httpx.AsyncClient(timeout=10.0) as client:
                # Use ip-api.com for free IP lookup
                response = await client.get(f"http://ip-api.com/json/{ip}")
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if data.get("status") == "fail":
                        return ModuleResult(
                            module_name=self.name,
                            success=False,
                            error=data.get("message", "Lookup failed"),
                            results_count=0,
                            execution_time_ms=0.0,
                        )
                    
                    # Extract relevant information
                    result = {
                        "ip": data.get("query"),
                        "country": data.get("country"),
                        "country_code": data.get("countryCode"),
                        "region": data.get("regionName"),
                        "city": data.get("city"),
                        "zip": data.get("zip"),
                        "lat": data.get("lat"),
                        "lon": data.get("lon"),
                        "timezone": data.get("timezone"),
                        "isp": data.get("isp"),
                        "org": data.get("org"),
                        "as": data.get("as"),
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
