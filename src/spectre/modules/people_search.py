"""
People search OSINT module.

Performs people search across various databases.
"""

import time
from typing import Any, Dict, Optional

from .base import BaseModule, ModuleResult


class PeopleSearchModule(BaseModule):
    """Module for people search."""
    
    @property
    def name(self) -> str:
        return "people_search"
    
    @property
    def description(self) -> str:
        return "People search services (Whitepages, Pipl, FullContact, Clearbit)"
    
    async def search(
        self,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        name: Optional[str] = None,
    ) -> ModuleResult:
        """
        Perform people search.
        
        Args:
            email: Optional email address
            phone: Optional phone number
            name: Optional name
            
        Returns:
            ModuleResult with people search data
        """
        start_time = time.time()
        results = {}
        total_results = 0
        
        # Check Whitepages
        if self.has_required_api_key("whitepages"):
            whitepages_results = await self._check_whitepages(email, phone, name)
            if whitepages_results:
                results["whitepages"] = whitepages_results
                total_results += len(whitepages_results)
        
        # Check Pipl
        if self.has_required_api_key("pipl"):
            pipl_results = await self._check_pipl(email, phone, name)
            if pipl_results:
                results["pipl"] = pipl_results
                total_results += 1
        
        # Check FullContact
        if self.has_required_api_key("fullcontact"):
            fc_results = await self._check_fullcontact(email, phone, name)
            if fc_results:
                results["fullcontact"] = fc_results
                total_results += 1
        
        # Check Clearbit
        if self.has_required_api_key("clearbit"):
            clearbit_results = await self._check_clearbit(email, phone, name)
            if clearbit_results:
                results["clearbit"] = clearbit_results
                total_results += 1
        
        execution_time = (time.time() - start_time) * 1000
        
        return ModuleResult(
            module_name=self.name,
            success=True,
            data=results,
            results_count=total_results,
            execution_time_ms=execution_time,
        )
    
    async def _check_whitepages(
        self,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        name: Optional[str] = None,
    ) -> Optional[list]:
        """Check Whitepages for person information."""
        try:
            api_key = self.api_keys["whitepages"]
            params = {"api_key": api_key}
            
            if email:
                params["email"] = email
            if phone:
                params["phone"] = phone
            if name:
                params["name"] = name
            
            response = await self.client.get(
                "https://api.whitepages.com/3.0/person_search.json",
                params=params,
            )
            
            if response.status_code == 200:
                data = response.json()
                return data.get("results", [])
            else:
                return [{"error": f"API returned {response.status_code}"}]
        except Exception as e:
            return [{"error": str(e)}]
    
    async def _check_pipl(
        self,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        name: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """Check Pipl for person information."""
        try:
            api_key = self.api_keys["pipl"]
            headers = {"Authorization": f"Bearer {api_key}"}
            
            # Build query
            query = {}
            if email:
                query["email"] = email
            if phone:
                query["phone"] = phone
            if name:
                query["first_name"] = name.split()[0] if len(name.split()) > 0 else name
                if len(name.split()) > 1:
                    query["last_name"] = " ".join(name.split()[1:])
            
            response = await self.client.post(
                "https://api.pipl.com/v5/search/",
                headers=headers,
                json=query,
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def _check_fullcontact(
        self,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        name: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """Check FullContact for person information."""
        try:
            api_key = self.api_keys["fullcontact"]
            headers = {"Authorization": f"Bearer {api_key}"}
            
            if email:
                response = await self.client.get(
                    f"https://api.fullcontact.com/v3/person.enrich",
                    headers=headers,
                    params={"email": email},
                )
            elif phone:
                response = await self.client.get(
                    f"https://api.fullcontact.com/v3/person.enrich",
                    headers=headers,
                    params={"phone": phone},
                )
            else:
                return {"message": "Email or phone required for FullContact"}
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def _check_clearbit(
        self,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        name: Optional[str] = None,
    ) -> Optional[Dict[str, Any]]:
        """Check Clearbit for person information."""
        try:
            api_key = self.api_keys["clearbit"]
            headers = {"Authorization": f"Bearer {api_key}"}
            
            if email:
                response = await self.client.get(
                    f"https://person.clearbit.com/v2/people/combined/find",
                    headers=headers,
                    params={"email": email},
                )
            else:
                return {"message": "Email required for Clearbit"}
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"API returned {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
