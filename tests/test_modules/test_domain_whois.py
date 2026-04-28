"""
Tests for domain WHOIS module.
"""

import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from spectre.modules.domain_whois import DomainWhoisModule


class TestDomainWhoisModule:
    """Test domain WHOIS module."""
    
    def test_module_initialization(self):
        """Test module initialization."""
        config = {"enabled": True, "api_key": "test_key"}
        module = DomainWhoisModule(config)
        
        assert module.name == "domain_whois"
        assert module.description == "Domain WHOIS and registration information lookup"
        assert module.enabled is True
        assert module.api_key == "test_key"
    
    def test_module_initialization_defaults(self):
        """Test module initialization with defaults."""
        config = {}
        module = DomainWhoisModule(config)
        
        assert module.enabled is True
        assert module.api_key is None
    
    @pytest.mark.asyncio
    async def test_search_no_domain(self):
        """Test search with no domain."""
        config = {}
        module = DomainWhoisModule(config)
        
        result = await module.search({})
        
        assert result.success is False
        assert "No domain provided" in result.error
        assert result.results_count == 0
    
    @pytest.mark.asyncio
    @patch("httpx.AsyncClient")
    async def test_search_rdap_success(self, mock_client_class):
        """Test successful RDAP search."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "events": [
                {"eventAction": "registration", "eventDate": "2020-01-01"},
                {"eventAction": "last changed", "eventDate": "2023-01-01"},
                {"eventAction": "expiration", "eventDate": "2025-01-01"},
            ],
            "nameservers": [
                {"ldhName": "ns1.example.com"},
                {"ldhName": "ns2.example.com"},
            ],
            "entities": [
                {
                    "roles": ["registrar"],
                    "vcardArray": ["vcard", [["version", {}, "text", "4.0"], ["fn", {}, "text", "Example Registrar"]]]
                }
            ],
            "status": ["active"],
        }
        
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None
        mock_client_class.return_value = mock_client
        
        config = {}
        module = DomainWhoisModule(config)
        
        result = await module.search({"domain": "example.com"})
        
        assert result.success is True
        assert result.data["domain"] == "example.com"
        assert result.data["available"] is False
        assert result.data["created_date"] == "2020-01-01"
        assert len(result.data["name_servers"]) == 2
    
    @pytest.mark.asyncio
    @patch("httpx.AsyncClient")
    async def test_search_rdap_404(self, mock_client_class):
        """Test RDAP search with 404 (domain available)."""
        mock_response = MagicMock()
        mock_response.status_code = 404
        
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None
        mock_client_class.return_value = mock_client
        
        config = {}
        module = DomainWhoisModule(config)
        
        result = await module.search({"domain": "available.com"})
        
        assert result.success is True
        assert result.data["available"] is True
        assert result.data["domain"] == "available.com"
    
    @pytest.mark.asyncio
    @patch("httpx.AsyncClient")
    async def test_search_rdap_error(self, mock_client_class):
        """Test RDAP search with error status."""
        mock_response = MagicMock()
        mock_response.status_code = 500
        
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None
        mock_client_class.return_value = mock_client
        
        config = {}
        module = DomainWhoisModule(config)
        
        result = await module.search({"domain": "example.com"})
        
        assert result.success is False
        assert "500" in result.error
        assert result.results_count == 0
    
    @pytest.mark.asyncio
    @patch("httpx.AsyncClient")
    async def test_search_rdap_exception(self, mock_client_class):
        """Test RDAP search with exception."""
        mock_client = AsyncMock()
        mock_client.get.side_effect = Exception("Network error")
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None
        mock_client_class.return_value = mock_client
        
        config = {}
        module = DomainWhoisModule(config)
        
        result = await module.search({"domain": "example.com"})
        
        assert result.success is False
        assert "Network error" in result.error
        assert result.results_count == 0
    
    @pytest.mark.asyncio
    @patch("httpx.AsyncClient")
    async def test_search_api_success(self, mock_client_class):
        """Test successful API search."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "DomainInfo": {
                "domainAvailability": "UNAVAILABLE",
                "registrarName": "Example Registrar",
                "createdDate": "2020-01-01",
                "expiresDate": "2025-01-01",
                "updatedDate": "2023-01-01",
                "status": "active",
                "nameServers": {
                    "hostNames": ["ns1.example.com", "ns2.example.com"]
                },
                "registrant": {
                    "name": "John Doe",
                    "organization": "Example Org",
                    "country": "US",
                },
            },
        }
        
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None
        mock_client_class.return_value = mock_client
        
        config = {"api_key": "test_key"}
        module = DomainWhoisModule(config)
        
        result = await module.search({"domain": "example.com"})
        
        assert result.success is True
        assert result.data["domain"] == "example.com"
        assert result.data["available"] is False
        assert result.data["registrar"] == "Example Registrar"
        assert result.data["registrant"]["name"] == "John Doe"
    
    @pytest.mark.asyncio
    @patch("httpx.AsyncClient")
    async def test_search_api_available(self, mock_client_class):
        """Test API search with available domain."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "DomainInfo": {
                "domainAvailability": "AVAILABLE",
            },
        }
        
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None
        mock_client_class.return_value = mock_client
        
        config = {"api_key": "test_key"}
        module = DomainWhoisModule(config)
        
        result = await module.search({"domain": "available.com"})
        
        assert result.success is True
        assert result.data["available"] is True
        assert result.data["domain"] == "available.com"
    
    @pytest.mark.asyncio
    @patch("httpx.AsyncClient")
    async def test_search_api_error(self, mock_client_class):
        """Test API search with error status."""
        mock_response = MagicMock()
        mock_response.status_code = 500
        
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None
        mock_client_class.return_value = mock_client
        
        config = {"api_key": "test_key"}
        module = DomainWhoisModule(config)
        
        result = await module.search({"domain": "example.com"})
        
        assert result.success is False
        assert "500" in result.error
        assert result.results_count == 0
    
    @pytest.mark.asyncio
    @patch("httpx.AsyncClient")
    async def test_search_api_exception(self, mock_client_class):
        """Test API search with exception."""
        mock_client = AsyncMock()
        mock_client.get.side_effect = Exception("API error")
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None
        mock_client_class.return_value = mock_client
        
        config = {"api_key": "test_key"}
        module = DomainWhoisModule(config)
        
        result = await module.search({"domain": "example.com"})
        
        assert result.success is False
        assert "API error" in result.error
        assert result.results_count == 0
    
    @pytest.mark.asyncio
    @patch("httpx.AsyncClient")
    async def test_search_rdap_minimal_data(self, mock_client_class):
        """Test RDAP search with minimal response data."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "events": [],
            "nameservers": [],
            "entities": [],
            "status": [],
        }
        
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None
        mock_client_class.return_value = mock_client
        
        config = {}
        module = DomainWhoisModule(config)
        
        result = await module.search({"domain": "example.com"})
        
        assert result.success is True
        assert result.data["domain"] == "example.com"
        assert result.data["available"] is False
        assert result.data["created_date"] is None
        assert result.data["registrar"] is None
        assert len(result.data["name_servers"]) == 0
    
    @pytest.mark.asyncio
    @patch("httpx.AsyncClient")
    async def test_search_api_minimal_data(self, mock_client_class):
        """Test API search with minimal response data."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "DomainInfo": {},
        }
        
        mock_client = AsyncMock()
        mock_client.get.return_value = mock_response
        mock_client.__aenter__.return_value = mock_client
        mock_client.__aexit__.return_value = None
        mock_client_class.return_value = mock_client
        
        config = {"api_key": "test_key"}
        module = DomainWhoisModule(config)
        
        result = await module.search({"domain": "example.com"})
        
        assert result.success is True
        assert result.data["domain"] == "example.com"
        assert result.data["available"] is False
        assert result.data["registrar"] is None
