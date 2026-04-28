"""
Result filtering and sorting utilities for Spectre OSINT tool.

This module provides functions to filter, sort, and limit search results,
allowing users to focus on the most relevant information from their OSINT queries.
"""

from typing import List, Optional


def filter_results(
    results: List,
    filter_module: Optional[str] = None,
    filter_success: Optional[bool] = None,
) -> List:
    """
    Filter results based on specified criteria.
    
    This function allows filtering results by module name or success status,
    helping users focus on specific data sources or successful lookups.
    
    Args:
        results: List of ModuleResult objects to filter
        filter_module: Optional module name to filter by (e.g., 'ip_reputation')
        filter_success: Optional boolean to filter by success status (True/False)
    
    Returns:
        Filtered list of ModuleResult objects
    """
    filtered = results
    
    # Filter by module name if specified
    if filter_module:
        filtered = [r for r in filtered if r.module_name == filter_module]
    
    # Filter by success status if specified
    if filter_success is not None:
        filtered = [r for r in filtered if r.success == filter_success]
    
    return filtered


def sort_results(
    results: List,
    sort_by: str = "default",
    sort_desc: bool = False,
) -> List:
    """
    Sort results based on specified criteria.
    
    This function allows sorting results by various metrics to help identify
    the most relevant or interesting findings.
    
    Args:
        results: List of ModuleResult objects to sort
        sort_by: Sort criteria - one of:
                - default: Keep original order
                - time: Sort by execution time (fastest first)
                - count: Sort by number of results found
                - score: Sort by result score (if scoring enabled)
        sort_desc: If True, sort in descending order (reverse)
    
    Returns:
        Sorted list of ModuleResult objects
    """
    if sort_by == "default":
        # Default: keep original order from module execution
        return results
    
    if sort_by == "time":
        # Sort by execution time (performance metric)
        sorted_results = sorted(results, key=lambda r: r.execution_time_ms, reverse=sort_desc)
    elif sort_by == "count":
        # Sort by number of results found (most results first)
        sorted_results = sorted(results, key=lambda r: r.results_count, reverse=sort_desc)
    elif sort_by == "score":
        # Sort by score (requires scoring to be calculated)
        # Note: This is a simplified implementation using results_count
        # A full implementation would integrate with the scoring engine
        sorted_results = sorted(results, key=lambda r: r.results_count, reverse=sort_desc)
    else:
        # Unknown sort criteria, return as-is
        sorted_results = results
    
    return sorted_results


def limit_results(results: List, limit: Optional[int]) -> List:
    """
    Limit the number of results returned.
    
    This function is useful for preventing overwhelming output when dealing
    with large result sets, or for pagination purposes.
    
    Args:
        results: List of ModuleResult objects to limit
        limit: Maximum number of results to return. If None or <= 0, returns all results.
    
    Returns:
        Limited list of ModuleResult objects
    """
    if limit is None or limit <= 0:
        return results
    
    return results[:limit]


def apply_filters_and_sorting(
    results: List,
    filter_module: Optional[str] = None,
    filter_success: Optional[bool] = None,
    sort_by: str = "default",
    sort_desc: bool = False,
    limit: Optional[int] = None,
) -> List:
    """
    Apply all filtering, sorting, and limiting operations in sequence.
    
    This is a convenience function that combines all result processing operations
    into a single call, applying them in the order: filter -> sort -> limit.
    
    Args:
        results: List of ModuleResult objects to process
        filter_module: Optional module name to filter by
        filter_success: Optional boolean to filter by success status
        sort_by: Sort criteria (default, time, count, score)
        sort_desc: If True, sort in descending order
        limit: Maximum number of results to return
    
    Returns:
        Processed list of ModuleResult objects (filtered, sorted, and limited)
    """
    # Step 1: Apply filters
    filtered = filter_results(results, filter_module, filter_success)
    
    # Step 2: Apply sorting
    sorted_results = sort_results(filtered, sort_by, sort_desc)
    
    # Step 3: Apply limit
    limited = limit_results(sorted_results, limit)
    
    return limited
