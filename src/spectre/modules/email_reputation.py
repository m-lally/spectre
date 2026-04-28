"""
Email reputation OSINT module.

Checks email reputation across various security services.
"""

import time
from typing import Any, Dict, Optional

from .base import BaseModule, ModuleResult


class EmailReputationModule(BaseModule):
    """Module for checking email reputation."""
    
    @property
    def name(self) -> str:
        return "email_reputation"
    
    @property
    def description(self) -> str:
        return "Email reputation services (VirusTotal, AbuseIPDB, EmailRep, Hunter)"
    
    async def search(
        self,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        name: Optional[str] = None,
    ) -> ModuleResult:
        """
        Check email reputation.
        
        Args:
            email: Optional email address
            phone: Optional phone number (not used)
            name: Optional name (not used)
            
        Returns:
            ModuleResult with reputation data
        """
        start_time = time.time()
        results = {}
        total_results = 0
        
        if not email:
            return ModuleResult(
                module_name=self.name,
                success=True,
                data={"message": "No email provided"},
                results_count=0,
                execution_time_ms=0,
            )
        
        # Check VirusTotal
        if self.has_required_api_key("virustotal"):
            vt_results = await self._check_virustotal(email)
            if vt_results:
                results["virustotal"] = vt_results
                total_results += 1
        
        # Check AbuseIPDB
        if self.has_required_api_key("abuseipdb"):
            abuse_results = await self._check_abuseipdb(email)
            if abuse_results:
                results["abuseipdb"] = abuse_results
                total_results += 1
        
        # Check EmailRep
        if self.has_required_api_key("emailrep"):
            emailrep_results = await self._check_emailrep(email)
            if emailrep_results:
                results["emailrep"] = emailrep_results
                total_results += 1
        
        # Check Hunter.io
        if self.has_required_api_key("hunter"):
            hunter_results = await self._check_hunter(email)
            if hunter_results:
                results["hunter"] = hunter_results
                total_results += len(hunter_results.get("data", {}).get("emails", []))
        
        execution_time = (time.time() - start_time) * 1000
        
        return ModuleResult(
            module_name=self.name,
            success=True,
            data=results,
            results_count=total_results,
            execution_time_ms=execution_time,
        )
    
    async def _check_virustotal(self, email: str) -> Optional[Dict[str, Any]]:
        """Check VirusTotal for email reputation."""
        try:
            api_key = self.api_keys["virustotal"]
            headers = {"x-apikey": api_key}
            
            # Get email address ID
            url_id = email.replace("@", "-").replace(".", "-")
            response = await self.client.get(
                f"https://www.virustotal.com/api/v3/emails/{url_id}",
                headers=headers,
            )
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                return {"message": "Email not found in VirusTotal"}
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def _check_abuseipdb(self, email: str) -> Optional[Dict[str, Any]]:
        """Check AbuseIPDB for email reputation."""
        try:
            api_key = self.api_keys["abuseipdb"]
            headers = {"Key": api_key}
            
            # Note: AbuseIPDB primarily checks IPs, not emails
            # This is a placeholder for email-related checks
            return {"message": "AbuseIPDB primarily checks IP addresses"}
        except Exception as e:
            return {"error": str(e)}
    
    async def _check_emailrep(self, email: str) -> Optional[Dict[str, Any]]:
        """Check EmailRep.io for email reputation."""
        try:
            api_key = self.api_keys["emailrep"]
            headers = {"Key": api_key, "User-Agent": "Spectre-OSINT"}
            
            response = await self.client.get(
                f"https://emailrep.io/{email}",
                headers=headers,
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def _check_hunter(self, email: str) -> Optional[Dict[str, Any]]:
        """Check Hunter.io for email information."""
        try:
            api_key = self.api_keys["hunter"]
            params = {"api_key": api_key, "email": email}
            
            response = await self.client.get(
                "https://api.hunter.io/v2/email-finder",
                params=params,
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
