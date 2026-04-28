"""
Tests for configuration management.
"""

import pytest
from pathlib import Path

from spectre.config import ConfigManager, SpectreConfig, APIKeys, ModuleConfig, OutputConfig


class TestConfigModels:
    """Test configuration models."""
    
    def test_api_keys_model(self):
        """Test APIKeys model."""
        api_keys = APIKeys(
            google_search="test_key",
            virustotal="vt_key",
        )
        assert api_keys.google_search == "test_key"
        assert api_keys.virustotal == "vt_key"
        assert api_keys.bing_search is None
    
    def test_module_config_model(self):
        """Test ModuleConfig model."""
        config = ModuleConfig(
            search_engines=True,
            social_media=False,
        )
        assert config.search_engines is True
        assert config.social_media is False
        assert config.data_breaches is True  # default
    
    def test_output_config_model(self):
        """Test OutputConfig model."""
        config = OutputConfig(
            format="json",
            verbose=True,
        )
        assert config.format == "json"
        assert config.verbose is True
        assert config.include_raw is False  # default
    
    def test_spectre_config_model(self):
        """Test SpectreConfig model."""
        config = SpectreConfig()
        assert isinstance(config.api_keys, APIKeys)
        assert isinstance(config.modules, ModuleConfig)
        assert isinstance(config.output, OutputConfig)


class TestConfigManager:
    """Test ConfigManager functionality."""
    
    @pytest.fixture
    def temp_config_path(self, tmp_path):
        """Create a temporary config file path."""
        return tmp_path / "config.yaml"
    
    def test_load_config_nonexistent(self, temp_config_path):
        """Test loading config when file doesn't exist."""
        manager = ConfigManager(config_path=temp_config_path)
        config = manager.load_config()
        assert isinstance(config, SpectreConfig)
    
    def test_save_and_load_config(self, temp_config_path):
        """Test saving and loading config."""
        manager = ConfigManager(config_path=temp_config_path)
        
        # Create and save config
        config = SpectreConfig(
            api_keys=APIKeys(google_search="test_key"),
            modules=ModuleConfig(search_engines=False),
        )
        manager.save_config(config)
        
        # Load config
        loaded_config = manager.load_config()
        assert loaded_config.api_keys.google_search == "test_key"
        assert loaded_config.modules.search_engines is False
    
    def test_update_api_key(self, temp_config_path):
        """Test updating an API key."""
        manager = ConfigManager(config_path=temp_config_path)
        
        manager.update_api_key("virustotal", "new_key")
        
        assert manager.get_api_key("virustotal") == "new_key"
    
    def test_get_api_key_nonexistent(self, temp_config_path):
        """Test getting a nonexistent API key."""
        manager = ConfigManager(config_path=temp_config_path)
        assert manager.get_api_key("nonexistent") is None
    
    def test_property_config(self, temp_config_path):
        """Test config property."""
        manager = ConfigManager(config_path=temp_config_path)
        config = manager.config
        assert isinstance(config, SpectreConfig)
