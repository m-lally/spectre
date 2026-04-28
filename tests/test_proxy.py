"""
Tests for proxy configuration utilities.
"""

import pytest
from spectre.config import ProxyConfig
from spectre.utils.proxy import get_proxies, get_proxy_url


def test_get_proxies_disabled():
    """Test proxy configuration when disabled."""
    config = ProxyConfig(enabled=False)
    proxies = get_proxies(config)
    
    assert proxies["http://"] is None
    assert proxies["https://"] is None


def test_get_proxies_http():
    """Test HTTP proxy configuration."""
    config = ProxyConfig(
        enabled=True,
        http_proxy="http://proxy.example.com:8080"
    )
    proxies = get_proxies(config)
    
    assert proxies["http://"] is not None
    assert proxies["https://"] is None


def test_get_proxies_https():
    """Test HTTPS proxy configuration."""
    config = ProxyConfig(
        enabled=True,
        https_proxy="https://proxy.example.com:8443"
    )
    proxies = get_proxies(config)
    
    assert proxies["http://"] is None
    assert proxies["https://"] is not None


def test_get_proxies_socks5():
    """Test SOCKS5 proxy configuration."""
    config = ProxyConfig(
        enabled=True,
        socks5_proxy="socks5://proxy.example.com:1080"
    )
    proxies = get_proxies(config)
    
    assert proxies["http://"] is not None
    assert proxies["https://"] is not None


def test_get_proxies_tor():
    """Test Tor proxy configuration."""
    config = ProxyConfig(
        enabled=True,
        tor_enabled=True,
        tor_socks_port=9050
    )
    proxies = get_proxies(config)
    
    assert proxies["http://"] is not None
    assert proxies["https://"] is not None


def test_get_proxy_url_disabled():
    """Test proxy URL when disabled."""
    config = ProxyConfig(enabled=False)
    url = get_proxy_url(config)
    
    assert url is None


def test_get_proxy_url_http():
    """Test proxy URL for HTTP proxy."""
    config = ProxyConfig(
        enabled=True,
        http_proxy="http://proxy.example.com:8080"
    )
    url = get_proxy_url(config)
    
    assert url == "http://proxy.example.com:8080"


def test_get_proxy_url_https():
    """Test proxy URL for HTTPS proxy."""
    config = ProxyConfig(
        enabled=True,
        https_proxy="https://proxy.example.com:8443"
    )
    url = get_proxy_url(config)
    
    assert url == "https://proxy.example.com:8443"


def test_get_proxy_url_socks5():
    """Test proxy URL for SOCKS5 proxy."""
    config = ProxyConfig(
        enabled=True,
        socks5_proxy="socks5://proxy.example.com:1080"
    )
    url = get_proxy_url(config)
    
    assert url == "socks5://proxy.example.com:1080"


def test_get_proxy_url_tor():
    """Test proxy URL for Tor."""
    config = ProxyConfig(
        enabled=True,
        tor_enabled=True,
        tor_socks_port=9050
    )
    url = get_proxy_url(config)
    
    assert url == "socks5://127.0.0.1:9050"


def test_get_proxy_url_priority():
    """Test proxy URL priority (Tor > SOCKS5 > HTTPS > HTTP)."""
    config = ProxyConfig(
        enabled=True,
        http_proxy="http://proxy.example.com:8080",
        https_proxy="https://proxy.example.com:8443",
        socks5_proxy="socks5://proxy.example.com:1080"
    )
    url = get_proxy_url(config)
    
    # SOCKS5 should take priority over HTTPS and HTTP
    assert url == "socks5://proxy.example.com:1080"
