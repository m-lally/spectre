"""
Proxy configuration and utilities for Spectre OSINT tool.

Supports HTTP, HTTPS, SOCKS5, and Tor proxies.
"""

from typing import Dict, Optional

from httpx import Proxy


def get_proxies(proxy_config) -> Dict[str, Optional[Proxy]]:
    """
    Get proxy configuration for httpx client.
    
    Args:
        proxy_config: ProxyConfig instance
        
    Returns:
        Dictionary of proxy URLs for httpx
    """
    if not proxy_config.enabled:
        return {
            "http://": None,
            "https://": None,
        }
    
    proxies = {
        "http://": None,
        "https://": None,
    }
    
    # Use Tor if enabled
    if proxy_config.tor_enabled:
        tor_proxy = f"socks5://127.0.0.1:{proxy_config.tor_socks_port}"
        proxies["http://"] = Proxy(tor_proxy)
        proxies["https://"] = Proxy(tor_proxy)
        return proxies
    
    # Use configured proxies
    if proxy_config.http_proxy:
        proxies["http://"] = Proxy(proxy_config.http_proxy)
    
    if proxy_config.https_proxy:
        proxies["https://"] = Proxy(proxy_config.https_proxy)
    
    if proxy_config.socks5_proxy:
        proxies["http://"] = Proxy(proxy_config.socks5_proxy)
        proxies["https://"] = Proxy(proxy_config.socks5_proxy)
    
    return proxies


def get_proxy_url(proxy_config) -> Optional[str]:
    """
    Get a single proxy URL string for display purposes.
    
    Args:
        proxy_config: ProxyConfig instance
        
    Returns:
        Proxy URL string or None
    """
    if not proxy_config.enabled:
        return None
    
    if proxy_config.tor_enabled:
        return f"socks5://127.0.0.1:{proxy_config.tor_socks_port}"
    
    if proxy_config.socks5_proxy:
        return proxy_config.socks5_proxy
    
    if proxy_config.https_proxy:
        return proxy_config.https_proxy
    
    if proxy_config.http_proxy:
        return proxy_config.http_proxy
    
    return None
