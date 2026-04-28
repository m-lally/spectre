"""
Integration tests for PeopleSearchModule.
"""

import pytest
from unittest.mock import AsyncMock, MagicMock

from spectre.modules.people_search import PeopleSearchModule
from spectre.modules.base import ModuleResult


@pytest.mark.asyncio
async def test_people_search_with_email():
    """Test people search module with email."""
    module = PeopleSearchModule(api_keys={})
    
    result = await module.search(email="test@example.com")
    
    assert result.success is True
    assert result.module_name == "people_search"
    assert isinstance(result.data, dict)
    
    await module.close()


@pytest.mark.asyncio
async def test_people_search_with_name():
    """Test people search module with name."""
    module = PeopleSearchModule(api_keys={})
    
    result = await module.search(name="John Doe")
    
    assert result.success is True
    assert result.module_name == "people_search"
    assert isinstance(result.data, dict)
    
    await module.close()


@pytest.mark.asyncio
async def test_people_search_with_phone():
    """Test people search module with phone."""
    module = PeopleSearchModule(api_keys={})
    
    result = await module.search(phone="+1234567890")
    
    assert result.success is True
    assert result.module_name == "people_search"
    
    await module.close()


@pytest.mark.asyncio
async def test_people_search_whitepages():
    """Test Whitepages with API key."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "results": [
            {
                "name": "John Doe",
                "age": 30
            }
        ]
    }
    
    module = PeopleSearchModule(api_keys={"whitepages": "test_key"})
    module.client.get = AsyncMock(return_value=mock_response)
    
    result = await module.search(name="John Doe")
    
    assert result.success is True
    assert "whitepages" in result.data
    assert len(result.data["whitepages"]) > 0
    
    await module.close()


@pytest.mark.asyncio
async def test_people_search_pipl():
    """Test Pipl with API key."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "person": {
            "names": [{"first": "John", "last": "Doe"}]
        }
    }
    
    module = PeopleSearchModule(api_keys={"pipl": "test_key"})
    module.client.post = AsyncMock(return_value=mock_response)
    
    result = await module.search(email="test@example.com")
    
    assert result.success is True
    assert "pipl" in result.data
    
    await module.close()


@pytest.mark.asyncio
async def test_people_search_fullcontact():
    """Test FullContact with API key."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "fullName": "John Doe",
        "email": "test@example.com"
    }
    
    module = PeopleSearchModule(api_keys={"fullcontact": "test_key"})
    module.client.get = AsyncMock(return_value=mock_response)
    
    result = await module.search(email="test@example.com")
    
    assert result.success is True
    assert "fullcontact" in result.data
    
    await module.close()


@pytest.mark.asyncio
async def test_people_search_clearbit():
    """Test Clearbit with API key."""
    mock_response = MagicMock()
    mock_response.status_code = 200
    mock_response.json.return_value = {
        "person": {
            "name": {
                "fullName": "John Doe"
            }
        }
    }
    
    module = PeopleSearchModule(api_keys={"clearbit": "test_key"})
    module.client.get = AsyncMock(return_value=mock_response)
    
    result = await module.search(email="test@example.com")
    
    assert result.success is True
    assert "clearbit" in result.data
    
    await module.close()


@pytest.mark.asyncio
async def test_people_search_returns_results_structure():
    """Test that people search module returns proper result structure."""
    module = PeopleSearchModule(api_keys={})
    
    result = await module.search(email="test@example.com")
    
    # Verify result structure
    assert hasattr(result, "module_name")
    assert hasattr(result, "success")
    assert hasattr(result, "data")
    assert hasattr(result, "results_count")
    assert hasattr(result, "execution_time_ms")
    
    assert result.module_name == "people_search"
    assert isinstance(result.success, bool)
    assert isinstance(result.results_count, int)
    
    await module.close()
