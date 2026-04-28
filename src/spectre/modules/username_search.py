"""
Username search module for Spectre OSINT tool.

Searches for username availability and presence across multiple platforms.
"""

import httpx
from typing import Dict, List, Optional

from .base import BaseModule, ModuleResult


class UsernameSearchModule(BaseModule):
    """Module for username search across platforms."""
    
    name = "username_search"
    description = "Search for username across social media and other platforms"
    
    def __init__(self, config: Dict):
        """
        Initialize username search module.
        
        Args:
            config: Module configuration
        """
        super().__init__(config)
        self.enabled = config.get("enabled", True)
        
        # Platform URLs to check
        self.platforms = {
            "twitter": "https://twitter.com/{}",
            "github": "https://github.com/{}",
            "reddit": "https://reddit.com/user/{}",
            "instagram": "https://instagram.com/{}",
            "linkedin": "https://linkedin.com/in/{}",
            "youtube": "https://youtube.com/@{}",
            "tiktok": "https://tiktok.com/@{}",
        }
    
    async def search(self, query: Dict[str, Optional[str]]) -> ModuleResult:
        """
        Search for username across platforms.
        
        Args:
            query: Search query with 'username' field
            
        Returns:
            ModuleResult with platform availability
        """
        username = query.get("username")
        
        if not username:
            return ModuleResult(
                module_name=self.name,
                success=False,
                error="No username provided in query",
                results_count=0,
                execution_time_ms=0.0,
            )
        
        try:
            results = []
            
            async with httpx.AsyncClient(timeout=5.0, follow_redirects=True) as client:
                for platform, url_template in self.platforms.items():
                    try:
                        url = url_template.format(username)
                        response = await client.head(url)
                        
                        # Check if profile exists (200 or 302 usually means exists)
                        exists = response.status_code in [200, 301, 302]
                        
                        results.append({
                            "platform": platform,
                            "url": url,
                            "exists": exists,
                            "status_code": response.status_code,
                        })
                    except Exception:
                        results.append({
                            "platform": platform,
                            "url": url_template.format(username),
                            "exists": False,
                            "status_code": None,
                        })
            
            return ModuleResult(
                module_name=self.name,
                success=True,
                data={"username": username, "platforms": results},
                results_count=len(results),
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
