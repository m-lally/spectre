"""
Search history management for Spectre OSINT tool.

Tracks past searches with query parameters, timestamps, and results.
"""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

from pydantic import BaseModel


class HistoryConfig(BaseModel):
    """Configuration for search history."""
    
    enabled: bool = True
    max_entries: int = 1000
    history_file: Optional[str] = None


class HistoryEntry(BaseModel):
    """A single history entry."""
    
    id: int
    timestamp: str
    query: Dict[str, Optional[str]]
    execution_time: float
    results_count: int
    modules_run: int


class HistoryManager:
    """Manages search history using SQLite."""
    
    def __init__(self, config: HistoryConfig):
        """
        Initialize HistoryManager.
        
        Args:
            config: History configuration
        """
        self.config = config
        self.history_file = Path(config.history_file or Path.home() / ".spectre" / "history.db")
        self.history_file.parent.mkdir(parents=True, exist_ok=True)
        
        self._init_db()
    
    def _init_db(self) -> None:
        """Initialize SQLite database and create table if needed."""
        conn = sqlite3.connect(self.history_file)
        cursor = conn.cursor()
        
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                query TEXT NOT NULL,
                execution_time REAL NOT NULL,
                results_count INTEGER NOT NULL,
                modules_run INTEGER NOT NULL
            )
        """)
        
        conn.commit()
        conn.close()
    
    def add_entry(
        self,
        query: Dict[str, Optional[str]],
        execution_time: float,
        results_count: int,
        modules_run: int,
    ) -> Optional[int]:
        """
        Add a search to history.
        
        Args:
            query: Query parameters
            execution_time: Execution time in seconds
            results_count: Total results count
            modules_run: Number of modules run
            
        Returns:
            Entry ID or None if history is disabled
        """
        if not self.config.enabled:
            return None
        
        import json
        
        conn = sqlite3.connect(self.history_file)
        cursor = conn.cursor()
        
        cursor.execute(
            """
            INSERT INTO search_history (timestamp, query, execution_time, results_count, modules_run)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                datetime.now().isoformat(),
                json.dumps(query),
                execution_time,
                results_count,
                modules_run,
            )
        )
        
        entry_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        # Prune old entries if exceeding max
        self._prune_old_entries()
        
        return entry_id
    
    def get_entries(self, limit: int = 50) -> List[HistoryEntry]:
        """
        Get recent history entries.
        
        Args:
            limit: Maximum number of entries to return
            
        Returns:
            List of history entries
        """
        import json
        
        conn = sqlite3.connect(self.history_file)
        cursor = conn.cursor()
        
        cursor.execute(
            """
            SELECT id, timestamp, query, execution_time, results_count, modules_run
            FROM search_history
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,)
        )
        
        entries = []
        for row in cursor.fetchall():
            entries.append(HistoryEntry(
                id=row[0],
                timestamp=row[1],
                query=json.loads(row[2]),
                execution_time=row[3],
                results_count=row[4],
                modules_run=row[5],
            ))
        
        conn.close()
        return entries
    
    def get_entry(self, entry_id: int) -> Optional[HistoryEntry]:
        """
        Get a specific history entry by ID.
        
        Args:
            entry_id: Entry ID
            
        Returns:
            History entry or None if not found
        """
        import json
        
        conn = sqlite3.connect(self.history_file)
        cursor = conn.cursor()
        
        cursor.execute(
            """
            SELECT id, timestamp, query, execution_time, results_count, modules_run
            FROM search_history
            WHERE id = ?
            """,
            (entry_id,)
        )
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return HistoryEntry(
                id=row[0],
                timestamp=row[1],
                query=json.loads(row[2]),
                execution_time=row[3],
                results_count=row[4],
                modules_run=row[5],
            )
        return None
    
    def clear(self) -> None:
        """Clear all history entries."""
        conn = sqlite3.connect(self.history_file)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM search_history")
        
        conn.commit()
        conn.close()
    
    def delete_entry(self, entry_id: int) -> bool:
        """
        Delete a specific history entry.
        
        Args:
            entry_id: Entry ID to delete
            
        Returns:
            True if deleted, False if not found
        """
        conn = sqlite3.connect(self.history_file)
        cursor = conn.cursor()
        
        cursor.execute(
            "DELETE FROM search_history WHERE id = ?",
            (entry_id,)
        )
        
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return deleted
    
    def _prune_old_entries(self) -> None:
        """Remove old entries if exceeding max_entries."""
        conn = sqlite3.connect(self.history_file)
        cursor = conn.cursor()
        
        # Get current count
        cursor.execute("SELECT COUNT(*) FROM search_history")
        count = cursor.fetchone()[0]
        
        if count > self.config.max_entries:
            # Delete oldest entries
            to_delete = count - self.config.max_entries
            cursor.execute(
                """
                DELETE FROM search_history
                WHERE id IN (
                    SELECT id FROM search_history
                    ORDER BY id ASC
                    LIMIT ?
                )
                """,
                (to_delete,)
            )
            conn.commit()
        
        conn.close()
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get history statistics.
        
        Returns:
            Dictionary with statistics
        """
        conn = sqlite3.connect(self.history_file)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM search_history")
        total_entries = cursor.fetchone()[0]
        
        cursor.execute("SELECT AVG(execution_time) FROM search_history")
        avg_time = cursor.fetchone()[0] or 0
        
        cursor.execute("SELECT AVG(results_count) FROM search_history")
        avg_results = cursor.fetchone()[0] or 0
        
        conn.close()
        
        return {
            "history_file": str(self.history_file),
            "total_entries": total_entries,
            "max_entries": self.config.max_entries,
            "avg_execution_time": round(avg_time, 2),
            "avg_results_count": round(avg_results, 2),
            "enabled": self.config.enabled,
        }
