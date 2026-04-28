"""
MAC address lookup module for Spectre OSINT tool.

This module provides vendor/manufacturer information for MAC addresses.
MAC addresses are assigned by the IEEE and the first half (OUI) identifies
the manufacturer. This module uses the macvendors.co API to look up this
information.

This is useful for:
- Identifying device manufacturers from network scans
- Investigating hardware origins
- Network asset inventory
"""

import httpx
from typing import Dict, Optional

from .base import BaseModule, ModuleResult


class MacAddressModule(BaseModule):
    """
    Module for MAC address vendor/manufacturer lookup.
    
    This module queries the macvendors.co API to identify the manufacturer
    associated with a MAC address based on its OUI (Organizationally Unique
    Identifier) - the first 24 bits of the MAC address.
    """
    
    name = "mac_address"
    description = "MAC address vendor/manufacturer lookup"
    
    def __init__(self, config: Dict):
        """
        Initialize MAC address module.
        
        Args:
            config: Module configuration dictionary containing:
                    - enabled: Whether the module is enabled
        """
        super().__init__(config)
        self.enabled = config.get("enabled", True)
    
    async def search(self, query: Dict[str, Optional[str]]) -> ModuleResult:
        """
        Search for MAC address vendor information.
        
        This method normalizes the MAC address format and queries the
        macvendors.co API to retrieve manufacturer information.
        
        Args:
            query: Search query dictionary containing:
                   - mac_address: The MAC address to look up (required)
        
        Returns:
            ModuleResult with vendor information or error
        """
        mac = query.get("mac_address")
        
        if not mac:
            return ModuleResult(
                module_name=self.name,
                success=False,
                error="No MAC address provided in query",
                results_count=0,
                execution_time_ms=0.0,
            )
        
        try:
            # Normalize MAC address to standard colon-separated format
            mac = self._normalize_mac(mac)
            
            # Query macvendors.co API (free service)
            async with httpx.AsyncClient(timeout=10.0) as client:
                url = f"https://api.macvendors.com/{mac}"
                
                response = await client.get(url)
                
                if response.status_code == 200:
                    vendor = response.text
                    
                    result = {
                        "mac_address": mac,
                        "vendor": vendor if vendor != "Not Found" else None,
                        "is_valid": vendor != "Not Found",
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
    
    def _normalize_mac(self, mac: str) -> str:
        """
        Normalize MAC address to standard colon-separated format.
        
        MAC addresses can be represented in various formats:
        - 00:11:22:33:44:55 (colon-separated)
        - 00-11-22-33-44-55 (hyphen-separated)
        - 0011.2233.4455 (Cisco format)
        - 001122334455 (no separators)
        
        This method converts all formats to the standard colon-separated format.
        
        Args:
            mac: MAC address in any format
        
        Returns:
            MAC address in XX:XX:XX:XX:XX:XX format
        """
        # Remove any separators (colons, hyphens, dots) and convert to uppercase
        mac = mac.upper().replace("-", "").replace(":", "").replace(".", "")
        
        # Add colons every 2 characters if we have 12 hex characters
        if len(mac) == 12:
            return ":".join([mac[i:i+2] for i in range(0, 12, 2)])
        
        # Return as-is if not a valid length
        return mac
