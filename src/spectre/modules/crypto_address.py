"""
Cryptocurrency address lookup module for Spectre OSINT tool.

This module provides information about cryptocurrency addresses including balance,
transaction counts, and other relevant data. It currently supports:
- Bitcoin (BTC) via blockchain.info API
- Ethereum (ETH) via Etherscan API (free tier)

This is useful for financial investigations, tracking cryptocurrency flows,
and identifying wallet activity patterns.
"""

import httpx
from typing import Dict, Optional

from .base import BaseModule, ModuleResult


class CryptoAddressModule(BaseModule):
    """
    Module for cryptocurrency address lookup and analysis.
    
    This module queries public blockchain APIs to retrieve information about
    cryptocurrency wallets, including balances and transaction history.
    """
    
    name = "crypto_address"
    description = "Cryptocurrency address balance and transaction lookup"
    
    def __init__(self, config: Dict):
        """
        Initialize crypto address module.
        
        Args:
            config: Module configuration dictionary containing:
                    - enabled: Whether the module is enabled
        """
        super().__init__(config)
        self.enabled = config.get("enabled", True)
    
    async def search(self, query: Dict[str, Optional[str]]) -> ModuleResult:
        """
        Search for cryptocurrency address information.
        
        This method routes the request to the appropriate blockchain API based
        on the cryptocurrency type specified in the query.
        
        Args:
            query: Search query dictionary containing:
                   - crypto_address: The cryptocurrency address to look up (required)
                   - crypto_type: Type of cryptocurrency (btc, eth) - defaults to btc
        
        Returns:
            ModuleResult with cryptocurrency wallet information
        """
        address = query.get("crypto_address")
        crypto_type = query.get("crypto_type", "btc").lower()
        
        if not address:
            return ModuleResult(
                module_name=self.name,
                success=False,
                error="No cryptocurrency address provided in query",
                results_count=0,
                execution_time_ms=0.0,
            )
        
        try:
            # Route to appropriate blockchain API based on crypto type
            if crypto_type == "btc":
                return await self._search_btc(address)
            elif crypto_type == "eth":
                return await self._search_eth(address)
            else:
                return ModuleResult(
                    module_name=self.name,
                    success=False,
                    error=f"Unsupported crypto type: {crypto_type}. Supported: btc, eth",
                    results_count=0,
                    execution_time_ms=0.0,
                )
        except Exception as e:
            return ModuleResult(
                module_name=self.name,
                success=False,
                error=str(e),
                results_count=0,
                execution_time_ms=0.0,
            )
    
    async def _search_btc(self, address: str) -> ModuleResult:
        """
        Search Bitcoin address using blockchain.info API.
        
        This method queries the blockchain.info public API to retrieve balance
        and transaction information for a Bitcoin address.
        
        Args:
            address: Bitcoin address to look up
        
        Returns:
            ModuleResult with Bitcoin wallet information
        """
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                # Query blockchain.info balance API
                url = f"https://blockchain.info/balance?active={address}"
                
                response = await client.get(url)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if address in data:
                        addr_data = data[address]
                        # Convert satoshis to BTC (1 BTC = 100,000,000 satoshis)
                        result = {
                            "address": address,
                            "crypto_type": "BTC",
                            "final_balance": addr_data.get("final_balance", 0) / 100000000,
                            "total_received": addr_data.get("total_received", 0) / 100000000,
                            "total_sent": addr_data.get("total_sent", 0) / 100000000,
                            "n_tx": addr_data.get("n_tx", 0),  # Number of transactions
                        }
                        
                        return ModuleResult(
                            module_name=self.name,
                            success=True,
                            data=result,
                            results_count=1,
                            execution_time_ms=0.0,
                        )
                    else:
                        return ModuleResult(
                            module_name=self.name,
                            success=False,
                            error="Address not found in blockchain",
                            results_count=0,
                            execution_time_ms=0.0,
                        )
                else:
                    return ModuleResult(
                        module_name=self.name,
                        success=False,
                        error=f"API returned status {response.status_code}",
                        results_count=0,
                        execution_time_ms=0.0,
                    )
        except Exception as e:
            return ModuleResult(
                module_name=self.name,
                success=False,
                error=str(e),
                results_count=0,
                execution_time_ms=0.0,
            )
    
    async def _search_eth(self, address: str) -> ModuleResult:
        """
        Search Ethereum address using Etherscan API (free tier).
        
        This method queries the Etherscan public API to retrieve balance
        information for an Ethereum address. The free tier has rate limits.
        
        Args:
            address: Ethereum address to look up
        
        Returns:
            ModuleResult with Ethereum wallet information
        """
        try:
            async with httpx.AsyncClient(timeout=15.0) as client:
                # Query Etherscan API for account balance
                url = f"https://api.etherscan.io/api"
                params = {
                    "module": "account",
                    "action": "balance",
                    "address": address,
                    "tag": "latest",
                    "apikey": "YourApiKeyToken",  # Free tier works without key
                }
                
                response = await client.get(url, params=params)
                
                if response.status_code == 200:
                    data = response.json()
                    
                    if data.get("status") == "1":
                        # Balance is returned in wei, convert to ETH
                        balance_wei = int(data.get("result", 0))
                        balance_eth = balance_wei / 10**18  # 1 ETH = 10^18 wei
                        
                        result = {
                            "address": address,
                            "crypto_type": "ETH",
                            "balance": balance_eth,
                            "balance_wei": balance_wei,
                        }
                        
                        return ModuleResult(
                            module_name=self.name,
                            success=True,
                            data=result,
                            results_count=1,
                            execution_time_ms=0.0,
                        )
                    else:
                        return ModuleResult(
                            module_name=self.name,
                            success=False,
                            error=data.get("message", "Unknown error from Etherscan API"),
                            results_count=0,
                            execution_time_ms=0.0,
                        )
                else:
                    return ModuleResult(
                        module_name=self.name,
                        success=False,
                        error=f"API returned status {response.status_code}",
                        results_count=0,
                        execution_time_ms=0.0,
                    )
        except Exception as e:
            return ModuleResult(
                module_name=self.name,
                success=False,
                error=str(e),
                results_count=0,
                execution_time_ms=0.0,
            )
