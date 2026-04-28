"""
Integration tests for full search workflow.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock

from spectre.modules import (
    SearchEnginesModule,
    SocialMediaModule,
    DataBreachesModule,
    EmailReputationModule,
    DNSDomainModule,
    PhoneLookupModule,
    PeopleSearchModule,
)
from spectre.modules.base import ModuleResult


@pytest.mark.asyncio
async def test_full_search_workflow():
    """Test full search workflow with all modules."""
    api_keys = {}
    
    # Initialize all modules
    modules = [
        SearchEnginesModule(api_keys),
        SocialMediaModule(api_keys),
        DataBreachesModule(api_keys),
        EmailReputationModule(api_keys),
        DNSDomainModule(api_keys),
        PhoneLookupModule(api_keys),
        PeopleSearchModule(api_keys),
    ]
    
    results = []
    
    # Run all modules
    for module in modules:
        result = await module.search(email="test@example.com")
        results.append(result)
        await module.close()
    
    # Verify all modules returned results
    assert len(results) == 7
    
    for result in results:
        assert result.success is True
        assert hasattr(result, "module_name")
        assert hasattr(result, "data")
        assert hasattr(result, "results_count")
        assert hasattr(result, "execution_time_ms")


@pytest.mark.asyncio
async def test_search_with_email_only():
    """Test search with email identifier only."""
    module = SearchEnginesModule(api_keys={})
    
    result = await module.search(email="test@example.com")
    
    assert result.success is True
    assert result.module_name == "search_engines"
    assert isinstance(result.data, dict)
    
    await module.close()


@pytest.mark.asyncio
async def test_search_with_phone_only():
    """Test search with phone identifier only."""
    module = PhoneLookupModule(api_keys={})
    
    result = await module.search(phone="+1234567890")
    
    assert result.success is True
    assert result.module_name == "phone_lookup"
    assert isinstance(result.data, dict)
    
    await module.close()


@pytest.mark.asyncio
async def test_search_with_name_only():
    """Test search with name identifier only."""
    module = SocialMediaModule(api_keys={})
    
    result = await module.search(name="John Doe")
    
    assert result.success is True
    assert result.module_name == "social_media"
    assert isinstance(result.data, dict)
    
    await module.close()


@pytest.mark.asyncio
async def test_search_with_multiple_identifiers():
    """Test search with multiple identifiers."""
    module = SearchEnginesModule(api_keys={})
    
    result = await module.search(
        email="test@example.com",
        phone="+1234567890",
        name="John Doe"
    )
    
    assert result.success is True
    assert result.module_name == "search_engines"
    assert isinstance(result.data, dict)
    
    await module.close()


@pytest.mark.asyncio
async def test_module_error_handling():
    """Test that modules handle errors gracefully."""
    module = SearchEnginesModule(api_keys={})
    
    # Mock a failed request
    module.client.get = AsyncMock(side_effect=Exception("Network error"))
    
    result = await module.search(email="test@example.com")
    
    # Should still return a result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    assert hasattr(result, "data")
    
    await module.close()


@pytest.mark.asyncio
async def test_results_aggregation():
    """Test that results from multiple modules can be aggregated."""
    api_keys = {}
    
    modules = [
        SearchEnginesModule(api_keys),
        SocialMediaModule(api_keys),
    ]
    
    results = []
    for module in modules:
        result = await module.search(email="test@example.com")
        results.append(result)
        await module.close()
    
    # Aggregate results
    total_results = sum(r.results_count for r in results)
    total_time = sum(r.execution_time_ms for r in results)
    
    assert total_results >= 0
    assert total_time >= 0
    assert len(results) == 2


@pytest.mark.asyncio
async def test_module_execution_time():
    """Test that modules track execution time."""
    module = SearchEnginesModule(api_keys={})
    
    result = await module.search(email="test@example.com")
    
    assert result.execution_time_ms >= 0
    assert isinstance(result.execution_time_ms, float)
    
    await module.close()


@pytest.mark.asyncio
async def test_cross_reference_search():
    """Test cross-referencing with multiple identifiers."""
    api_keys = {}
    
    modules = [
        SearchEnginesModule(api_keys),
        SocialMediaModule(api_keys),
    ]
    
    results = []
    for module in modules:
        result = await module.search(
            email="test@example.com",
            name="John Doe"
        )
        results.append(result)
        await module.close()
    
    # Verify both modules processed the inputs
    for result in results:
        assert result.success is True
        assert isinstance(result.data, dict)
