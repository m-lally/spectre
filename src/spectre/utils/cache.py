"""
Caching system for Spectre OSINT tool.

Provides file-based caching of module results to improve performance
and reduce API calls.
"""

import hashlib
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, Optional

import diskcache
from pydantic import BaseModel


class CacheConfig(BaseModel):
    """Configuration for caching system."""
    
    enabled: bool = True
    ttl_hours: int = 24
    max_size_mb: int = 100
    cache_dir: Optional[Path] = None


class CacheManager:
    """Manages caching of OSINT module results."""
    
    def __init__(self, config: CacheConfig):
        """
        Initialize CacheManager.
        
        Args:
            config: Cache configuration
        """
        self.config = config
        self.cache_dir = config.cache_dir or Path.home() / ".spectre" / "cache"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Initialize diskcache
        self.cache = diskcache.Cache(
            str(self.cache_dir),
            size_limit=config.max_size_mb * 1024 * 1024,  # Convert MB to bytes
        )
    
    def _generate_key(self, query: Dict[str, Optional[str]], module_name: str) -> str:
        """
        Generate cache key from query and module name.
        
        Args:
            query: Query parameters
            module_name: Name of the module
            
        Returns:
            Cache key string
        """
        # Create a normalized query dict for hashing
        normalized_query = {
            k: v for k, v in query.items() if v is not None and v != ""
        }
        query_str = json.dumps(normalized_query, sort_keys=True)
        query_hash = hashlib.sha256(query_str.encode()).hexdigest()[:16]
        
        return f"{query_hash}:{module_name}"
    
    def get(self, query: Dict[str, Optional[str]], module_name: str) -> Optional[Dict[str, Any]]:
        """
        Get cached result for a query and module.
        
        Args:
            query: Query parameters
            module_name: Name of the module
            
        Returns:
            Cached result data or None if not found/expired
        """
        if not self.config.enabled:
            return None
        
        key = self._generate_key(query, module_name)
        
        try:
            cached = self.cache.get(key)
            if cached is None:
                return None
            
            # Check if cache entry has expired
            cached_time = cached.get("cached_at")
            if cached_time:
                cache_age = datetime.now() - datetime.fromisoformat(cached_time)
                ttl = timedelta(hours=self.config.ttl_hours)
                
                if cache_age > ttl:
                    # Cache expired, delete it
                    self.cache.delete(key)
                    return None
            
            return cached.get("data")
        except Exception:
            return None
    
    def set(
        self,
        query: Dict[str, Optional[str]],
        module_name: str,
        data: Dict[str, Any]
    ) -> None:
        """
        Cache result for a query and module.
        
        Args:
            query: Query parameters
            module_name: Name of the module
            data: Result data to cache
        """
        if not self.config.enabled:
            return
        
        key = self._generate_key(query, module_name)
        
        try:
            cache_entry = {
                "data": data,
                "cached_at": datetime.now().isoformat(),
                "module_name": module_name,
            }
            self.cache.set(key, cache_entry)
        except Exception:
            # If caching fails, continue without error
            pass
    
    def clear(self) -> None:
        """Clear all cached entries."""
        try:
            self.cache.clear()
        except Exception:
            pass
    
    def clear_module(self, module_name: str) -> None:
        """
        Clear all cached entries for a specific module.
        
        Args:
            module_name: Name of the module to clear
        """
        try:
            # Iterate through all keys and delete matching ones
            keys_to_delete = []
            for key in self.cache:
                if key.endswith(f":{module_name}"):
                    keys_to_delete.append(key)
            
            for key in keys_to_delete:
                self.cache.delete(key)
        except Exception:
            pass
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get cache statistics.
        
        Returns:
            Dictionary with cache statistics
        """
        try:
            return {
                "cache_dir": str(self.cache_dir),
                "size_bytes": self.cache.volume(),
                "size_mb": round(self.cache.volume() / (1024 * 1024), 2),
                "entry_count": len(self.cache),
                "enabled": self.config.enabled,
                "ttl_hours": self.config.ttl_hours,
            }
        except Exception:
            return {
                "cache_dir": str(self.cache_dir),
                "size_bytes": 0,
                "size_mb": 0,
                "entry_count": 0,
                "enabled": self.config.enabled,
                "ttl_hours": self.config.ttl_hours,
            }
    
    def close(self) -> None:
        """Close the cache."""
        try:
            self.cache.close()
        except Exception:
            pass
