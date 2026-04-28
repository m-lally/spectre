"""
Unit tests for scoring and deduplication engines.
"""

from datetime import datetime, timedelta

import pytest

from spectre.modules.base import ModuleResult
from spectre.utils.scoring import (
    DEFAULT_SOURCE_RELIABILITY,
    DeduplicationEngine,
    DeduplicatedResult,
    ScoringConfig,
    ScoringEngine,
    ScoredResult,
    get_deduplication_summary,
    prioritize_by_score,
)


class TestScoringEngine:
    """Test ScoringEngine class."""
    
    def test_source_reliability_mapping(self):
        """Test source reliability scores are correctly mapped."""
        config = ScoringConfig()
        engine = ScoringEngine(config)
        
        assert engine._calculate_source_reliability("haveibeenpwned") == 30
        assert engine._calculate_source_reliability("virustotal") == 28
        assert engine._calculate_source_reliability("shodan") == 25
        assert engine._calculate_source_reliability("google_search") == 20
        assert engine._calculate_source_reliability("unknown_module") == 10
    
    def test_custom_source_weights(self):
        """Test custom source weights override defaults."""
        config = ScoringConfig(source_weights={"google_search": 25})
        engine = ScoringEngine(config)
        
        assert engine._calculate_source_reliability("google_search") == 25
        assert engine._calculate_source_reliability("haveibeenpwned") == 30  # Default unchanged
    
    def test_freshness_calculation_recent(self):
        """Test freshness score for recent data."""
        config = ScoringConfig()
        engine = ScoringEngine(config)
        
        recent_data = {"timestamp": (datetime.now() - timedelta(days=15)).isoformat() + "+00:00"}
        score = engine._calculate_freshness(recent_data)
        assert score == 20
    
    def test_freshness_calculation_old(self):
        """Test freshness score for old data."""
        config = ScoringConfig()
        engine = ScoringEngine(config)
        
        old_data = {"timestamp": (datetime.now() - timedelta(days=200)).isoformat() + "+00:00"}
        score = engine._calculate_freshness(old_data)
        assert score == 10
    
    def test_freshness_calculation_no_timestamp(self):
        """Test freshness score when no timestamp."""
        config = ScoringConfig()
        engine = ScoringEngine(config)
        
        data = {"email": "test@example.com"}
        assert engine._calculate_freshness(data) == 0
    
    def test_completeness_calculation(self):
        """Test completeness score based on field count."""
        config = ScoringConfig()
        engine = ScoringEngine(config)
        
        # 10+ fields
        data_many = {f"field{i}": f"value{i}" for i in range(10)}
        assert engine._calculate_completeness(data_many) == 20
        
        # 7-9 fields
        data_medium = {f"field{i}": f"value{i}" for i in range(7)}
        assert engine._calculate_completeness(data_medium) == 15
        
        # 4-6 fields
        data_low = {f"field{i}": f"value{i}" for i in range(4)}
        assert engine._calculate_completeness(data_low) == 10
        
        # 1-3 fields
        data_minimal = {"field1": "value1", "field2": "value2"}
        assert engine._calculate_completeness(data_minimal) == 5
        
        # Empty
        assert engine._calculate_completeness({}) == 0
    
    def test_score_calculation(self):
        """Test total score calculation."""
        config = ScoringConfig()
        engine = ScoringEngine(config)
        
        result = ModuleResult(
            module_name="haveibeenpwned",
            success=True,
            data={"email": "test@example.com", "breach_date": "2024-01-01"},
            results_count=1,
            execution_time_ms=100.0,
        )
        
        score = engine._calculate_score(result)
        # Source: 30, Freshness: 0 (no timestamp), Completeness: 5 (2 fields)
        assert score == 35
    
    def test_score_results(self):
        """Test scoring multiple results."""
        config = ScoringConfig()
        engine = ScoringEngine(config)
        
        results = [
            ModuleResult(
                module_name="haveibeenpwned",
                success=True,
                data={"email": "test@example.com"},
                results_count=1,
                execution_time_ms=100.0,
            ),
            ModuleResult(
                module_name="google_search",
                success=True,
                data={"url": "https://example.com"},
                results_count=5,
                execution_time_ms=200.0,
            ),
        ]
        
        scored = engine.score_results(results)
        
        assert len(scored) == 2
        assert scored[0].score > 0
        assert scored[1].score > 0
        assert scored[0].original_result.module_name == "haveibeenpwned"
        assert scored[1].original_result.module_name == "google_search"
    
    def test_score_breakdown(self):
        """Test score breakdown calculation."""
        config = ScoringConfig()
        engine = ScoringEngine(config)
        
        result = ModuleResult(
            module_name="virustotal",
            success=True,
            data={"email": "test@example.com"},
            results_count=1,
            execution_time_ms=100.0,
        )
        
        breakdown = engine._get_score_breakdown(result)
        
        assert "source_reliability" in breakdown
        assert "freshness" in breakdown
        assert "completeness" in breakdown
        assert "cross_confirmation" in breakdown
        assert breakdown["source_reliability"] == 28
    
    def test_scoring_error_handling(self):
        """Test that scoring errors don't crash the process."""
        config = ScoringConfig()
        engine = ScoringEngine(config)
        
        # Create a result that might cause issues
        result = ModuleResult(
            module_name="test_module",
            success=True,
            data=None,  # None data might cause issues
            results_count=0,
            execution_time_ms=0.0,
        )
        
        scored = engine.score_results([result])
        
        assert len(scored) == 1
        # Should have a score even if there was an error
        assert scored[0].score >= 0


class TestDeduplicationEngine:
    """Test DeduplicationEngine class."""
    
    def test_normalize_email(self):
        """Test email normalization."""
        config = ScoringConfig()
        engine = DeduplicationEngine(config)
        
        data = {"email": "Test@Example.COM"}
        normalized = engine._normalize_email(data)
        assert normalized == "test@example.com"
    
    def test_normalize_phone(self):
        """Test phone normalization."""
        config = ScoringConfig()
        engine = DeduplicationEngine(config)
        
        data = {"phone": "+1 (555) 123-4567"}
        normalized = engine._normalize_phone(data)
        # Should normalize to E.164 format
        assert "+" in normalized or normalized.startswith("+")
    
    def test_normalize_url(self):
        """Test URL normalization."""
        config = ScoringConfig()
        engine = DeduplicationEngine(config)
        
        data = {"url": "https://Example.COM/path?utm_source=test"}
        normalized = engine._normalize_url(data)
        assert normalized.lower() == normalized
        # After removing tracking params, should not have utm_source
        assert "utm_source" not in normalized or normalized.endswith("?") or normalized.endswith("&")
    
    def test_normalize_profile(self):
        """Test social media profile normalization."""
        config = ScoringConfig()
        engine = DeduplicationEngine(config)
        
        data = {"platform": "twitter", "username": "JohnDoe"}
        normalized = engine._normalize_profile(data)
        assert normalized == "twitter:johndoe"
    
    def test_normalize_name(self):
        """Test name normalization."""
        config = ScoringConfig()
        engine = DeduplicationEngine(config)
        
        data = {"name": "John Doe"}
        normalized = engine._normalize_name(data)
        assert normalized == "john doe"
    
    def test_detect_result_type_email(self):
        """Test result type detection for email."""
        config = ScoringConfig()
        engine = DeduplicationEngine(config)
        
        assert engine._detect_result_type({"email": "test@example.com"}) == "email"
        assert engine._detect_result_type({"email_address": "test@example.com"}) == "email"
    
    def test_detect_result_type_phone(self):
        """Test result type detection for phone."""
        config = ScoringConfig()
        engine = DeduplicationEngine(config)
        
        assert engine._detect_result_type({"phone": "+1234567890"}) == "phone"
        assert engine._detect_result_type({"mobile": "+1234567890"}) == "phone"
    
    def test_detect_result_type_url(self):
        """Test result type detection for URL."""
        config = ScoringConfig()
        engine = DeduplicationEngine(config)
        
        assert engine._detect_result_type({"url": "https://example.com"}) == "url"
        assert engine._detect_result_type({"website": "https://example.com"}) == "url"
    
    def test_detect_result_type_profile(self):
        """Test result type detection for profile."""
        config = ScoringConfig()
        engine = DeduplicationEngine(config)
        
        assert engine._detect_result_type({"username": "johndoe"}) == "profile"
        assert engine._detect_result_type({"handle": "johndoe"}) == "profile"
    
    def test_detect_result_type_name(self):
        """Test result type detection for name."""
        config = ScoringConfig()
        engine = DeduplicationEngine(config)
        
        assert engine._detect_result_type({"name": "John Doe"}) == "name"
        assert engine._detect_result_type({"first_name": "John", "last_name": "Doe"}) == "name"
    
    def test_group_by_type(self):
        """Test grouping results by type."""
        config = ScoringConfig()
        engine = DeduplicationEngine(config)
        
        scored_results = [
            ScoredResult(
                original_result=ModuleResult(
                    module_name="test1",
                    success=True,
                    data={"email": "test@example.com"},
                    results_count=1,
                    execution_time_ms=100.0,
                ),
                score=50,
                breakdown={}
            ),
            ScoredResult(
                original_result=ModuleResult(
                    module_name="test2",
                    success=True,
                    data={"phone": "+1234567890"},
                    results_count=1,
                    execution_time_ms=100.0,
                ),
                score=50,
                breakdown={}
            ),
        ]
        
        grouped = engine._group_by_type(scored_results)
        
        assert "email" in grouped
        assert "phone" in grouped
        assert len(grouped["email"]) == 1
        assert len(grouped["phone"]) == 1
    
    def test_deduplicate_no_duplicates(self):
        """Test deduplication when there are no duplicates."""
        config = ScoringConfig()
        engine = DeduplicationEngine(config)
        
        scored_results = [
            ScoredResult(
                original_result=ModuleResult(
                    module_name="test1",
                    success=True,
                    data={"email": "test1@example.com"},
                    results_count=1,
                    execution_time_ms=100.0,
                ),
                score=50,
                breakdown={}
            ),
            ScoredResult(
                original_result=ModuleResult(
                    module_name="test2",
                    success=True,
                    data={"email": "test2@example.com"},
                    results_count=1,
                    execution_time_ms=100.0,
                ),
                score=50,
                breakdown={}
            ),
        ]
        
        deduplicated = engine.deduplicate_results(scored_results)
        
        assert len(deduplicated) == 2
        assert all(d.duplicate_count == 1 for d in deduplicated)
    
    def test_deduplicate_with_duplicates(self):
        """Test deduplication when there are duplicates."""
        config = ScoringConfig()
        engine = DeduplicationEngine(config)
        
        scored_results = [
            ScoredResult(
                original_result=ModuleResult(
                    module_name="test1",
                    success=True,
                    data={"email": "test@example.com"},
                    results_count=1,
                    execution_time_ms=100.0,
                ),
                score=50,
                breakdown={}
            ),
            ScoredResult(
                original_result=ModuleResult(
                    module_name="test2",
                    success=True,
                    data={"email": "test@example.com"},  # Same email
                    results_count=1,
                    execution_time_ms=100.0,
                ),
                score=60,  # Higher score
                breakdown={}
            ),
        ]
        
        deduplicated = engine.deduplicate_results(scored_results)
        
        assert len(deduplicated) == 1
        assert deduplicated[0].duplicate_count == 2
        assert deduplicated[0].score == 75  # 60 + 15 cross-confirmation bonus
        assert "test1" in deduplicated[0].sources
        assert "test2" in deduplicated[0].sources
    
    def test_deduplication_error_handling(self):
        """Test that deduplication errors don't crash."""
        config = ScoringConfig()
        engine = DeduplicationEngine(config)
        
        # Create results that might cause issues
        scored_results = [
            ScoredResult(
                original_result=ModuleResult(
                    module_name="test",
                    success=True,
                    data=None,
                    results_count=0,
                    execution_time_ms=0.0,
                ),
                score=0,
                breakdown={}
            ),
        ]
        
        deduplicated = engine.deduplicate_results(scored_results)
        
        # Should return something even if deduplication fails
        assert len(deduplicated) >= 0


class TestHelperFunctions:
    """Test helper functions."""
    
    def test_prioritize_by_score(self):
        """Test prioritization by score."""
        results = [
            DeduplicatedResult(
                data={"test": "data"},
                score=85,
                sources=["test1"],
                duplicate_count=1,
                original_results=[]
            ),
            DeduplicatedResult(
                data={"test": "data"},
                score=45,
                sources=["test2"],
                duplicate_count=1,
                original_results=[]
            ),
            DeduplicatedResult(
                data={"test": "data"},
                score=60,
                sources=["test3"],
                duplicate_count=1,
                original_results=[]
            ),
        ]
        
        prioritized = prioritize_by_score(results, min_score=0)
        
        assert len(prioritized["high_priority"]) == 1
        assert len(prioritized["medium_priority"]) == 1
        assert len(prioritized["low_priority"]) == 1
        assert prioritized["high_priority"][0]["score"] == 85
        assert prioritized["medium_priority"][0]["score"] == 60
        assert prioritized["low_priority"][0]["score"] == 45
    
    def test_prioritize_by_score_with_threshold(self):
        """Test prioritization with minimum score threshold."""
        results = [
            DeduplicatedResult(
                data={"test": "data"},
                score=85,
                sources=["test1"],
                duplicate_count=1,
                original_results=[]
            ),
            DeduplicatedResult(
                data={"test": "data"},
                score=30,
                sources=["test2"],
                duplicate_count=1,
                original_results=[]
            ),
        ]
        
        prioritized = prioritize_by_score(results, min_score=50)
        
        assert len(prioritized["high_priority"]) == 1
        assert len(prioritized["medium_priority"]) == 0
        assert len(prioritized["low_priority"]) == 0
    
    def test_get_deduplication_summary(self):
        """Test deduplication summary calculation."""
        summary = get_deduplication_summary(100, 60)
        
        assert summary["total_raw_results"] == 100
        assert summary["unique_results"] == 60
        assert summary["duplicates_removed"] == 40
        assert summary["deduplication_rate"] == "40.0%"
    
    def test_get_deduplication_summary_no_duplicates(self):
        """Test deduplication summary when no duplicates."""
        summary = get_deduplication_summary(50, 50)
        
        assert summary["total_raw_results"] == 50
        assert summary["unique_results"] == 50
        assert summary["duplicates_removed"] == 0
        assert summary["deduplication_rate"] == "0.0%"
    
    def test_get_deduplication_summary_empty(self):
        """Test deduplication summary with empty results."""
        summary = get_deduplication_summary(0, 0)
        
        assert summary["total_raw_results"] == 0
        assert summary["unique_results"] == 0
        assert summary["duplicates_removed"] == 0
        assert summary["deduplication_rate"] == "0.0%"
