"""
DNS/Domain OSINT module.

Performs DNS and domain-related lookups.
"""

import time
from typing import Any, Dict, Optional

from .base import BaseModule, ModuleResult


class DNSDomainModule(BaseModule):
    """Module for DNS and domain lookups."""
    
    @property
    def name(self) -> str:
        return "dns_domain"
    
    @property
    def description(self) -> str:
        return "DNS and domain services (WhoisXML, Shodan, SecurityTrails, Censys)"
    
    async def search(
        self,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        name: Optional[str] = None,
    ) -> ModuleResult:
        """
        Perform DNS/domain lookups.
        
        Args:
            email: Optional email address (extract domain)
            phone: Optional phone number (not used)
            name: Optional name (not used)
            
        Returns:
            ModuleResult with DNS/domain data
        """
        start_time = time.time()
        results = {}
        total_results = 0
        
        # Extract domain from email
        domain = None
        if email and "@" in email:
            domain = email.split("@")[1]
        
        if not domain:
            return ModuleResult(
                module_name=self.name,
                success=True,
                data={"message": "No domain found to lookup"},
                results_count=0,
                execution_time_ms=0,
            )
        
        # Check WhoisXML
        if self.has_required_api_key("whoisxml"):
            whois_results = await self._check_whoisxml(domain)
            if whois_results:
                results["whoisxml"] = whois_results
                total_results += 1
        
        # Check Shodan
        if self.has_required_api_key("shodan"):
            shodan_results = await self._check_shodan(domain)
            if shodan_results:
                results["shodan"] = shodan_results
                total_results += len(shodan_results.get("matches", []))
        
        # Check SecurityTrails
        if self.has_required_api_key("securitytrails"):
            st_results = await self._check_securitytrails(domain)
            if st_results:
                results["securitytrails"] = st_results
                total_results += 1
        
        # Check Censys
        if self.has_required_api_key("censys"):
            censys_results = await self._check_censys(domain)
            if censys_results:
                results["censys"] = censys_results
                total_results += len(censys_results.get("results", []))
        
        execution_time = (time.time() - start_time) * 1000
        
        return ModuleResult(
            module_name=self.name,
            success=True,
            data=results,
            results_count=total_results,
            execution_time_ms=execution_time,
        )
    
    async def _check_whoisxml(self, domain: str) -> Optional[Dict[str, Any]]:
        """Check WhoisXML for domain information."""
        try:
            api_key = self.api_keys["whoisxml"]
            params = {"apiKey": api_key, "domainName": domain, "outputFormat": "JSON"}
            
            response = await self.client.get(
                "https://www.whoisxmlapi.com/whoisserver/WhoisService",
                params=params,
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def _check_shodan(self, domain: str) -> Optional[Dict[str, Any]]:
        """Check Shodan for domain information."""
        try:
            api_key = self.api_keys["shodan"]
            params = {"key": api_key}
            
            response = await self.client.get(
                f"https://api.shodan.io/shodan/host/search?query=hostname:{domain}",
                params=params,
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def _check_securitytrails(self, domain: str) -> Optional[Dict[str, Any]]:
        """Check SecurityTrails for domain information."""
        try:
            api_key = self.api_keys["securitytrails"]
            headers = {"apikey": api_key}
            
            response = await self.client.get(
                f"https://api.securitytrails.com/v1/domain/{domain}",
                headers=headers,
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def _check_censys(self, domain: str) -> Optional[Dict[str, Any]]:
        """Check Censys for domain information."""
        try:
            api_key = self.api_keys["censys"]
            # Censys requires API ID and secret
            # This is a placeholder for actual implementation
            return {"message": "Censys requires API ID and secret configuration"}
        except Exception as e:
            return {"error": str(e)}
