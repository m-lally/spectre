"""
OSINT modules for Spectre.

Each module handles a specific category of OSINT data gathering.
"""

from .base import BaseModule, ModuleResult
from .cert_transparency import CertTransparencyModule
from .cve_lookup import CVELookupModule
from .crypto_address import CryptoAddressModule
from .dark_web import DarkWebModule
from .data_breaches import DataBreachesModule
from .dns_domain import DNSDomainModule
from .domain_whois import DomainWhoisModule
from .email_reputation import EmailReputationModule
from .ip_lookup import IPLookupModule
from .ip_reputation import IPReputationModule
from .mac_address import MacAddressModule
from .people_search import PeopleSearchModule
from .phone_lookup import PhoneLookupModule
from .search_engines import SearchEnginesModule
from .social_media import SocialMediaModule
from .ssl_cert import SSLCertModule
from .username_search import UsernameSearchModule

__all__ = [
    "BaseModule",
    "ModuleResult",
    "CertTransparencyModule",
    "CVELookupModule",
    "CryptoAddressModule",
    "DarkWebModule",
    "DataBreachesModule",
    "DNSDomainModule",
    "DomainWhoisModule",
    "EmailReputationModule",
    "IPLookupModule",
    "IPReputationModule",
    "MacAddressModule",
    "PeopleSearchModule",
    "PhoneLookupModule",
    "SearchEnginesModule",
    "SocialMediaModule",
    "SSLCertModule",
    "UsernameSearchModule",
]


def get_enabled_modules(config):
    """
    Get list of enabled modules based on configuration.
    
    Args:
        config: SpectreConfig instance
        
    Returns:
        List of enabled module instances
    """
    modules = []
    
    if config.modules.data_breaches:
        modules.append(DataBreachesModule(config.api_keys.model_dump()))
    if config.modules.dns_domain:
        modules.append(DNSDomainModule(config.api_keys.model_dump()))
    if config.modules.email_reputation:
        modules.append(EmailReputationModule(config.api_keys.model_dump()))
    if config.modules.ip_lookup:
        modules.append(IPLookupModule(config.api_keys.model_dump()))
    if config.modules.people_search:
        modules.append(PeopleSearchModule(config.api_keys.model_dump()))
    if config.modules.phone_lookup:
        modules.append(PhoneLookupModule(config.api_keys.model_dump()))
    if config.modules.search_engines:
        modules.append(SearchEnginesModule(config.api_keys.model_dump()))
    if config.modules.social_media:
        modules.append(SocialMediaModule(config.api_keys.model_dump()))
    if config.modules.username_search:
        modules.append(UsernameSearchModule(config.api_keys.model_dump()))
    if config.modules.domain_whois:
        modules.append(DomainWhoisModule(config.api_keys.model_dump()))
    if config.modules.ssl_cert:
        modules.append(SSLCertModule(config.api_keys.model_dump()))
    if config.modules.crypto_address:
        modules.append(CryptoAddressModule(config.api_keys.model_dump()))
    if config.modules.mac_address:
        modules.append(MacAddressModule(config.api_keys.model_dump()))
    if config.modules.cve_lookup:
        modules.append(CVELookupModule(config.api_keys.model_dump()))
    if config.modules.ip_reputation:
        modules.append(IPReputationModule(config.api_keys.model_dump()))
    if getattr(config.modules, 'dark_web', False):
        modules.append(DarkWebModule(config.api_keys.model_dump()))
    if getattr(config.modules, 'cert_transparency', False):
        modules.append(CertTransparencyModule(config.api_keys.model_dump()))
    
    return modules
