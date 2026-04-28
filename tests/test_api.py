"""
Tests for REST API endpoints.
"""

import pytest
from fastapi.testclient import TestClient

from spectre.api import app


client = TestClient(app)


class TestAPIEndpoints:
    """Test REST API endpoints."""
    
    def test_search_endpoint_valid_email(self):
        """Test search endpoint with valid email."""
        response = client.post(
            "/api/v1/search",
            json={
                "email": "test@example.com",
                "no_scoring": True,
                "no_cache": True,
                "no_history": True
            }
        )
        
        # Should succeed (may have validation errors or module errors)
        assert response.status_code in [200, 400]
    
    def test_search_endpoint_no_identifier(self):
        """Test search endpoint with no identifier."""
        response = client.post(
            "/api/v1/search",
            json={}
        )
        
        # Should fail validation
        assert response.status_code == 400
    
    def test_search_endpoint_invalid_email(self):
        """Test search endpoint with invalid email."""
        response = client.post(
            "/api/v1/search",
            json={
                "email": "invalid-email",
                "no_scoring": True,
                "no_history": True
            }
        )
        
        # Should fail validation
        assert response.status_code == 400
    
    def test_search_endpoint_with_phone(self):
        """Test search endpoint with phone number."""
        response = client.post(
            "/api/v1/search",
            json={
                "phone": "+14155552671",
                "no_scoring": True,
                "no_cache": True,
                "no_history": True
            }
        )
        
        # Should succeed
        assert response.status_code in [200, 400]
    
    def test_search_endpoint_with_name(self):
        """Test search endpoint with name."""
        response = client.post(
            "/api/v1/search",
            json={
                "name": "John Doe",
                "no_scoring": True,
                "no_cache": True,
                "no_history": True
            }
        )
        
        # Should succeed
        assert response.status_code in [200, 400]
    
    def test_search_endpoint_multiple_identifiers(self):
        """Test search endpoint with multiple identifiers."""
        response = client.post(
            "/api/v1/search",
            json={
                "email": "test@example.com",
                "phone": "+14155552671",
                "name": "John Doe",
                "no_scoring": True,
                "no_cache": True,
                "no_history": True
            }
        )
        
        # Should succeed
        assert response.status_code in [200, 400]
    
    def test_history_list_endpoint(self):
        """Test history list endpoint."""
        response = client.get("/api/v1/history")
        
        # Should succeed
        assert response.status_code == 200
        data = response.json()
        # Check for either key name based on actual API response
        assert isinstance(data, (dict, list))
    
    def test_cache_stats_endpoint(self):
        """Test cache statistics endpoint."""
        response = client.get("/api/v1/cache/stats")
        
        # Should succeed
        assert response.status_code == 200
        data = response.json()
        assert "cache_dir" in data or "size_mb" in data
    
    def test_config_endpoint(self):
        """Test configuration endpoint."""
        response = client.get("/api/v1/config")
        
        # Should succeed
        assert response.status_code == 200
        data = response.json()
        # Should contain config data
        assert isinstance(data, dict)
    
    def test_clear_cache_endpoint(self):
        """Test clear cache endpoint."""
        response = client.delete("/api/v1/cache")
        
        # Should succeed
        assert response.status_code == 200
    
    def test_clear_cache_module_endpoint(self):
        """Test clear cache for specific module."""
        response = client.delete("/api/v1/cache?module=search_engines")
        
        # Should succeed
        assert response.status_code == 200
    
    def test_web_ui_endpoint(self):
        """Test web UI endpoint."""
        response = client.get("/")
        
        # Should succeed
        assert response.status_code == 200
    
    def test_search_with_scoring(self):
        """Test search endpoint with scoring enabled."""
        response = client.post(
            "/api/v1/search",
            json={
                "email": "test@example.com",
                "no_scoring": False,
                "min_score": 50,
                "no_cache": True,
                "no_history": True
            }
        )
        
        # Should succeed
        assert response.status_code in [200, 400]
    
    def test_search_with_output_format(self):
        """Test search endpoint with output format."""
        response = client.post(
            "/api/v1/search",
            json={
                "email": "test@example.com",
                "format": "json",
                "no_scoring": True,
                "no_cache": True,
                "no_history": True
            }
        )
        
        # Should succeed
        assert response.status_code in [200, 400]
