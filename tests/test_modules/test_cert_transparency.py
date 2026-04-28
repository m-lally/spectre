"""
Unit tests for the Certificate Transparency module.

Tests coverage for:
- Module initialization and properties
- crt.sh certificate search (free, no API key)
- Censys certificate monitoring API
- CertSpotter certificate transparency API
- Facebook CT log monitoring
- Subdomain enumeration from certificate data
- Error handling for API failures
- Results structure validation

Note: All external API calls are mocked to ensure fast, reliable tests.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from spectre.modules.cert_transparency import CertTransparencyModule


class TestCertTransparencyModule:
    """Test certificate transparency module."""
    
    def test_module_properties(self):
        """Test module name and description."""
        module = CertTransparencyModule(api_keys={})
        
        assert module.name == "cert_transparency"
        assert "certificate" in module.description.lower()
    
    @pytest.mark.asyncio
    async def test_cert_transparency_no_domain(self):
        """Test cert transparency search without domain."""
        module = CertTransparencyModule(api_keys={})
        
        result = await module.search()
        
        assert result.success is True
        assert result.module_name == "cert_transparency"
        assert "message" in result.data
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_cert_transparency_with_email(self):
        """Test cert transparency search with email (extracts domain)."""
        module = CertTransparencyModule(api_keys={})
        
        result = await module.search(email="test@example.com")
        
        assert result.success is True
        assert result.module_name == "cert_transparency"
        assert isinstance(result.data, dict)
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_crtsh_check(self):
        """Test crt.sh certificate check."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {
                "id": "12345",
                "issuer_name": "C=US, O=Let's Encrypt, CN=R3",
                "common_name": "example.com",
                "name_value": "example.com",
                "not_before": "2024-01-01",
                "not_after": "2024-04-01",
                "serial_number": "00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:01"
            },
            {
                "id": "12346",
                "issuer_name": "C=US, O=Let's Encrypt, CN=R3",
                "common_name": "www.example.com",
                "name_value": "www.example.com",
                "not_before": "2024-01-01",
                "not_after": "2024-04-01",
                "serial_number": "00:00:00:00:00:00:00:00:00:00:00:00:00:00:00:02"
            }
        ]
        
        module = CertTransparencyModule(api_keys={})
        module.client.get = AsyncMock(return_value=mock_response)
        
        result = await module.search(email="test@example.com")
        
        assert result.success is True
        assert "crtsh" in result.data
        crtsh_data = result.data["crtsh"]
        assert "certificates" in crtsh_data
        assert "subdomains" in crtsh_data
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_crtsh_check_error(self):
        """Test crt.sh certificate check with error."""
        mock_response = MagicMock()
        mock_response.status_code = 500
        
        module = CertTransparencyModule(api_keys={})
        module.client.get = AsyncMock(return_value=mock_response)
        
        result = await module._check_crtsh("example.com")
        
        assert "error" in result
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_censys_check(self):
        """Test Censys certificate check."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "result": {
                "hits": [
                    {"fingerprint_sha256": "abc123", "names": ["example.com"]},
                    {"fingerprint_sha256": "def456", "names": ["www.example.com"]}
                ]
            }
        }
        
        module = CertTransparencyModule(api_keys={
            "censys_id": "test_id",
            "censys_secret": "test_secret"
        })
        module.client.get = AsyncMock(return_value=mock_response)
        
        result = await module.search(email="test@example.com")
        
        assert result.success is True
        assert "censys" in result.data
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_certspotter_check(self):
        """Test CertSpotter certificate check."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {
                "id": "cert123",
                "dns_names": ["example.com", "www.example.com"],
                "issuer": {"name": "Let's Encrypt"},
                "not_before": "2024-01-01T00:00:00Z",
                "not_after": "2024-04-01T00:00:00Z"
            }
        ]
        
        module = CertTransparencyModule(api_keys={"certspotter": "test_key"})
        module.client.get = AsyncMock(return_value=mock_response)
        
        result = await module.search(email="test@example.com")
        
        assert result.success is True
        assert "certspotter" in result.data
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_facebook_ct_check(self):
        """Test Facebook CT certificate check."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "data": [
                {"domains": ["example.com"], "issuer": "Let's Encrypt"},
                {"domains": ["www.example.com"], "issuer": "Let's Encrypt"}
            ]
        }
        
        module = CertTransparencyModule(api_keys={})
        module.client.get = AsyncMock(return_value=mock_response)
        
        result = await module._check_facebook_ct("example.com")
        
        assert isinstance(result, dict)
        assert "entries" in result
        
        await module.close()
    
    @pytest.mark.asyncio
    async def test_cert_transparency_returns_results_structure(self):
        """Test that cert transparency module returns proper result structure."""
        module = CertTransparencyModule(api_keys={})
        
        result = await module.search(email="test@example.com")
        
        assert hasattr(result, "module_name")
        assert hasattr(result, "success")
        assert hasattr(result, "data")
        assert hasattr(result, "results_count")
        assert hasattr(result, "execution_time_ms")
        
        assert result.module_name == "cert_transparency"
        assert isinstance(result.success, bool)
        
        await module.close()
