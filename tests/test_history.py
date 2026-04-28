"""
Unit tests for search history system.
"""

import pytest

from spectre.config import HistoryConfig
from spectre.utils.history import HistoryEntry, HistoryManager


class TestHistoryManager:
    """Test HistoryManager class."""
    
    def test_add_entry(self):
        """Test adding a history entry."""
        config = HistoryConfig()
        manager = HistoryManager(config)
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        entry_id = manager.add_entry(
            query=query,
            execution_time=1.5,
            results_count=10,
            modules_run=5,
        )
        
        assert entry_id is not None
        assert entry_id > 0
        
        manager.history_file.unlink(missing_ok=True)
    
    def test_add_entry_disabled(self):
        """Test that adding entry returns None when history is disabled."""
        config = HistoryConfig(enabled=False)
        manager = HistoryManager(config)
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        entry_id = manager.add_entry(
            query=query,
            execution_time=1.5,
            results_count=10,
            modules_run=5,
        )
        
        assert entry_id is None
    
    def test_get_entries(self):
        """Test retrieving history entries."""
        config = HistoryConfig()
        manager = HistoryManager(config)
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        manager.add_entry(query, 1.0, 5, 3)
        manager.add_entry(query, 2.0, 10, 5)
        
        entries = manager.get_entries(limit=10)
        
        assert len(entries) == 2
        assert all(isinstance(e, HistoryEntry) for e in entries)
        assert entries[0].id > entries[1].id  # Most recent first
        
        manager.history_file.unlink(missing_ok=True)
    
    def test_get_entry_by_id(self):
        """Test retrieving a specific entry by ID."""
        config = HistoryConfig()
        manager = HistoryManager(config)
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        entry_id = manager.add_entry(query, 1.0, 5, 3)
        
        entry = manager.get_entry(entry_id)
        
        assert entry is not None
        assert entry.id == entry_id
        assert entry.query == query
        assert entry.execution_time == 1.0
        
        manager.history_file.unlink(missing_ok=True)
    
    def test_clear_history(self):
        """Test clearing all history."""
        config = HistoryConfig()
        manager = HistoryManager(config)
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        manager.add_entry(query, 1.0, 5, 3)
        manager.add_entry(query, 2.0, 10, 5)
        
        entries_before = len(manager.get_entries())
        assert entries_before == 2
        
        manager.clear()
        
        entries_after = len(manager.get_entries())
        assert entries_after == 0
        
        manager.history_file.unlink(missing_ok=True)
    
    def test_get_nonexistent_entry(self):
        """Test retrieving a non-existent entry."""
        config = HistoryConfig()
        manager = HistoryManager(config)
        
        entry = manager.get_entry(99999)
        
        assert entry is None
    
    def test_delete_entry(self):
        """Test deleting a specific entry."""
        config = HistoryConfig()
        manager = HistoryManager(config)
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        entry_id = manager.add_entry(query, 1.0, 5, 3)
        
        deleted = manager.delete_entry(entry_id)
        
        assert deleted is True
        assert manager.get_entry(entry_id) is None
        
        manager.history_file.unlink(missing_ok=True)
    
    def test_delete_nonexistent_entry(self):
        """Test deleting a non-existent entry."""
        config = HistoryConfig()
        manager = HistoryManager(config)
        
        deleted = manager.delete_entry(99999)
        
        assert deleted is False
    
    def test_prune_old_entries(self):
        """Test that old entries are pruned when exceeding max_entries."""
        config = HistoryConfig(max_entries=5)
        manager = HistoryManager(config)
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        
        # Add more entries than max
        for i in range(10):
            manager.add_entry(query, 1.0, 5, 3)
        
        entries = manager.get_entries()
        
        # Should have at most max_entries
        assert len(entries) <= 5
        
        manager.history_file.unlink(missing_ok=True)
    
    def test_get_stats(self):
        """Test getting history statistics."""
        config = HistoryConfig()
        manager = HistoryManager(config)
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        manager.add_entry(query, 1.0, 5, 3)
        manager.add_entry(query, 2.0, 10, 5)
        
        stats = manager.get_stats()
        
        assert "history_file" in stats
        assert "total_entries" in stats
        assert "max_entries" in stats
        assert "avg_execution_time" in stats
        assert "avg_results_count" in stats
        assert "enabled" in stats
        assert stats["total_entries"] == 2
        assert stats["max_entries"] == 1000
        assert stats["enabled"] is True
        
        manager.history_file.unlink(missing_ok=True)
    
    def test_history_entry_model(self):
        """Test HistoryEntry model."""
        entry = HistoryEntry(
            id=1,
            timestamp="2024-01-01T00:00:00",
            query={"email": "test@example.com"},
            execution_time=1.5,
            results_count=10,
            modules_run=5,
        )
        
        assert entry.id == 1
        assert entry.query["email"] == "test@example.com"
        assert entry.execution_time == 1.5
