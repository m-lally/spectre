"""
Tests for cryptocurrency address module.
"""

import pytest

from spectre.modules.crypto_address import CryptoAddressModule
from spectre.modules.base import ModuleResult


def test_crypto_module_initialization():
    """Test that the module can be initialized."""
    # Module expects config dict
    module = CryptoAddressModule(config={"enabled": True})
    assert module.name == "crypto_address"
    assert module.description == "Cryptocurrency address balance and transaction lookup"
    assert module.enabled is True


@pytest.mark.asyncio
async def test_crypto_btc_address():
    """Test Bitcoin address lookup with real-world example."""
    module = CryptoAddressModule(config={"enabled": True})
    
    # Real Bitcoin genesis block address
    result = await module.search({
        "crypto_address": "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa",
        "crypto_type": "btc"
    })
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    assert hasattr(result, "data")
    
    await module.close()


@pytest.mark.asyncio
async def test_crypto_eth_address():
    """Test Ethereum address lookup with real-world example."""
    module = CryptoAddressModule(config={"enabled": True})
    
    # Real Ethereum address (Vitalik Buterin's donation address)
    result = await module.search({
        "crypto_address": "0xab5801a7D398351b8bE11C439e05C5B3259aeC9B",
        "crypto_type": "eth"
    })
    
    # Check result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()


@pytest.mark.asyncio
async def test_crypto_invalid_address():
    """Test with invalid crypto address."""
    module = CryptoAddressModule(config={"enabled": True})
    
    result = await module.search({
        "crypto_address": "invalid_address",
        "crypto_type": "btc"
    })
    
    # Should handle gracefully
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    
    await module.close()
