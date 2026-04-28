"""
Data breach OSINT module.

Checks if email or phone has been involved in known data breaches across multiple
breach databases and monitoring services. This module aggregates breach data from
both free and premium sources.

Supported Sources:
- HaveIBeenPwned: Comprehensive breach database with free tier
- BreachDirectory: Aggregated breach search service
- DeHashed: Premium breach database with advanced search
- Intelligence X (IntelX): Dark web and breach data intelligence
- Leak-Lookup: Multi-source breach aggregator
- Scattered Secrets: Credential breach monitoring with SHA256 hashing

Input Types:
- Email addresses: Checked across all supported breach databases
- Phone numbers: Limited support (DeHashed)

Note: Some sources require API keys. Free tiers are available for most services
with rate limits.
"""

import time
from typing import Any, Dict, Optional

from .base import BaseModule, ModuleResult


class DataBreachesModule(BaseModule):
    """Module for checking data breaches."""
    
    @property
    def name(self) -> str:
        return "data_breaches"
    
    @property
    def description(self) -> str:
        return "Data breach databases (HaveIBeenPwned, BreachDirectory, DeHashed, IntelX, Leak-Lookup, ScatteredSecrets)"
    
    async def search(
        self,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        name: Optional[str] = None,
    ) -> ModuleResult:
        """
        Check data breaches for email or phone.
        
        Args:
            email: Optional email address
            phone: Optional phone number
            name: Optional name (not used for breach checks)
            
        Returns:
            ModuleResult with breach data
        """
        start_time = time.time()
        results = {}
        total_results = 0
        
        # Check HaveIBeenPwned
        if email and self.has_required_api_key("haveibeenpwned"):
            hibp_results = await self._check_haveibeenpwned(email)
            if hibp_results:
                results["haveibeenpwned"] = hibp_results
                total_results += len(hibp_results)
        
        # Check BreachDirectory
        if email and self.has_required_api_key("breachdirectory"):
            bd_results = await self._check_breachdirectory(email)
            if bd_results:
                results["breachdirectory"] = bd_results
                total_results += len(bd_results)
        
        # Check DeHashed
        if (email or phone) and self.has_required_api_key("dehashed"):
            dehashed_results = await self._check_dehashed(email, phone)
            if dehashed_results:
                results["dehashed"] = dehashed_results
                total_results += len(dehashed_results)
        
        # Check IntelX (Intelligence X)
        if email and self.has_required_api_key("intelx"):
            intelx_results = await self._check_intelx(email)
            if intelx_results:
                results["intelx"] = intelx_results
                total_results += len(intelx_results.get("records", []))
        
        # Check Leak-Lookup
        if email and self.has_required_api_key("leaklookup"):
            leaklookup_results = await self._check_leaklookup(email)
            if leaklookup_results:
                results["leaklookup"] = leaklookup_results
                total_results += len(leaklookup_results.get("data", []))
        
        # Check Scattered Secrets
        if email and self.has_required_api_key("scatteredsecrets"):
            scattered_results = await self._check_scattered_secrets(email)
            if scattered_results:
                results["scattered_secrets"] = scattered_results
                total_results += 1
        
        execution_time = (time.time() - start_time) * 1000
        
        return ModuleResult(
            module_name=self.name,
            success=True,
            data=results,
            results_count=total_results,
            execution_time_ms=execution_time,
        )
    
    async def _check_haveibeenpwned(self, email: str) -> Optional[list]:
        """Check HaveIBeenPwned API for email breaches."""
        try:
            api_key = self.api_keys["haveibeenpwned"]
            headers = {"hibp-api-key": api_key, "User-Agent": "Spectre-OSINT"}
            
            response = await self.client.get(
                f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}",
                headers=headers,
            )
            
            if response.status_code == 200:
                return response.json()
            elif response.status_code == 404:
                return []  # No breaches found
            else:
                return [{"error": f"API returned {response.status_code}"}]
        except Exception as e:
            return [{"error": str(e)}]
    
    async def _check_breachdirectory(self, email: str) -> Optional[list]:
        """Check BreachDirectory API for email breaches."""
        try:
            api_key = self.api_keys["breachdirectory"]
            
            params = {"key": api_key, "query": email}
            response = await self.client.get(
                "https://breachdirectory.org/api/v1/breaches",
                params=params,
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("results", [])
            else:
                return [{"error": f"API returned {response.status_code}"}]
        except Exception as e:
            return [{"error": str(e)}]
    
    async def _check_dehashed(
        self,
        email: Optional[str] = None,
        phone: Optional[str] = None,
    ) -> Optional[list]:
        """Check DeHashed API for breaches."""
        try:
            api_key = self.api_keys["dehashed"]
            headers = {"Authorization": f"Bearer {api_key}"}
            
            query_parts = []
            if email:
                query_parts.append(f'email:"{email}"')
            if phone:
                query_parts.append(f'phone:"{phone}"')
            
            if not query_parts:
                return []
            
            query = " AND ".join(query_parts)
            params = {"query": query, "size": 100}
            
            response = await self.client.get(
                "https://api.dehashed.com/search",
                headers=headers,
                params=params,
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("entries", [])
            else:
                return [{"error": f"API returned {response.status_code}"}]
        except Exception as e:
            return [{"error": str(e)}]
    
    async def _check_intelx(self, email: str) -> Optional[Dict[str, Any]]:
        """Check Intelligence X for email breaches."""
        try:
            api_key = self.api_keys["intelx"]
            headers = {"x-key": api_key}
            
            # First search for the email
            search_response = await self.client.get(
                f"https://public.intelx.io/phonebook/search",
                headers=headers,
                params={"selector": email, "limit": 100}
            )
            
            if search_response.status_code == 200:
                search_data = search_response.json()
                records = search_data.get("records", [])
                
                # Filter for breach data
                breach_records = [r for r in records if r.get("type") == "breach"]
                
                return {
                    "records": breach_records,
                    "total_found": len(records),
                    "breach_count": len(breach_records)
                }
            elif search_response.status_code == 404:
                return {"records": [], "message": "No breaches found"}
            else:
                return {"error": f"API returned {search_response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def _check_leaklookup(self, email: str) -> Optional[Dict[str, Any]]:
        """Check Leak-Lookup for email breaches."""
        try:
            api_key = self.api_keys["leaklookup"]
            
            response = await self.client.get(
                "https://leak-lookup.com/api/search",
                params={"key": api_key, "type": "email", "query": email}
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "data": data.get("data", []),
                    "found": data.get("found", False),
                    "count": len(data.get("data", []))
                }
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def _check_scattered_secrets(self, email: str) -> Optional[Dict[str, Any]]:
        """Check Scattered Secrets for email breaches."""
        try:
            api_key = self.api_keys["scatteredsecrets"]
            
            # Scattered Secrets uses email hash for lookup
            import hashlib
            email_hash = hashlib.sha256(email.lower().encode()).hexdigest()
            
            response = await self.client.get(
                f"https://api.scatteredsecrets.com/v1/breach/{email_hash}",
                headers={"Authorization": f"Bearer {api_key}"}
            )
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "breaches": data.get("breaches", []),
                    "breach_count": len(data.get("breaches", [])),
                    "email": email
                }
            elif response.status_code == 404:
                return {"breaches": [], "message": "No breaches found"}
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
