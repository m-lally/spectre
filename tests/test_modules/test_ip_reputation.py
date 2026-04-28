"""
Tests for IP reputation module.
"""

import pytest

from spectre.modules.ip_reputation import IPReputationModule
from spectre.modules.base import ModuleResult


def test_ip_reputation_module_initialization():
    """Test that the module can be initialized."""
    module = IPReputationModule(config={"enabled": True})
    assert module.name == "ip_reputation"
    assert module.description == "IP address reputation and threat intelligence"
    assert module.enabled is True


@pytest.mark.asyncio
async def test_ip_reputation_google_dns():
    """Test IP reputation with real-world example (Google DNS)."""
    module = IPReputationModule(config={"enabled": True})
    
    # Real IP: Google DNS
    result = await module.search(ip="8.8.8.8")
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_ip_reputation_cloudflare():
    """Test IP reputation with Cloudflare DNS."""
    module = IPReputationModule(config={"enabled": True})
    
    # Real IP: Cloudflare DNS
    result = await module.search(ip="1.1.1.1")
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_ip_reputation_ipv6():
    """Test IP reputation with IPv6 address."""
    module = IPReputationModule(config={"enabled": True})
    
    # Real IPv6: Google DNS
    result = await module.search(ip="2001:4860:4860::8888")
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_ip_reputation_invalid():
    """Test with invalid IP address."""
    module = IPReputationModule(config={"enabled": True})
    
    result = await module.search(ip="999.999.999.999")
    
    # Should handle gracefully
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()
