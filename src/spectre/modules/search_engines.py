"""
Search engine OSINT module.

Searches across multiple search engines for information about the target.
"""

import time
from typing import Any, Dict, Optional

import httpx
from .base import BaseModule, ModuleResult


class SearchEnginesModule(BaseModule):
    """Module for searching across multiple search engines."""
    
    @property
    def name(self) -> str:
        return "search_engines"
    
    @property
    def description(self) -> str:
        return "Search engines (Google, Bing, DuckDuckGo, Yandex)"
    
    async def search(
        self,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        name: Optional[str] = None,
    ) -> ModuleResult:
        """
        Search across multiple search engines.
        
        Args:
            email: Optional email address
            phone: Optional phone number
            name: Optional name
            
        Returns:
            ModuleResult with search results
        """
        start_time = time.time()
        results = {}
        total_results = 0
        
        # Build search queries
        queries = self._build_queries(email, phone, name)
        
        # Search Google (if API key available)
        if self.has_required_api_key("google_search") and self.has_required_api_key("google_cx"):
            google_results = await self._search_google(queries)
            if google_results:
                results["google"] = google_results
                total_results += len(google_results.get("items", []))
        
        # Search Bing (if API key available)
        if self.has_required_api_key("bing_search"):
            bing_results = await self._search_bing(queries)
            if bing_results:
                results["bing"] = bing_results
                total_results += len(bing_results.get("webPages", {}).get("value", []))
        
        # Search DuckDuckGo (no API required)
        ddg_results = await self._search_duckduckgo(queries)
        if ddg_results:
            results["duckduckgo"] = ddg_results
            total_results += len(ddg_results)
        
        execution_time = (time.time() - start_time) * 1000
        
        return ModuleResult(
            module_name=self.name,
            success=True,
            data=results,
            results_count=total_results,
            execution_time_ms=execution_time,
        )
    
    def _build_queries(
        self,
        email: Optional[str] = None,
        phone: Optional[str] = None,
        name: Optional[str] = None,
    ) -> list[str]:
        """Build search queries from identifiers."""
        queries = []
        
        if email:
            queries.extend([
                f'"{email}"',
                f'"{email}" filetype:txt',
                f'"{email}" site:linkedin.com',
                f'"{email}" site:twitter.com',
            ])
        
        if phone:
            queries.extend([
                f'"{phone}"',
                f'"{phone}" site:linkedin.com',
                f'"{phone}" site:facebook.com',
            ])
        
        if name:
            queries.extend([
                f'"{name}"',
                f'"{name}" email',
                f'"{name}" phone',
                f'"{name}" site:linkedin.com',
            ])
        
        return queries
    
    async def _search_google(self, queries: list[str]) -> Optional[Dict[str, Any]]:
        """Search using Google Custom Search API."""
        try:
            api_key = self.api_keys["google_search"]
            cx = self.api_keys["google_cx"]
            
            all_results = []
            for query in queries[:3]:  # Limit to 3 queries
                params = {
                    "key": api_key,
                    "cx": cx,
                    "q": query,
                    "num": 10,
                }
                response = await self.client.get(
                    "https://www.googleapis.com/customsearch/v1",
                    params=params,
                )
                if response.status_code == 200:
                    data = response.json()
                    all_results.extend(data.get("items", []))
            
            return {"items": all_results}
        except Exception as e:
            return {"error": str(e)}
    
    async def _search_bing(self, queries: list[str]) -> Optional[Dict[str, Any]]:
        """Search using Bing Search API."""
        try:
            api_key = self.api_keys["bing_search"]
            
            headers = {"Ocp-Apim-Subscription-Key": api_key}
            all_results = []
            
            for query in queries[:3]:  # Limit to 3 queries
                params = {"q": query, "count": 10}
                response = await self.client.get(
                    "https://api.bing.microsoft.com/v7.0/search",
                    headers=headers,
                    params=params,
                )
                if response.status_code == 200:
                    data = response.json()
                    all_results.extend(data.get("webPages", {}).get("value", []))
            
            return {"webPages": {"value": all_results}}
        except Exception as e:
            return {"error": str(e)}
    
    async def _search_duckduckgo(self, queries: list[str]) -> Optional[Dict[str, Any]]:
        """Search using DuckDuckGo (no API required)."""
        try:
            all_results = []
            
            for query in queries[:3]:  # Limit to 3 queries
                params = {"q": query, "format": "json"}
                response = await self.client.get(
                    "https://api.duckduckgo.com/",
                    params=params,
                )
                if response.status_code == 200:
                    data = response.json()
                    # Extract related topics
                    related_topics = data.get("RelatedTopics", [])
                    for topic in related_topics:
                        if "Text" in topic and "FirstURL" in topic:
                            all_results.append({
                                "title": topic.get("Text", ""),
                                "url": topic.get("FirstURL", ""),
                            })
            
            return all_results
        except Exception as e:
            return {"error": str(e)}
