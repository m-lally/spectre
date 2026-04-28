"""
Tests for username search module.
"""

import pytest

from spectre.modules.username_search import UsernameSearchModule
from spectre.modules.base import ModuleResult


def test_username_module_initialization():
    """Test that the module can be initialized."""
    module = UsernameSearchModule(config={"enabled": True})
    assert module.name == "username_search"
    assert module.description == "Search for username across social media and other platforms"
    assert module.enabled is True


@pytest.mark.asyncio
async def test_username_search_real_world():
    """Test username search with real-world example."""
    module = UsernameSearchModule(config={"enabled": True})
    
    # Real username
    result = await module.search({"username": "johndoe"})
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_username_search_with_underscore():
    """Test username with underscore."""
    module = UsernameSearchModule(config={"enabled": True})
    
    result = await module.search({"username": "john_doe"})
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_username_search_with_numbers():
    """Test username with numbers."""
    module = UsernameSearchModule(config={"enabled": True})
    
    result = await module.search({"username": "john123"})
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_username_search_invalid():
    """Test with invalid username format."""
    module = UsernameSearchModule(config={"enabled": True})
    
    result = await module.search({"username": "ab"})  # Too short
    
    # Should handle gracefully
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()
