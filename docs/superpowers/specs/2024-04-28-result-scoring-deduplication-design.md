# Result Scoring & Deduplication Design

## Overview

Add intelligent result scoring and deduplication to Spectre OSINT tool to improve result quality, reduce noise, and prioritize findings. This feature will post-process module results to score them by relevance, deduplicate findings across modules, and present prioritized output.

## Problem Statement

Current Spectre output includes raw results from all modules without:
- Relevance scoring - users can't distinguish high-value from low-value findings
- Deduplication - same findings appear multiple times across modules
- Prioritization - no way to focus on most important results first

This makes large result sets difficult to analyze efficiently.

## Solution

Add a post-processing layer that:
1. Scores each result based on multiple relevance factors
2. Deduplicates similar findings across modules
3. Prioritizes results by score
4. Provides summary statistics

## Architecture

### Components

**New File: `src/spectre/utils/scoring.py`**
- `ScoringEngine` class - Scores results based on configurable factors
- `DeduplicationEngine` class - Deduplicates results across modules
- `ScoredResult` model - Result with score metadata
- `DeduplicatedResult` model - Merged result with source tracking

**Modified: `src/spectre/utils/formatters.py`**
- Integrate scoring/deduplication into `format_results_json()`
- Add scored/deduplicated sections to JSON output

**Modified: `src/spectre/config.py`**
- Add `ScoringConfig` model to `SpectreConfig`
- Add scoring-related configuration options

**Modified: `src/spectre/cli.py`**
- Add `--no-scoring` flag to disable scoring
- Add `--min-score` flag to filter by score threshold

### Data Flow

```
Module Results → ScoringEngine → ScoredResults → DeduplicationEngine → DeduplicatedResults → JSON Output
```

## Scoring System

### Scoring Factors (0-100 scale)

**Source Reliability (0-30 points)**
- HaveIBeenPwned: 30
- VirusTotal: 28
- Shodan: 25
- SecurityTrails: 24
- Google Search: 20
- Social Media APIs: 22
- People Search APIs: 18
- Generic web scraping: 10

**Data Freshness (0-20 points)**
- Results with timestamps: score based on recency
- Recent (< 30 days): 20
- 30-90 days: 15
- 90-365 days: 10
- > 365 days: 5
- No timestamp: 0

**Result Completeness (0-20 points)**
- Count non-null fields in result data
- 10+ fields: 20
- 7-9 fields: 15
- 4-6 fields: 10
- 1-3 fields: 5

**Cross-Module Confirmation (0-30 points)**
- Same finding in 1 module: 0
- Same finding in 2 modules: 15
- Same finding in 3+ modules: 30

### Score Calculation

```python
final_score = source_reliability + data_freshness + completeness + cross_confirmation
```

### Configuration

```python
class ScoringConfig(BaseModel):
    enabled: bool = True
    min_score_threshold: int = 50
    source_weights: Dict[str, int] = {}  # Custom reliability overrides
    enable_deduplication: bool = True
    fuzzy_match_threshold: float = 0.85  # For name matching
```

## Deduplication System

### Deduplication Criteria

**Email addresses**
- Exact match after normalization (lowercase, trim)

**Phone numbers**
- Exact match after normalization to E.164 format

**URLs**
- Normalize: remove tracking params, lowercase
- Exact match after normalization

**Social media profiles**
- Platform + username combination
- Case-insensitive username match

**Names**
- Fuzzy matching using Levenshtein distance
- Threshold: 0.85 similarity (configurable)

### Deduplication Process

1. Group results by data type (email, phone, URL, profile, name)
2. Normalize each item according to its type
3. Identify duplicates using criteria
4. Merge duplicates:
   - Keep highest-scoring result as primary
   - Append all source modules to `sources` list
   - Set `duplicate_count` to number of duplicates
   - Store references to original results
5. Return deduplicated list

### DeduplicatedResult Structure

```python
{
    "data": {...},  # Merged data from highest-scoring result
    "score": 85,
    "sources": ["search_engines", "social_media"],
    "duplicate_count": 3,
    "original_results": [...]  # References to all duplicates
}
```

## Output Format Changes

### New JSON Sections

```json
{
  "query": {...},
  "timestamp": "...",
  "results": {...},  // Original raw results (unchanged)
  "scored_results": {
    "high_priority": [...],  // Score >= 70
    "medium_priority": [...],  // Score 50-69
    "low_priority": [...]  // Score < 50
  },
  "deduplication_summary": {
    "total_raw_results": 150,
    "unique_results": 87,
    "duplicates_removed": 63,
    "deduplication_rate": "42%"
  },
  "summary": {...}
}
```

### CLI Flags

```bash
# Disable scoring
spectre --email user@example.com --no-scoring

# Set minimum score threshold
spectre --email user@example.com --min-score 70

# Disable deduplication only
spectre --email user@example.com --no-deduplication
```

## Implementation Details

### ScoringEngine Class

```python
class ScoringEngine:
    def __init__(self, config: ScoringConfig):
        self.config = config
        self.source_reliability_map = DEFAULT_RELIABILITY_MAP
    
    def score_results(self, results: List[ModuleResult]) -> List[ScoredResult]:
        """Score all module results."""
        scored = []
        for result in results:
            score = self._calculate_score(result)
            scored.append(ScoredResult(
                original_result=result,
                score=score,
                breakdown=self._get_score_breakdown(result)
            ))
        return scored
    
    def _calculate_score(self, result: ModuleResult) -> int:
        """Calculate total score for a result."""
        source_score = self._calculate_source_reliability(result.module_name)
        freshness_score = self._calculate_freshness(result.data)
        completeness_score = self._calculate_completeness(result.data)
        cross_confirmation = self._detect_cross_confirmation(result)
        
        return source_score + freshness_score + completeness_score + cross_confirmation
```

### DeduplicationEngine Class

```python
class DeduplicationEngine:
    def __init__(self, config: ScoringConfig):
        self.config = config
    
    def deduplicate_results(self, results: List[ScoredResult]) -> List[DeduplicatedResult]:
        """Deduplicate scored results."""
        grouped = self._group_by_type(results)
        deduplicated = []
        
        for result_type, items in grouped.items():
            deduplicated.extend(self._deduplicate_group(items, result_type))
        
        return deduplicated
    
    def _normalize_email(self, email: str) -> str:
        return email.lower().strip()
    
    def _normalize_phone(self, phone: str) -> str:
        # Convert to E.164 format
        parsed = phonenumbers.parse(phone, None)
        return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
    
    def _fuzzy_match_names(self, name1: str, name2: str) -> bool:
        # Use Levenshtein distance
        distance = levenshtein(name1.lower(), name2.lower())
        max_len = max(len(name1), len(name2))
        similarity = 1 - (distance / max_len)
        return similarity >= self.config.fuzzy_match_threshold
```

## Error Handling

### Scoring Errors
- If scoring fails for a result, assign score of 0 and log error
- Continue processing other results
- Include error in result metadata

### Deduplication Errors
- If deduplication fails for a group, skip that group
- Log error and continue with other groups
- Return partial results rather than failing entirely

### Configuration Errors
- Invalid config values: use defaults and log warning
- Missing config: use defaults
- Invalid source weights: ignore invalid entries, use defaults

## Testing Strategy

### Unit Tests

**Scoring Tests**
- Test each scoring factor independently
- Test score calculation with known inputs
- Test source reliability mapping
- Test freshness calculation with various timestamps
- Test completeness calculation with different field counts
- Test cross-module detection

**Deduplication Tests**
- Test normalization functions (email, phone, URL)
- Test fuzzy name matching with edge cases
- Test grouping by type
- Test duplicate detection
- Test merging logic (keep highest score, append sources)
- Test with various duplicate counts

**Configuration Tests**
- Test default configuration
- Test custom source weights
- Test score threshold filtering
- Test enable/disable flags

### Integration Tests

- Test full scoring pipeline with mock module results
- Test full deduplication pipeline with duplicate data
- Test combined scoring + deduplication flow
- Test output format with new sections
- Test CLI flags for scoring control
- Test error fallback behavior

### Test Data

Create test fixtures with:
- Known results with expected scores
- Duplicate data across modules
- Edge cases (empty results, malformed data)
- Configuration variations

## Performance Considerations

- Scoring is O(n) where n = number of results
- Deduplication is O(n log n) due to sorting/grouping
- For large result sets (>1000 items), consider:
  - Parallel processing of scoring
  - Hash-based deduplication for exact matches
  - Sampling for fuzzy matching

## Future Enhancements

- Machine learning-based scoring
- User feedback loop for score tuning
- Custom scoring rules per query type
- Export scoring/deduplication statistics
- Visual scoring breakdown in output
