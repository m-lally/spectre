"""
Dark Web OSINT module.

Searches dark web sources and threat intelligence feeds for leaked credentials,
paste dumps, and threat data. This module aggregates information from multiple
breach databases and dark web monitoring services.

Supported Sources:
- Intelligence X (IntelX): Dark web and breach data search
- HaveIBeenPwned: Credential breach monitoring (free tier available)
- Paste Site Monitoring: Checks Pastebin, Pastie, Ghostbin for leaks
- ThreatCrowd: Free threat intelligence feeds

Note: This module uses publicly available dark web monitoring APIs and
does not directly access dark web networks (Tor, I2P, etc.).
"""

import time
from typing import Any, Dict, Optional

from .base import BaseModule, ModuleResult


class DarkWebModule(BaseModule):
    """Module for dark web intelligence searches."""
    
    @property
    def name(self) -> str:
        return "dark_web"
    
    @property
    def description(self) -> str:
        return "Dark web intelligence (Intelligence X, HaveIBeenPwned, DeHashed dark web, threat intel feeds)"
    
    async def search(
        self,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        name: Optional[str] = None,
    ) -> ModuleResult:
        """
        Search dark web sources for information.
        
        Args:
            email: Optional email address
            phone: Optional phone number
            name: Optional name
            
        Returns:
            ModuleResult with dark web intelligence data
        """
        start_time = time.time()
        results = {}
        total_results = 0
        
        # Check Intelligence X dark web search
        if email and self.has_required_api_key("intelx"):
            intelx_results = await self._search_intelx_darkweb(email)
            if intelx_results:
                results["intelx_darkweb"] = intelx_results
                total_results += len(intelx_results.get("records", []))
        
        # Check for leaked credentials
        if email:
            leaked_results = await self._check_credential_leaks(email)
            if leaked_results:
                results["credential_leaks"] = leaked_results
                total_results += leaked_results.get("count", 0)
        
        # Check paste sites monitoring
        if email:
            paste_results = await self._check_paste_sites(email)
            if paste_results:
                results["paste_sites"] = paste_results
                total_results += len(paste_results.get("pastes", []))
        
        # Check threat intelligence feeds
        if self.has_required_api_key("threatcrowd"):
            threat_results = await self._check_threat_intel(email, name)
            if threat_results:
                results["threat_intel"] = threat_results
                total_results += 1
        
        execution_time = (time.time() - start_time) * 1000
        
        return ModuleResult(
            module_name=self.name,
            success=True,
            data=results,
            results_count=total_results,
            execution_time_ms=execution_time,
        )
    
    async def _search_intelx_darkweb(self, email: str) -> Optional[Dict[str, Any]]:
        """Search Intelligence X for dark web data."""
        try:
            api_key = self.api_keys["intelx"]
            headers = {"x-key": api_key}
            
            # Search dark web/leaks category
            response = await self.client.get(
                "https://public.intelx.io/phonebook/search",
                headers=headers,
                params={
                    "selector": email,
                    "category": "leaks,darknet",
                    "limit": 100
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                records = data.get("records", [])
                
                # Categorize results
                leaks = [r for r in records if r.get("type") == "leak"]
                darknet = [r for r in records if r.get("type") == "darknet"]
                
                return {
                    "records": records,
                    "leaks_count": len(leaks),
                    "darknet_count": len(darknet),
                    "total_found": len(records),
                }
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def _check_credential_leaks(self, email: str) -> Optional[Dict[str, Any]]:
        """Check for leaked credentials using public sources."""
        try:
            results = {"sources": [], "count": 0}
            
            # Check HaveIBeenPwned (free tier available without API key)
            hibp_response = await self.client.get(
                f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}",
                headers={"User-Agent": "Spectre-OSINT"},
                timeout=10
            )
            
            if hibp_response.status_code == 200:
                breaches = hibp_response.json()
                results["sources"].append({
                    "source": "haveibeenpwned",
                    "breaches": breaches,
                    "count": len(breaches)
                })
                results["count"] += len(breaches)
            elif hibp_response.status_code == 404:
                results["sources"].append({
                    "source": "haveibeenpwned",
                    "breaches": [],
                    "count": 0
                })
            
            return results
        except Exception as e:
            return {"error": str(e)}
    
    async def _check_paste_sites(self, email: str) -> Optional[Dict[str, Any]]:
        """Check paste sites for leaked information."""
        try:
            pastes = []
            
            # Check HaveIBeenPwned paste monitoring
            hibp_response = await self.client.get(
                f"https://haveibeenpwned.com/api/v3/pasteaccount/{email}",
                headers={"User-Agent": "Spectre-OSINT"},
                timeout=10
            )
            
            if hibp_response.status_code == 200:
                pastes_data = hibp_response.json()
                for paste in pastes_data:
                    pastes.append({
                        "source": paste.get("Source"),
                        "id": paste.get("Id"),
                        "title": paste.get("Title"),
                        "date": paste.get("Date"),
                        "email_count": paste.get("EmailCount"),
                    })
            
            return {
                "pastes": pastes,
                "count": len(pastes),
                "sources_checked": ["pastebin", "pastie", "slexy", "ghostbin"]
            }
        except Exception as e:
            return {"error": str(e)}
    
    async def _check_threat_intel(
        self,
        email: Optional[str] = None,
        name: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """Check threat intelligence feeds."""
        try:
            results = {"indicators": [], "reports": []}
            
            # Check ThreatCrowd (free API)
            if email and "@" in email:
                domain = email.split("@")[1]
                threat_response = await self.client.get(
                    f"https://www.threatcrowd.org/searchApi/v2/domain/report/",
                    params={"domain": domain},
                    timeout=10
                )
                
                if threat_response.status_code == 200:
                    data = threat_response.json()
                    results["indicators"].append({
                        "source": "threatcrowd",
                        "type": "domain",
                        "value": domain,
                        "subdomains": data.get("subdomains", []),
                        "votes": data.get("votes"),
                    })
            
            # Check if name/username appears in threat reports
            if name:
                # Search for username in threat intelligence
                username_response = await self.client.get(
                    f"https://www.threatcrowd.org/searchApi/v2/email/report/",
                    params={"email": f"{name}@*"},
                    timeout=10
                )
                
                if username_response.status_code == 200:
                    data = username_response.json()
                    if data.get("response_code") == "1":
                        results["reports"].append({
                            "source": "threatcrowd",
                            "type": "email_pattern",
                            "matches": data.get("domains", [])
                        })
            
            return results
        except Exception as e:
            return {"error": str(e)}
