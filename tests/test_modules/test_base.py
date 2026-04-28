"""
Tests for base module functionality.
"""

import pytest

from spectre.modules.base import BaseModule, ModuleResult


class MockModule(BaseModule):
    """Mock module for testing."""
    
    @property
    def name(self) -> str:
        return "mock_module"
    
    @property
    def description(self) -> str:
        return "Mock module for testing"
    
    async def search(self, email=None, phone=None, name=None):
        return ModuleResult(
            module_name=self.name,
            success=True,
            data={"test": "data"},
            results_count=1,
            execution_time_ms=100.0,
        )


class TestBaseModule:
    """Test base module functionality."""
    
    @pytest.fixture
    def mock_module(self):
        """Create a mock module instance."""
        return MockModule(api_keys={})
    
    def test_module_properties(self, mock_module):
        """Test module properties."""
        assert mock_module.name == "mock_module"
        assert mock_module.description == "Mock module for testing"
    
    def test_has_required_api_key(self, mock_module):
        """Test API key checking."""
        assert mock_module.has_required_api_key("nonexistent") is False
        
        mock_module.api_keys = {"test_key": "value"}
        assert mock_module.has_required_api_key("test_key") is True
    
    @pytest.mark.asyncio
    async def test_search(self, mock_module):
        """Test search method."""
        result = await mock_module.search(email="test@example.com")
        assert result.success is True
        assert result.module_name == "mock_module"
        assert result.results_count == 1
    
    @pytest.mark.asyncio
    async def test_close(self, mock_module):
        """Test closing HTTP client."""
        await mock_module.close()
        # Should not raise an error


class TestModuleResult:
    """Test ModuleResult model."""
    
    def test_module_result_creation(self):
        """Test creating a ModuleResult."""
        result = ModuleResult(
            module_name="test",
            success=True,
            data={"key": "value"},
            results_count=5,
            execution_time_ms=123.45,
        )
        
        assert result.module_name == "test"
        assert result.success is True
        assert result.data == {"key": "value"}
        assert result.results_count == 5
        assert result.execution_time_ms == 123.45
    
    def test_module_result_with_error(self):
        """Test ModuleResult with error."""
        result = ModuleResult(
            module_name="test",
            success=False,
            error="Test error",
        )
        
        assert result.success is False
        assert result.error == "Test error"
        assert result.data is None
