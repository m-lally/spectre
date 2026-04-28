"""
Email reputation OSINT module.

Checks email reputation, deliverability, and security status across various
verification and reputation services. This module helps identify disposable emails,
malicious addresses, and verify email deliverability.

Supported Sources:
- VirusTotal: Security reputation and malware association checks
- EmailRep.io: Email reputation scoring with free tier (no API key required)
- Hunter.io: Email verification and domain search
- Reacher.email: Real-time SMTP verification with free tier available
- NeverBounce: Email validation with correction suggestions
- ZeroBounce: Comprehensive email validation with status codes

Checks Performed:
- Syntax validation
- MX record verification
- SMTP server reachability
- Disposable email detection
- Reputation scoring
- Deliverability prediction

Note: EmailRep offers a free tier without API key. Other services require
API keys with varying free tier allowances.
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
        return "Email reputation services (VirusTotal, EmailRep, Hunter, Reacher, NeverBounce, ZeroBounce)"
    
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
        
        # Check EmailRep (free tier available)
        emailrep_results = await self._check_emailrep(email)
        if emailrep_results and "error" not in emailrep_results:
            results["emailrep"] = emailrep_results
            total_results += 1
        
        # Check Hunter.io
        if self.has_required_api_key("hunter"):
            hunter_results = await self._check_hunter(email)
            if hunter_results:
                results["hunter"] = hunter_results
                total_results += len(hunter_results.get("data", {}).get("emails", []))
        
        # Check Reacher.email (free tier available)
        if self.has_required_api_key("reacher"):
            reacher_results = await self._check_reacher(email)
            if reacher_results:
                results["reacher"] = reacher_results
                total_results += 1
        
        # Check NeverBounce
        if self.has_required_api_key("neverbounce"):
            neverbounce_results = await self._check_neverbounce(email)
            if neverbounce_results:
                results["neverbounce"] = neverbounce_results
                total_results += 1
        
        # Check ZeroBounce
        if self.has_required_api_key("zerobounce"):
            zerobounce_results = await self._check_zerobounce(email)
            if zerobounce_results:
                results["zerobounce"] = zerobounce_results
                total_results += 1
        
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
    
    async def _check_emailrep(self, email: str) -> Optional[Dict[str, Any]]:
        """Check EmailRep.io for email reputation (free tier available)."""
        try:
            # EmailRep has a free tier that doesn't require API key
            headers = {"User-Agent": "Spectre-OSINT"}
            
            response = await self.client.get(
                f"https://emailrep.io/{email}",
                headers=headers,
            )
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 429:
                return {"error": "Rate limit exceeded - try again later"}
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
    
    async def _check_reacher(self, email: str) -> Optional[Dict[str, Any]]:
        """Check Reacher.email for email verification."""
        try:
            api_key = self.api_keys.get("reacher")
            headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
            
            response = await self.client.get(
                f"https://api.reacher.email/v1/check/{email}",
                headers=headers,
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "is_valid": data.get("is_reachable") == "reachable",
                    "is_reachable": data.get("is_reachable"),
                    "syntax": data.get("syntax", {}),
                    "mx": data.get("mx", {}),
                    "smtp": data.get("smtp", {}),
                }
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def _check_neverbounce(self, email: str) -> Optional[Dict[str, Any]]:
        """Check NeverBounce for email verification."""
        try:
            api_key = self.api_keys["neverbounce"]
            
            response = await self.client.get(
                "https://api.neverbounce.com/v4/single/check",
                params={"key": api_key, "email": email}
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "result": data.get("result"),
                    "flags": data.get("flags", []),
                    "suggested_correction": data.get("suggested_correction"),
                    "is_valid": data.get("result") in ["valid", "catchall"],
                }
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def _check_zerobounce(self, email: str) -> Optional[Dict[str, Any]]:
        """Check ZeroBounce for email verification."""
        try:
            api_key = self.api_keys["zerobounce"]
            
            response = await self.client.get(
                "https://api.zerobounce.net/v2/validate",
                params={"api_key": api_key, "email": email}
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "status": data.get("status"),
                    "sub_status": data.get("sub_status"),
                    "domain": data.get("domain"),
                    "mx_found": data.get("mx_found") == "true",
                    "is_valid": data.get("status") == "valid",
                    "is_catchall": data.get("did_you_mean"),
                }
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
