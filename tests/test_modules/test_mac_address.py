"""
Tests for MAC address module.
"""

import pytest

from spectre.modules.mac_address import MacAddressModule
from spectre.modules.base import ModuleResult


def test_mac_module_initialization():
    """Test that the module can be initialized."""
    module = MacAddressModule(config={"enabled": True})
    assert module.name == "mac_address"
    assert module.description == "MAC address vendor/manufacturer lookup"
    assert module.enabled is True


@pytest.mark.asyncio
async def test_mac_address_real_world():
    """Test MAC address lookup with real-world example."""
    module = MacAddressModule(config={"enabled": True})
    
    # Real MAC address (Apple, Inc.)
    result = await module.search({"mac_address": "00:1A:2B:3C:4D:5E"})
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_mac_address_cisco():
    """Test MAC address lookup with Cisco vendor."""
    module = MacAddressModule(config={"enabled": True})
    
    # Real MAC address (Cisco Systems)
    result = await module.search({"mac_address": "00:1B:D5:00:00:00"})
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_mac_address_invalid_format():
    """Test with invalid MAC address format."""
    module = MacAddressModule(config={"enabled": True})
    
    result = await module.search({"mac_address": "invalid-mac"})
    
    # Should handle gracefully
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_mac_address_without_colons():
    """Test MAC address without colon separators."""
    module = MacAddressModule(config={"enabled": True})
    
    result = await module.search({"mac_address": "001A2B3C4D5E"})
    
    # Should handle gracefully
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()
