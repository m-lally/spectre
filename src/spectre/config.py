"""
Configuration management for Spectre OSINT tool.

This module handles loading, saving, and validating configuration from YAML files.
Configuration is stored in ~/.spectre/config.yaml by default and includes:
- API keys for various OSINT services
- Module enable/disable settings
- Output formatting preferences
- Scoring and deduplication settings
- Cache configuration
- Search history settings
- Proxy and Tor configuration
- Notification settings
"""

import os
from pathlib import Path
from typing import Optional

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings


class APIKeys(BaseModel):
    """
    API key configuration for various OSINT services.
    
    This class stores API keys for all supported third-party services.
    Keys are optional - modules will fallback to free tiers or skip
    functionality if keys are not provided.
    """
    
    google_search: Optional[str] = Field(default=None, description="Google Custom Search API key")
    google_cx: Optional[str] = Field(default=None, description="Google Custom Search Engine ID")
    bing_search: Optional[str] = Field(default=None, description="Bing Search API key")
    virustotal: Optional[str] = Field(default=None, description="VirusTotal API key")
    shodan: Optional[str] = Field(default=None, description="Shodan API key")
    securitytrails: Optional[str] = Field(default=None, description="SecurityTrails API key")
    censys: Optional[str] = Field(default=None, description="Censys API key")
    whoisxml: Optional[str] = Field(default=None, description="WhoisXML API key")
    hunter: Optional[str] = Field(default=None, description="Hunter.io API key")
    emailrep: Optional[str] = Field(default=None, description="EmailRep.io API key")
    abuseipdb: Optional[str] = Field(default=None, description="AbuseIPDB API key")
    numverify: Optional[str] = Field(default=None, description="NumVerify API key")
    twilio: Optional[str] = Field(default=None, description="Twilio API key")
    truecaller: Optional[str] = Field(default=None, description="TrueCaller API key")
    whitepages: Optional[str] = Field(default=None, description="Whitepages API key")
    pipl: Optional[str] = Field(default=None, description="Pipl API key")
    fullcontact: Optional[str] = Field(default=None, description="FullContact API key")
    clearbit: Optional[str] = Field(default=None, description="Clearbit API key")
    twitter: Optional[str] = Field(default=None, description="Twitter/X API key")
    linkedin: Optional[str] = Field(default=None, description="LinkedIn API key")
    facebook: Optional[str] = Field(default=None, description="Facebook API key")
    instagram: Optional[str] = Field(default=None, description="Instagram API key")
    reddit: Optional[str] = Field(default=None, description="Reddit API key")
    haveibeenpwned: Optional[str] = Field(default=None, description="HaveIBeenPwned API key")
    breachdirectory: Optional[str] = Field(default=None, description="BreachDirectory API key")
    dehashed: Optional[str] = Field(default=None, description="DeHashed API key")
    intelx: Optional[str] = Field(default=None, description="Intelligence X API key")
    leaklookup: Optional[str] = Field(default=None, description="Leak-Lookup API key")
    scatteredsecrets: Optional[str] = Field(default=None, description="Scattered Secrets API key")
    reacher: Optional[str] = Field(default=None, description="Reacher.email API key")
    neverbounce: Optional[str] = Field(default=None, description="NeverBounce API key")
    zerobounce: Optional[str] = Field(default=None, description="ZeroBounce API key")
    threatcrowd: Optional[str] = Field(default=None, description="ThreatCrowd API key")
    censys_id: Optional[str] = Field(default=None, description="Censys API ID")
    censys_secret: Optional[str] = Field(default=None, description="Censys API Secret")
    certspotter: Optional[str] = Field(default=None, description="CertSpotter API key")


class ModuleConfig(BaseModel):
    """
    Configuration for enabling/disabling OSINT modules.
    
    Each module can be independently enabled or disabled. This allows
    users to customize which data sources are queried based on their
    needs and available API keys.
    """
    
    data_breaches: bool = Field(default=True, description="Enable data breach searches")
    dns_domain: bool = Field(default=True, description="Enable DNS/domain searches")
    email_reputation: bool = Field(default=True, description="Enable email reputation checks")
    people_search: bool = Field(default=True, description="Enable people search")
    phone_lookup: bool = Field(default=True, description="Enable phone number lookup")
    search_engines: bool = Field(default=True, description="Enable search engine queries")
    social_media: bool = Field(default=True, description="Enable social media searches")
    ip_lookup: bool = Field(default=True, description="Enable IP address lookup")
    username_search: bool = Field(default=True, description="Enable username search")
    domain_whois: bool = Field(default=True, description="Enable domain WHOIS lookup")
    ssl_cert: bool = Field(default=True, description="Enable SSL/TLS certificate lookup")
    crypto_address: bool = Field(default=True, description="Enable cryptocurrency address lookup")
    mac_address: bool = Field(default=True, description="Enable MAC address vendor lookup")
    cve_lookup: bool = Field(default=True, description="Enable CVE/vulnerability lookup")
    ip_reputation: bool = Field(default=True, description="Enable IP reputation/threat intelligence")
    dark_web: bool = Field(default=True, description="Enable dark web intelligence searches")
    cert_transparency: bool = Field(default=True, description="Enable certificate transparency monitoring")


class OutputConfig(BaseModel):
    """
    Configuration for output formatting and display.
    
    Controls how search results are presented to the user, including
    format selection and verbosity levels.
    """
    
    format: str = Field(default="json", description="Output format (json, pretty)")
    verbose: bool = Field(default=True, description="Verbose output")
    include_raw: bool = Field(default=False, description="Include raw API responses")


class ScoringConfig(BaseModel):
    """
    Configuration for result scoring and deduplication.
    
    Controls how results are scored for relevance and how duplicate
    results are identified and merged.
    """
    
    enabled: bool = Field(default=True, description="Enable result scoring")
    min_score_threshold: int = Field(default=50, description="Minimum score threshold (0-100)")
    source_weights: dict = Field(default_factory=dict, description="Custom source reliability weights")
    enable_deduplication: bool = Field(default=True, description="Enable result deduplication")
    fuzzy_match_threshold: float = Field(default=0.85, description="Fuzzy match threshold for name deduplication (0-1)")


class CacheConfig(BaseModel):
    """
    Configuration for the result caching system.
    
    Caching stores previous search results to avoid redundant API calls
    and improve performance on repeated queries.
    """
    
    enabled: bool = Field(default=True, description="Enable result caching")
    ttl_hours: int = Field(default=24, description="Cache time-to-live in hours")
    max_size_mb: int = Field(default=100, description="Maximum cache size in MB")
    cache_dir: Optional[str] = Field(default=None, description="Cache directory path")


class HistoryConfig(BaseModel):
    """
    Configuration for search history tracking.
    
    Controls how past searches are recorded and stored for audit
    purposes and review.
    """
    
    enabled: bool = Field(default=True, description="Enable search history tracking")
    max_entries: int = Field(default=1000, description="Maximum number of history entries to keep")
    history_file: Optional[str] = Field(default=None, description="History database file path")


class ProxyConfig(BaseModel):
    """
    Configuration for proxy settings and Tor support.
    
    Allows routing traffic through HTTP/HTTPS/SOCKS5 proxies or
    the Tor network for anonymity.
    """
    
    enabled: bool = Field(default=False, description="Enable proxy")
    http_proxy: Optional[str] = Field(default=None, description="HTTP proxy URL")
    https_proxy: Optional[str] = Field(default=None, description="HTTPS proxy URL")
    socks5_proxy: Optional[str] = Field(default=None, description="SOCKS5 proxy URL")
    tor_enabled: bool = Field(default=False, description="Enable Tor (SOCKS5 on 127.0.0.1:9050)")
    tor_socks_port: int = Field(default=9050, description="Tor SOCKS5 port")


class NotificationConfig(BaseModel):
    """
    Configuration for notifications.
    
    Controls how and when users are notified about search results,
    via email or webhooks.
    """
    
    enabled: bool = Field(default=False, description="Enable notifications")
    email_enabled: bool = Field(default=False, description="Enable email notifications")
    email_to: Optional[str] = Field(default=None, description="Email recipient address")
    email_from: Optional[str] = Field(default="spectre@localhost", description="Email sender address")
    smtp_server: Optional[str] = Field(default="localhost", description="SMTP server")
    smtp_port: int = Field(default=587, description="SMTP port")
    smtp_username: Optional[str] = Field(default=None, description="SMTP username")
    smtp_password: Optional[str] = Field(default=None, description="SMTP password")
    webhook_enabled: bool = Field(default=False, description="Enable webhook notifications")
    webhook_url: Optional[str] = Field(default=None, description="Webhook URL")
    notify_on_success: bool = Field(default=True, description="Notify on successful searches")
    notify_on_failure: bool = Field(default=True, description="Notify on failed searches")
    min_results_threshold: int = Field(default=1, description="Minimum results to trigger notification")


class SpectreConfig(BaseModel):
    """
    Main configuration model for Spectre.
    
    This is the top-level configuration object that aggregates all
    configuration sections into a single model for easy access.
    """
    
    api_keys: APIKeys = Field(default_factory=APIKeys)
    modules: ModuleConfig = Field(default_factory=ModuleConfig)
    output: OutputConfig = Field(default_factory=OutputConfig)
    scoring: ScoringConfig = Field(default_factory=ScoringConfig)
    cache: CacheConfig = Field(default_factory=CacheConfig)
    history: HistoryConfig = Field(default_factory=HistoryConfig)
    proxy: ProxyConfig = Field(default_factory=ProxyConfig)
    notifications: NotificationConfig = Field(default_factory=NotificationConfig)


class ConfigManager:
    """
    Manages configuration loading and saving.
    
    This class handles reading configuration from YAML files, validating
    it against the Pydantic models, and saving changes back to disk.
    """
    
    DEFAULT_CONFIG_DIR = Path.home() / ".spectre"
    CONFIG_FILE = DEFAULT_CONFIG_DIR / "config.yaml"
    
    def __init__(self, config_path: Optional[Path] = None):
        """
        Initialize ConfigManager.
        
        Args:
            config_path: Optional custom path to config file. If not provided,
                       uses ~/.spectre/config.yaml
        """
        self.config_path = config_path or self.CONFIG_FILE
        self._config: Optional[SpectreConfig] = None
    
    def load_config(self) -> SpectreConfig:
        """
        Load configuration from file.
        
        Reads the YAML configuration file and validates it against the
        SpectreConfig model. If the file doesn't exist or is invalid,
        returns default configuration.
        
        Returns:
            SpectreConfig: Loaded configuration or default if file doesn't exist
        """
        if not self.config_path.exists():
            return SpectreConfig()
        
        try:
            with open(self.config_path, "r") as f:
                config_data = yaml.safe_load(f) or {}
            return SpectreConfig(**config_data)
        except Exception as e:
            # Log error and return default config
            print(f"Warning: Failed to load config, using defaults: {e}")
            return SpectreConfig()
    
    def save_config(self, config: SpectreConfig) -> None:
        """
        Save configuration to file.
        
        Writes the configuration to YAML, excluding None values to keep
        the file clean. Creates the config directory if it doesn't exist.
        
        Args:
            config: Configuration to save
        """
        self.config_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(self.config_path, "w") as f:
            yaml.dump(config.model_dump(exclude_none=True), f, default_flow_style=False)
    
    @property
    def config(self) -> SpectreConfig:
        """
        Get or create configuration (lazy loading).
        
        Returns the cached configuration if available, otherwise loads
        it from disk. This avoids unnecessary file I/O.
        
        Returns:
            SpectreConfig: Current configuration
        """
        if self._config is None:
            self._config = self.load_config()
        return self._config
    
    def update_api_key(self, service: str, api_key: str) -> None:
        """
        Update a specific API key and save configuration.
        
        This is a convenience method for updating individual API keys
        without needing to manually edit the config file.
        
        Args:
            service: Service name (e.g., 'virustotal', 'shodan')
            api_key: API key value to set
        
        Raises:
            ValueError: If the service name is not recognized
        """
        if self._config is None:
            self._config = self.load_config()
        
        if hasattr(self._config.api_keys, service):
            setattr(self._config.api_keys, service, api_key)
            self.save_config(self._config)
        else:
            raise ValueError(f"Unknown service: {service}")
    
    def get_api_key(self, service: str) -> Optional[str]:
        """
        Get API key for a specific service.
        
        This is a convenience method for retrieving API keys from
        the configuration.
        
        Args:
            service: Service name (e.g., 'virustotal', 'shodan')
        
        Returns:
            API key value or None if not set
        """
        if self._config is None:
            self._config = self.load_config()
        
        return getattr(self._config.api_keys, service, None)
