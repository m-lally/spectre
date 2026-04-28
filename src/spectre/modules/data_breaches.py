"""
Data breach OSINT module.

Checks if email or phone has been involved in data breaches.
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
        return "Data breach databases (HaveIBeenPwned, BreachDirectory, DeHashed)"
    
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
