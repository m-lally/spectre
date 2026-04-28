"""
Integration tests for scoring and deduplication pipeline.
"""

import json

import pytest

from spectre.config import ScoringConfig, SpectreConfig
from spectre.modules.base import ModuleResult
from spectre.utils.formatters import format_results_json
from spectre.utils.scoring import (
    DeduplicationEngine,
    ScoringEngine,
    ScoringConfig as UtilsScoringConfig,
)


class TestScoringIntegration:
    """Integration tests for scoring pipeline."""
    
    def test_full_scoring_pipeline(self):
        """Test complete scoring pipeline with mock results."""
        config = UtilsScoringConfig(enabled=True)
        engine = ScoringEngine(config)
        
        results = [
            ModuleResult(
                module_name="haveibeenpwned",
                success=True,
                data={"email": "test@example.com", "breach_date": "2024-01-01"},
                results_count=1,
                execution_time_ms=100.0,
            ),
            ModuleResult(
                module_name="virustotal",
                success=True,
                data={"email": "test@example.com", "reputation": "safe"},
                results_count=1,
                execution_time_ms=150.0,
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
        
        assert len(scored) == 3
        assert all(s.score > 0 for s in scored)
        assert scored[0].original_result.module_name == "haveibeenpwned"
        assert scored[1].original_result.module_name == "virustotal"
        assert scored[2].original_result.module_name == "google_search"
    
    def test_scoring_with_duplicates(self):
        """Test scoring with duplicate results across modules."""
        config = UtilsScoringConfig(enabled=True, enable_deduplication=True)
        scoring_engine = ScoringEngine(config)
        dedup_engine = DeduplicationEngine(config)
        
        results = [
            ModuleResult(
                module_name="haveibeenpwned",
                success=True,
                data={"email": "test@example.com"},
                results_count=1,
                execution_time_ms=100.0,
            ),
            ModuleResult(
                module_name="virustotal",
                success=True,
                data={"email": "test@example.com"},  # Same email
                results_count=1,
                execution_time_ms=150.0,
            ),
        ]
        
        scored = scoring_engine.score_results(results)
        deduplicated = dedup_engine.deduplicate_results(scored)
        
        assert len(deduplicated) == 1
        assert deduplicated[0].duplicate_count == 2
        assert "haveibeenpwned" in deduplicated[0].sources
        assert "virustotal" in deduplicated[0].sources
    
    def test_scoring_disabled(self):
        """Test that scoring can be disabled."""
        config = UtilsScoringConfig(enabled=False)
        engine = ScoringEngine(config)
        
        results = [
            ModuleResult(
                module_name="test",
                success=True,
                data={"test": "data"},
                results_count=1,
                execution_time_ms=100.0,
            ),
        ]
        
        scored = engine.score_results(results)
        
        # Should still return results but scoring is disabled in config
        assert len(scored) == 1
    
    def test_formatters_integration(self):
        """Test integration with formatters module."""
        config = SpectreConfig(
            scoring=ScoringConfig(
                enabled=True,
                enable_deduplication=True,
                min_score_threshold=0
            )
        )
        
        results = [
            ModuleResult(
                module_name="haveibeenpwned",
                success=True,
                data={"email": "test@example.com"},
                results_count=1,
                execution_time_ms=100.0,
            ),
            ModuleResult(
                module_name="virustotal",
                success=True,
                data={"email": "test@example.com"},
                results_count=1,
                execution_time_ms=150.0,
            ),
        ]
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        output = format_results_json(query, results, 0.25, config.scoring)
        
        output_dict = json.loads(output)
        
        assert "scored_results" in output_dict
        assert "deduplication_summary" in output_dict
        assert "high_priority" in output_dict["scored_results"]
        assert "medium_priority" in output_dict["scored_results"]
        assert "low_priority" in output_dict["scored_results"]
    
    def test_formatters_scoring_disabled(self):
        """Test formatters with scoring disabled."""
        config = SpectreConfig(
            scoring=ScoringConfig(enabled=False)
        )
        
        results = [
            ModuleResult(
                module_name="test",
                success=True,
                data={"test": "data"},
                results_count=1,
                execution_time_ms=100.0,
            ),
        ]
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        output = format_results_json(query, results, 0.1, config.scoring)
        
        output_dict = json.loads(output)
        
        # Should not have scored results when disabled
        assert "scored_results" not in output_dict
        assert "deduplication_summary" not in output_dict
    
    def test_formatters_deduplication_disabled(self):
        """Test formatters with deduplication disabled but scoring enabled."""
        config = SpectreConfig(
            scoring=ScoringConfig(
                enabled=True,
                enable_deduplication=False
            )
        )
        
        results = [
            ModuleResult(
                module_name="test1",
                success=True,
                data={"email": "test@example.com"},
                results_count=1,
                execution_time_ms=100.0,
            ),
            ModuleResult(
                module_name="test2",
                success=True,
                data={"email": "test@example.com"},
                results_count=1,
                execution_time_ms=100.0,
            ),
        ]
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        output = format_results_json(query, results, 0.2, config.scoring)
        
        output_dict = json.loads(output)
        
        assert "scored_results" in output_dict
        assert "deduplication_summary" in output_dict
        # With deduplication disabled, should show 0 duplicates removed
        assert output_dict["deduplication_summary"]["duplicates_removed"] == 0
    
    def test_formatters_min_score_threshold(self):
        """Test formatters with minimum score threshold."""
        config = SpectreConfig(
            scoring=ScoringConfig(
                enabled=True,
                min_score_threshold=70
            )
        )
        
        results = [
            ModuleResult(
                module_name="test",
                success=True,
                data={"test": "data"},
                results_count=1,
                execution_time_ms=100.0,
            ),
        ]
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        output = format_results_json(query, results, 0.1, config.scoring)
        
        output_dict = json.loads(output)
        
        assert "scored_results" in output_dict
        # Low score results should be filtered out
        assert len(output_dict["scored_results"]["high_priority"]) == 0
        assert len(output_dict["scored_results"]["medium_priority"]) == 0
        assert len(output_dict["scored_results"]["low_priority"]) == 0
    
    def test_scoring_error_in_formatters(self):
        """Test that scoring errors don't break formatters."""
        config = SpectreConfig(
            scoring=ScoringConfig(enabled=True)
        )
        
        # Create a result that might cause issues
        results = [
            ModuleResult(
                module_name="test",
                success=True,
                data=None,  # None data
                results_count=0,
                execution_time_ms=0.0,
            ),
        ]
        
        query = {"email": "test@example.com", "phone": None, "name": None}
        output = format_results_json(query, results, 0.1, config.scoring)
        
        output_dict = json.loads(output)
        
        # Should still have output even if scoring fails
        assert "results" in output_dict
        # May have scoring_error field
        assert "scoring_error" in output_dict or "scored_results" in output_dict
    
    def test_cross_module_confirmation_scoring(self):
        """Test that cross-module confirmation increases score."""
        config = UtilsScoringConfig(enabled=True, enable_deduplication=True)
        scoring_engine = ScoringEngine(config)
        dedup_engine = DeduplicationEngine(config)
        
        results = [
            ModuleResult(
                module_name="haveibeenpwned",
                success=True,
                data={"email": "test@example.com"},
                results_count=1,
                execution_time_ms=100.0,
            ),
            ModuleResult(
                module_name="virustotal",
                success=True,
                data={"email": "test@example.com"},
                results_count=1,
                execution_time_ms=100.0,
            ),
            ModuleResult(
                module_name="shodan",
                success=True,
                data={"email": "test@example.com"},
                results_count=1,
                execution_time_ms=100.0,
            ),
        ]
        
        scored = scoring_engine.score_results(results)
        deduplicated = dedup_engine.deduplicate_results(scored)
        
        # Should have cross-confirmation bonus
        assert deduplicated[0].duplicate_count == 3
        # Score should be higher than individual scores due to cross-confirmation
        assert deduplicated[0].score > scored[0].score
    
    def test_empty_results_handling(self):
        """Test handling of empty results."""
        config = UtilsScoringConfig(enabled=True)
        engine = ScoringEngine(config)
        
        results = []
        
        scored = engine.score_results(results)
        
        assert len(scored) == 0
    
    def test_mixed_success_failure_results(self):
        """Test scoring with mixed successful and failed results."""
        config = UtilsScoringConfig(enabled=True)
        engine = ScoringEngine(config)
        
        results = [
            ModuleResult(
                module_name="test1",
                success=True,
                data={"email": "test@example.com"},
                results_count=1,
                execution_time_ms=100.0,
            ),
            ModuleResult(
                module_name="test2",
                success=False,
                error="API error",
                results_count=0,
                execution_time_ms=0.0,
            ),
        ]
        
        scored = engine.score_results(results)
        
        assert len(scored) == 2
        # Failed result should have score 0
        assert scored[1].score == 0
        # Successful result should have score > 0
        assert scored[0].score > 0
