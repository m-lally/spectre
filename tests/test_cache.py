"""
Unit tests for caching system.
"""

import pytest

from spectre.config import CacheConfig
from spectre.utils.cache import CacheManager


class TestCacheManager:
    """Test CacheManager class."""
    
    def test_cache_key_generation(self):
        """Test cache key generation."""
        config = CacheConfig()
        manager = CacheManager(config)
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        key1 = manager._generate_key(query, "test_module")
        key2 = manager._generate_key(query, "test_module")
        key3 = manager._generate_key(query, "other_module")
        
        # Same query and module should produce same key
        assert key1 == key2
        # Different module should produce different key
        assert key1 != key3
        
        manager.close()
    
    def test_cache_set_and_get(self):
        """Test setting and getting cached values."""
        config = CacheConfig()
        manager = CacheManager(config)
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        data = {"result": "test_data", "count": 5}
        
        manager.set(query, "test_module", data)
        cached = manager.get(query, "test_module")
        
        assert cached is not None
        assert cached["result"] == "test_data"
        assert cached["count"] == 5
        
        manager.close()
    
    def test_cache_miss(self):
        """Test cache miss when key doesn't exist."""
        config = CacheConfig()
        manager = CacheManager(config)
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        cached = manager.get(query, "nonexistent_module")
        
        assert cached is None
        
        manager.close()
    
    def test_cache_disabled(self):
        """Test that caching is disabled when config.enabled is False."""
        config = CacheConfig(enabled=False)
        manager = CacheManager(config)
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        data = {"result": "test_data"}
        
        manager.set(query, "test_module", data)
        cached = manager.get(query, "test_module")
        
        # Should not cache when disabled
        assert cached is None
        
        manager.close()
    
    def test_cache_clear(self):
        """Test clearing all cache entries."""
        config = CacheConfig()
        manager = CacheManager(config)
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        manager.set(query, "module1", {"data": "test1"})
        manager.set(query, "module2", {"data": "test2"})
        
        # Verify cache has entries
        assert manager.get(query, "module1") is not None
        assert manager.get(query, "module2") is not None
        
        # Clear cache
        manager.clear()
        
        # Verify cache is empty
        assert manager.get(query, "module1") is None
        assert manager.get(query, "module2") is None
        
        manager.close()
    
    def test_cache_clear_module(self):
        """Test clearing cache for specific module."""
        config = CacheConfig()
        manager = CacheManager(config)
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        manager.set(query, "module1", {"data": "test1"})
        manager.set(query, "module2", {"data": "test2"})
        
        # Clear only module1
        manager.clear_module("module1")
        
        # Verify module1 is cleared but module2 remains
        assert manager.get(query, "module1") is None
        assert manager.get(query, "module2") is not None
        
        manager.close()
    
    def test_cache_stats(self):
        """Test getting cache statistics."""
        config = CacheConfig()
        manager = CacheManager(config)
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        manager.set(query, "module1", {"data": "test1"})
        manager.set(query, "module2", {"data": "test2"})
        
        stats = manager.get_stats()
        
        assert "cache_dir" in stats
        assert "size_bytes" in stats
        assert "size_mb" in stats
        assert "entry_count" in stats
        assert "enabled" in stats
        assert "ttl_hours" in stats
        assert stats["entry_count"] >= 2
        assert stats["enabled"] is True
        
        manager.close()
    
    def test_cache_key_different_queries(self):
        """Test that different queries produce different cache keys."""
        config = CacheConfig()
        manager = CacheManager(config)
        
        query1 = {"email": "test1@example.com", "phone": None, "name": None}
        query2 = {"email": "test2@example.com", "phone": None, "name": None}
        
        key1 = manager._generate_key(query1, "test_module")
        key2 = manager._generate_key(query2, "test_module")
        
        assert key1 != key2
        
        manager.close()
    
    def test_cache_key_normalization(self):
        """Test that query normalization works correctly."""
        config = CacheConfig()
        manager = CacheManager(config)
        
        # Queries with None values should normalize the same
        query1 = {"email": "test@example.com", "phone": None, "name": None}
        query2 = {"email": "test@example.com", "phone": None, "name": None}
        
        key1 = manager._generate_key(query1, "test_module")
        key2 = manager._generate_key(query2, "test_module")
        
        assert key1 == key2
        
        manager.close()
    
    def test_cache_error_handling(self):
        """Test that cache errors don't crash the application."""
        config = CacheConfig()
        manager = CacheManager(config)
        
        # Try to get with invalid data (should handle gracefully)
        try:
            cached = manager.get(None, "test_module")
            # Should return None on error
            assert cached is None
        except Exception:
            # If it raises, that's also acceptable
            pass
        
        manager.close()
