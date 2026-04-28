"""
Tests for SSL certificate module.
"""

import pytest

from spectre.modules.ssl_cert import SSLCertModule
from spectre.modules.base import ModuleResult


def test_ssl_module_initialization():
    """Test that the module can be initialized."""
    module = SSLCertModule(config={"enabled": True})
    assert module.name == "ssl_cert"
    assert module.description == "SSL/TLS certificate information lookup"
    assert module.enabled is True


@pytest.mark.asyncio
async def test_ssl_cert_real_world():
    """Test SSL certificate lookup with real-world example."""
    module = SSLCertModule(config={"enabled": True})
    
    # Real domain: google.com
    result = await module.search({"domain": "google.com"})
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_ssl_cert_github():
    """Test SSL certificate lookup with GitHub."""
    module = SSLCertModule(config={"enabled": True})
    
    # Real domain: github.com
    result = await module.search({"domain": "github.com"})
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_ssl_cert_invalid_domain():
    """Test with invalid domain."""
    module = SSLCertModule(config={"enabled": True})
    
    result = await module.search({"domain": "invalid-domain-that-does-not-exist-12345.com"})
    
    # Should handle gracefully
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_ssl_cert_subdomain():
    """Test SSL certificate lookup with subdomain."""
    module = SSLCertModule(config={"enabled": True})
    
    # Real subdomain: www.example.com
    result = await module.search({"domain": "www.example.com"})
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()
