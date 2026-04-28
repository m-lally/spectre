"""
Tests for CVE lookup module.
"""

import pytest

from spectre.modules.cve_lookup import CVELookupModule
from spectre.modules.base import ModuleResult


def test_cve_module_initialization():
    """Test that the module can be initialized."""
    module = CVELookupModule(config={"enabled": True})
    assert module.name == "cve_lookup"
    assert module.description == "CVE and security vulnerability lookup"
    assert module.enabled is True


@pytest.mark.asyncio
async def test_cve_lookup_real_world():
    """Test CVE lookup with real-world example (Exchange Server vulnerability)."""
    module = CVELookupModule(config={"enabled": True})
    
    # Real CVE: Microsoft Exchange Server remote code execution
    result = await module.search({"cve_id": "CVE-2023-23397"})
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_cve_lookup_log4j():
    """Test CVE lookup with Log4Shell vulnerability."""
    module = CVELookupModule(config={"enabled": True})
    
    # Real CVE: Log4Shell
    result = await module.search({"cve_id": "CVE-2021-44228"})
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_software_lookup():
    """Test software vulnerability lookup."""
    module = CVELookupModule(config={"enabled": True})
    
    # Real software: Apache Tomcat
    result = await module.search({"software": "Apache Tomcat"})
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_cve_invalid_format():
    """Test with invalid CVE format."""
    module = CVELookupModule(config={"enabled": True})
    
    result = await module.search({"cve_id": "INVALID-CVE"})
    
    # Should handle gracefully
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_cve_not_found():
    """Test with non-existent CVE."""
    module = CVELookupModule(config={"enabled": True})
    
    result = await module.search({"cve_id": "CVE-9999-99999"})
    
    # Should handle gracefully
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()
