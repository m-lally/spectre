"""
Result scoring and deduplication engine for Spectre OSINT tool.

This module provides intelligent scoring of OSINT results based on multiple
relevance factors and deduplication of similar findings across modules.
"""

from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional
from urllib.parse import urlparse, urlunparse

import phonenumbers
from Levenshtein import distance as levenshtein_distance
from pydantic import BaseModel

from ..modules.base import ModuleResult


# Default source reliability scores (0-30)
DEFAULT_SOURCE_RELIABILITY = {
    "haveibeenpwned": 30,
    "virustotal": 28,
    "shodan": 25,
    "securitytrails": 24,
    "google_search": 20,
    "bing_search": 20,
    "duckduckgo_search": 18,
    "twitter": 22,
    "linkedin": 22,
    "facebook": 20,
    "instagram": 20,
    "reddit": 21,
    "whitepages": 18,
    "pipl": 18,
    "fullcontact": 18,
    "clearbit": 18,
    "numverify": 15,
    "twilio": 15,
    "truecaller": 15,
    "hunter": 16,
    "emailrep": 17,
    "abuseipdb": 17,
    "whoisxml": 20,
    "censys": 22,
    "breachdirectory": 25,
    "dehashed": 24,
}


class ScoredResult(BaseModel):
    """A result with scoring metadata."""
    original_result: ModuleResult
    score: int
    breakdown: Dict[str, int]
    error: Optional[str] = None


class DeduplicatedResult(BaseModel):
    """A deduplicated result with source tracking."""
    data: Dict[str, Any]
    score: int
    sources: List[str]
    duplicate_count: int
    original_results: List[Dict[str, Any]]


class ScoringConfig(BaseModel):
    """Configuration for scoring and deduplication."""
    enabled: bool = True
    min_score_threshold: int = 50
    source_weights: Dict[str, int] = {}
    enable_deduplication: bool = True
    fuzzy_match_threshold: float = 0.85


class ScoringEngine:
    """Engine for scoring OSINT results based on relevance factors."""
    
    def __init__(self, config: ScoringConfig):
        self.config = config
        self.source_reliability_map = {**DEFAULT_SOURCE_RELIABILITY, **config.source_weights}
    
    def score_results(self, results: List[ModuleResult]) -> List[ScoredResult]:
        """
        Score all module results.
        
        Args:
            results: List of module results to score
            
        Returns:
            List of scored results
        """
        scored = []
        for result in results:
            try:
                score = self._calculate_score(result)
                breakdown = self._get_score_breakdown(result)
                scored.append(ScoredResult(
                    original_result=result,
                    score=score,
                    breakdown=breakdown
                ))
            except Exception as e:
                # If scoring fails, assign score of 0 and continue
                scored.append(ScoredResult(
                    original_result=result,
                    score=0,
                    breakdown={},
                    error=str(e)
                ))
        return scored
    
    def _calculate_score(self, result: ModuleResult) -> int:
        """
        Calculate total score for a result.
        
        Args:
            result: Module result to score
            
        Returns:
            Total score (0-100)
        """
        # Failed results get score of 0
        if not result.success:
            return 0
        
        source_score = self._calculate_source_reliability(result.module_name)
        freshness_score = self._calculate_freshness(result.data)
        completeness_score = self._calculate_completeness(result.data)
        cross_confirmation = 0  # Will be calculated in deduplication phase
        
        return source_score + freshness_score + completeness_score + cross_confirmation
    
    def _calculate_source_reliability(self, module_name: str) -> int:
        """
        Calculate source reliability score.
        
        Args:
            module_name: Name of the module
            
        Returns:
            Reliability score (0-30)
        """
        return self.source_reliability_map.get(module_name, 10)
    
    def _calculate_freshness(self, data: Dict[str, Any]) -> int:
        """
        Calculate data freshness score based on timestamp.
        
        Args:
            data: Result data
            
        Returns:
            Freshness score (0-20)
        """
        if not data:
            return 0
        
        # Look for common timestamp fields
        timestamp_fields = ["timestamp", "date", "created_at", "updated_at", "last_seen", "breach_date"]
        timestamp = None
        
        for field in timestamp_fields:
            if field in data and data[field]:
                timestamp = data[field]
                break
        
        if not timestamp:
            return 0
        
        try:
            # Parse timestamp if it's a string
            if isinstance(timestamp, str):
                # Handle various ISO formats
                timestamp = timestamp.replace("Z", "+00:00")
                if "+" not in timestamp and timestamp.count("-") >= 2:
                    # Assume UTC if no timezone
                    timestamp += "+00:00"
                timestamp = datetime.fromisoformat(timestamp)
            
            now = datetime.now(timestamp.tzinfo if timestamp.tzinfo else datetime.now().astimezone().tzinfo)
            age = now - timestamp
            
            if age <= timedelta(days=30):
                return 20
            elif age <= timedelta(days=90):
                return 15
            elif age <= timedelta(days=365):
                return 10
            else:
                return 5
        except Exception:
            return 0
    
    def _calculate_completeness(self, data: Dict[str, Any]) -> int:
        """
        Calculate result completeness score based on field count.
        
        Args:
            data: Result data
            
        Returns:
            Completeness score (0-20)
        """
        if not data:
            return 0
        
        # Count non-null, non-empty fields
        non_null_fields = sum(1 for v in data.values() if v is not None and v != "")
        
        if non_null_fields >= 10:
            return 20
        elif non_null_fields >= 7:
            return 15
        elif non_null_fields >= 4:
            return 10
        elif non_null_fields >= 1:
            return 5
        else:
            return 0
    
    def _get_score_breakdown(self, result: ModuleResult) -> Dict[str, int]:
        """
        Get detailed score breakdown for a result.
        
        Args:
            result: Module result
            
        Returns:
            Dictionary with score breakdown
        """
        return {
            "source_reliability": self._calculate_source_reliability(result.module_name),
            "freshness": self._calculate_freshness(result.data),
            "completeness": self._calculate_completeness(result.data),
            "cross_confirmation": 0,
        }


class DeduplicationEngine:
    """Engine for deduplicating results across modules."""
    
    def __init__(self, config: ScoringConfig):
        self.config = config
    
    def deduplicate_results(self, results: List[ScoredResult]) -> List[DeduplicatedResult]:
        """
        Deduplicate scored results.
        
        Args:
            results: List of scored results to deduplicate
            
        Returns:
            List of deduplicated results
        """
        try:
            grouped = self._group_by_type(results)
            deduplicated = []
            
            for result_type, items in grouped.items():
                deduplicated.extend(self._deduplicate_group(items, result_type))
            
            return deduplicated
        except Exception as e:
            # If deduplication fails, return original results as deduplicated
            return [
                DeduplicatedResult(
                    data=item.original_result.data or {},
                    score=item.score,
                    sources=[item.original_result.module_name],
                    duplicate_count=1,
                    original_results=[{"module": item.original_result.module_name}]
                )
                for item in results
            ]
    
    def _group_by_type(self, results: List[ScoredResult]) -> Dict[str, List[ScoredResult]]:
        """
        Group results by data type.
        
        Args:
            results: List of scored results
            
        Returns:
            Dictionary mapping type to list of results
        """
        grouped = {
            "email": [],
            "phone": [],
            "url": [],
            "profile": [],
            "name": [],
            "other": [],
        }
        
        for result in results:
            data = result.original_result.data or {}
            result_type = self._detect_result_type(data)
            grouped[result_type].append(result)
        
        return grouped
    
    def _detect_result_type(self, data: Dict[str, Any]) -> str:
        """
        Detect the type of result based on data fields.
        
        Args:
            data: Result data
            
        Returns:
            Result type string
        """
        if not data:
            return "other"
        
        # Check for email
        if any(key in data for key in ["email", "email_address", "mail"]):
            return "email"
        
        # Check for phone
        if any(key in data for key in ["phone", "phone_number", "mobile", "tel"]):
            return "phone"
        
        # Check for URL
        if any(key in data for key in ["url", "website", "link", "domain"]):
            return "url"
        
        # Check for social media profile
        if any(key in data for key in ["username", "profile", "handle", "screen_name"]):
            return "profile"
        
        # Check for name
        if any(key in data for key in ["name", "full_name", "first_name", "last_name"]):
            return "name"
        
        return "other"
    
    def _deduplicate_group(self, items: List[ScoredResult], result_type: str) -> List[DeduplicatedResult]:
        """
        Deduplicate a group of results of the same type.
        
        Args:
            items: List of scored results of the same type
            result_type: Type of results
            
        Returns:
            List of deduplicated results
        """
        if not items:
            return []
        
        # Normalize and group by key
        groups = {}
        for item in items:
            try:
                key = self._get_deduplication_key(item.original_result.data or {}, result_type)
                if key not in groups:
                    groups[key] = []
                groups[key].append(item)
            except Exception:
                # If normalization fails, treat as unique
                key = f"unique_{len(groups)}"
                groups[key] = [item]
        
        # Merge each group
        deduplicated = []
        for key, group_items in groups.items():
            if len(group_items) == 1:
                # No duplicates
                item = group_items[0]
                deduplicated.append(DeduplicatedResult(
                    data=item.original_result.data or {},
                    score=item.score,
                    sources=[item.original_result.module_name],
                    duplicate_count=1,
                    original_results=[{"module": item.original_result.module_name}]
                ))
            else:
                # Merge duplicates - keep highest score
                sorted_items = sorted(group_items, key=lambda x: x.score, reverse=True)
                primary = sorted_items[0]
                sources = [item.original_result.module_name for item in group_items]
                
                # Add cross-confirmation bonus to score
                cross_bonus = min(30, (len(group_items) - 1) * 15)
                final_score = min(100, primary.score + cross_bonus)
                
                deduplicated.append(DeduplicatedResult(
                    data=primary.original_result.data or {},
                    score=final_score,
                    sources=sources,
                    duplicate_count=len(group_items),
                    original_results=[
                        {"module": item.original_result.module_name, "score": item.score}
                        for item in group_items
                    ]
                ))
        
        return deduplicated
    
    def _get_deduplication_key(self, data: Dict[str, Any], result_type: str) -> str:
        """
        Get normalization key for deduplication.
        
        Args:
            data: Result data
            result_type: Type of result
            
        Returns:
            Normalized key for comparison
        """
        if result_type == "email":
            return self._normalize_email(data)
        elif result_type == "phone":
            return self._normalize_phone(data)
        elif result_type == "url":
            return self._normalize_url(data)
        elif result_type == "profile":
            return self._normalize_profile(data)
        elif result_type == "name":
            return self._normalize_name(data)
        else:
            return str(hash(str(data)))
    
    def _normalize_email(self, data: Dict[str, Any]) -> str:
        """Normalize email address."""
        email = data.get("email") or data.get("email_address") or data.get("mail", "")
        return email.lower().strip()
    
    def _normalize_phone(self, data: Dict[str, Any]) -> str:
        """Normalize phone number to E.164 format."""
        phone = data.get("phone") or data.get("phone_number") or data.get("mobile") or data.get("tel", "")
        if not phone:
            return ""
        
        try:
            parsed = phonenumbers.parse(phone, None)
            return phonenumbers.format_number(parsed, phonenumbers.PhoneNumberFormat.E164)
        except Exception:
            return phone.lower().strip()
    
    def _normalize_url(self, data: Dict[str, Any]) -> str:
        """Normalize URL by removing tracking params."""
        url = data.get("url") or data.get("website") or data.get("link") or data.get("domain", "")
        if not url:
            return ""
        
        try:
            parsed = urlparse(url)
            # Parse query string and filter tracking parameters
            if parsed.query:
                query_pairs = parsed.query.split("&")
                filtered_pairs = []
                for pair in query_pairs:
                    if "=" in pair:
                        k, v = pair.split("=", 1)
                        if k not in ["utm_source", "utm_medium", "utm_campaign", "utm_term", "utm_content", "ref", "source"]:
                            filtered_pairs.append(pair)
                new_query = "&".join(filtered_pairs)
            else:
                new_query = ""
            
            normalized = urlunparse((
                parsed.scheme,
                parsed.netloc.lower(),
                parsed.path,
                parsed.params,
                new_query,
                ""
            ))
            return normalized
        except Exception:
            return url.lower().strip()
    
    def _normalize_profile(self, data: Dict[str, Any]) -> str:
        """Normalize social media profile."""
        platform = data.get("platform", "unknown")
        username = data.get("username") or data.get("handle") or data.get("screen_name", "")
        return f"{platform}:{username.lower()}"
    
    def _normalize_name(self, data: Dict[str, Any]) -> str:
        """Normalize name."""
        name = data.get("name") or data.get("full_name", "")
        if not name:
            # Try combining first/last name
            first = data.get("first_name", "")
            last = data.get("last_name", "")
            name = f"{first} {last}".strip()
        
        return name.lower().strip()


def prioritize_by_score(results: List[DeduplicatedResult], min_score: int = 0) -> Dict[str, List[Dict[str, Any]]]:
    """
    Prioritize results by score into priority buckets.
    
    Args:
        results: List of deduplicated results
        min_score: Minimum score threshold
        
    Returns:
        Dictionary with high, medium, low priority buckets
    """
    filtered = [r for r in results if r.score >= min_score]
    
    prioritized = {
        "high_priority": [],
        "medium_priority": [],
        "low_priority": [],
    }
    
    for result in filtered:
        result_dict = {
            "data": result.data,
            "score": result.score,
            "sources": result.sources,
            "duplicate_count": result.duplicate_count,
        }
        
        if result.score >= 70:
            prioritized["high_priority"].append(result_dict)
        elif result.score >= 50:
            prioritized["medium_priority"].append(result_dict)
        else:
            prioritized["low_priority"].append(result_dict)
    
    return prioritized


def get_deduplication_summary(original_count: int, deduplicated_count: int) -> Dict[str, Any]:
    """
    Get deduplication summary statistics.
    
    Args:
        original_count: Number of original results
        deduplicated_count: Number of unique results after deduplication
        
    Returns:
        Dictionary with summary statistics
    """
    duplicates_removed = original_count - deduplicated_count
    deduplication_rate = (duplicates_removed / original_count * 100) if original_count > 0 else 0
    
    return {
        "total_raw_results": original_count,
        "unique_results": deduplicated_count,
        "duplicates_removed": duplicates_removed,
        "deduplication_rate": f"{deduplication_rate:.1f}%"
    }
