"""
Main CLI entry point for Spectre OSINT tool.

This module provides the command-line interface for Spectre, using Typer
for command parsing and Rich for beautiful terminal output. It includes
commands for:
- search: Perform OSINT searches on various identifiers
- template: Manage search templates/presets
- config: View and edit configuration
- history: View search history
"""

import asyncio
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

import questionary
import typer
from rich.console import Console
from rich.table import Table

from .config import CacheConfig, ConfigManager, ProxyConfig, SpectreConfig
from .logger import ProgressLogger, setup_logging
from .modules import (
    DataBreachesModule,
    DNSDomainModule,
    EmailReputationModule,
    ModuleResult,
    PeopleSearchModule,
    PhoneLookupModule,
    SearchEnginesModule,
    SocialMediaModule,
    get_enabled_modules,
)
from .utils.cli_graphics import (
    Colors,
    ICONS,
    create_progress_bar,
    get_module_color,
    print_box,
    print_error,
    print_header,
    print_info,
    print_logo,
    print_module_status,
    print_result_summary,
    print_separator,
    print_success,
    print_warning,
    print_welcome,
)
from .utils.formatters import format_results_json
from .validators import validate_all_inputs

# Initialize Typer app with help text and configuration
app = typer.Typer(
    name="spectre",
    help="Spectre - Production-ready OSINT CLI tool for deep analysis",
    add_completion=False,
)

# Initialize Rich console for formatted output
console = Console()

# Global config manager instance for accessing configuration
config_manager = ConfigManager()


@app.command()
def template(
    name: Optional[str] = typer.Argument(None, help="Name of the template to view, save, or delete"),
    save: bool = typer.Option(False, "--save", "-s", help="Save current search parameters as a new template with the given name"),
    delete: bool = typer.Option(False, "--delete", "-d", help="Delete the template with the specified name"),
    list: bool = typer.Option(False, "--list", "-l", help="List all available saved templates with their descriptions"),
) -> None:
    """
    Manage search templates for quick access to common investigations.
    
    Templates allow you to save and reuse search configurations, including
    query parameters, enabled modules, output format, and other settings.
    This is useful for recurring investigations or standard operating procedures.
    
    **Actions:**
    - List templates: spectre template --list
    - View template details: spectre template phishing_investigation
    - Delete a template: spectre template old_investigation --delete
    
    **Template Storage:**
    Templates are stored as JSON files in ~/.spectre/templates/
    Default templates are included for common use cases.
    
    **Note:** To save a template, use the search command with the --save-template flag.
    """
    from .utils.templates import TemplateManager, initialize_default_templates
    
    # Ensure default templates exist
    initialize_default_templates()
    
    manager = TemplateManager()
    
    # Handle list operation
    if list:
        templates = manager.list_templates()
        print_header(console, "Available Templates")
        for template in templates:
            console.print(f"  [{Colors.PRIMARY}]{template.name}[/{Colors.PRIMARY}]: {template.description}")
        console.print(f"\n[{Colors.DIM}]Templates directory: {manager.get_template_path()}[/{Colors.DIM}]")
        return
    
    # Require name for other operations
    if not name:
        print_error(console, "Template name is required unless using --list")
        raise typer.Exit(1)
    
    # Handle delete operation
    if delete:
        if manager.delete_template(name):
            print_success(console, f"Template '{name}' deleted")
        else:
            print_error(console, f"Template '{name}' not found")
        return
    
    # Handle save operation (placeholder - needs integration with search)
    if save:
        print_warning(console, "To save a template, use the search command with --save-template flag")
        return
    
    # Default: load and display template details
    template = manager.load_template(name)
    if template:
        print_header(console, f"Template: {template.name}")
        console.print(f"[{Colors.DIM}]Description:[/{Colors.DIM}] {template.description}")
        console.print(f"[{Colors.DIM}]Query:[/{Colors.DIM}] {template.query}")
        console.print(f"[{Colors.DIM}]Modules:[/{Colors.DIM}] {', '.join(template.modules) if template.modules else 'All'}")
        console.print(f"[{Colors.DIM}]Format:[/{Colors.DIM}] {template.format}")
        console.print(f"[{Colors.DIM}]Scoring:[/{Colors.DIM}] {'Enabled' if template.scoring_enabled else 'Disabled'}")
        console.print(f"[{Colors.DIM}]Deduplication:[/{Colors.DIM}] {'Enabled' if template.deduplication_enabled else 'Disabled'}")
        console.print(f"[{Colors.DIM}]Parallel:[/{Colors.DIM}] {'Enabled' if template.parallel else 'Disabled'}")
    else:
        print_error(console, f"Template '{name}' not found")
        print_info(console, "Use --list to see available templates")


@app.command()
def search(
    email: Optional[str] = typer.Option(None, "--email", "-e", help="Email address to investigate for breaches, reputation, and associated accounts"),
    phone: Optional[str] = typer.Option(None, "--phone", "-p", help="Phone number in international format (e.g., +1234567890) for carrier lookup and validation"),
    name: Optional[str] = typer.Option(None, "--name", "-n", help="Full name of a person for people search and social media lookup"),
    ip: Optional[str] = typer.Option(None, "--ip", "-i", help="IPv4 or IPv6 address for geolocation, reputation, and threat intelligence"),
    username: Optional[str] = typer.Option(None, "--username", "-u", help="Username/handle to search across social media platforms and websites"),
    domain: Optional[str] = typer.Option(None, "--domain", "-d", help="Domain name for WHOIS lookup, DNS analysis, and SSL certificate information"),
    mac_address: Optional[str] = typer.Option(None, "--mac", "-m", help="MAC address (e.g., 00:1A:2B:3C:4D:5E) for vendor/manufacturer identification"),
    crypto_address: Optional[str] = typer.Option(None, "--crypto", "-c", help="Cryptocurrency wallet address for blockchain transaction history and balance lookup"),
    crypto_type: str = typer.Option("btc", "--crypto-type", help="Cryptocurrency type: 'btc' for Bitcoin or 'eth' for Ethereum (default: btc)"),
    cve_id: Optional[str] = typer.Option(None, "--cve", help="CVE identifier (e.g., CVE-2023-1234) for vulnerability details and CVSS scores"),
    software: Optional[str] = typer.Option(None, "--software", "-s", help="Software name to search for associated vulnerabilities and security issues"),
    template: Optional[str] = typer.Option(None, "--template", "-t", help="Name of a saved search template to load pre-configured search parameters"),
    verbose: bool = typer.Option(True, "--verbose", "-v", help="Enable detailed output with progress indicators and module status"),
    output_file: Optional[str] = typer.Option(None, "--output", "-o", help="File path to save results (supports .json, .html, .csv, .pdf extensions)"),
    format: str = typer.Option("json", "--format", "-f", help="Output format: 'json' for machine-readable, 'html' for browser view, 'csv' for spreadsheets, or 'pdf' for reports (default: json)"),
    no_scoring: bool = typer.Option(False, "--no-scoring", help="Disable automatic result scoring and relevance ranking"),
    min_score: Optional[int] = typer.Option(None, "--min-score", help="Minimum relevance score threshold (0-100) to include in results (default: 50)"),
    no_deduplication: bool = typer.Option(False, "--no-deduplication", help="Disable automatic removal of duplicate results across modules"),
    no_cache: bool = typer.Option(False, "--no-cache", help="Disable result caching to force fresh API calls (slower but ensures latest data)"),
    parallel: bool = typer.Option(True, "--parallel", help="Run modules in parallel for faster results (default: enabled)"),
    filter_module: Optional[str] = typer.Option(None, "--filter-module", help="Filter results to only include data from a specific module (e.g., 'data_breaches')"),
    filter_success: Optional[bool] = typer.Option(None, "--filter-success", help="Filter results: True to show only successful queries, False to show only failures"),
    sort_by: str = typer.Option("default", "--sort-by", help="Sort results by: 'default' (module order), 'score' (relevance), 'time' (execution speed), or 'count' (result quantity)"),
    sort_desc: bool = typer.Option(False, "--sort-desc", help="Sort results in descending order (highest first) instead of ascending"),
    limit: Optional[int] = typer.Option(None, "--limit", "-l", help="Maximum number of results to return per module (useful for large datasets)"),
    batch: Optional[str] = typer.Option(None, "--batch", "-b", help="Path to a file containing multiple queries (CSV or JSON format) for batch processing"),
    batch_format: str = typer.Option("csv", "--batch-format", help="Format of batch file: 'csv' for comma-separated values or 'json' for JSON array (default: csv)"),
    batch_output_dir: Optional[str] = typer.Option(None, "--batch-output-dir", help="Directory where batch results will be saved as individual files"),
    proxy: Optional[str] = typer.Option(None, "--proxy", help="Proxy server URL for routing traffic (e.g., http://proxy.example.com:8080 or socks5://127.0.0.1:1080)"),
    tor: bool = typer.Option(False, "--tor", help="Route all traffic through Tor network for anonymity (requires Tor service running on localhost:9050)"),
) -> None:
    """
    Perform comprehensive OSINT search on various identifiers.
    
    This is the main command for Spectre. It queries multiple OSINT data sources
    simultaneously to gather intelligence on email addresses, phone numbers, names,
    IP addresses, usernames, domains, MAC addresses, cryptocurrency addresses, and CVEs.
    
    **Required:**
    At least one identifier (email, phone, name, ip, username, domain, mac_address,
    crypto_address, cve_id, or software) must be provided.
    
    **Examples:**
    - Search by email: spectre search --email test@example.com
    - Search by IP with Tor: spectre search --ip 8.8.8.8 --tor
    - Search by domain: spectre search --domain example.com --format html
    - Batch search: spectre search --batch queries.csv
    - Use template: spectre search --template phishing_investigation
    
    **Output:**
    Results are returned in JSON format by default, but can be exported to HTML,
    CSV, or PDF. Results include raw data from each module, summary statistics,
    and optional scoring/deduplication.
    
    **Performance:**
    Modules run in parallel by default for faster results. Use --no-cache to force
    fresh API calls when you need the most current data.
    """
    # Handle template loading and merging with CLI arguments
    if template:
        from .utils.templates import TemplateManager, initialize_default_templates
        initialize_default_templates()
        manager = TemplateManager()
        loaded_template = manager.load_template(template)
        
        if not loaded_template:
            print_error(console, f"Template '{template}' not found")
            print_info(console, "Use 'spectre template --list' to see available templates")
            raise typer.Exit(1)
        
        # Apply template query parameters (CLI arguments take precedence)
        if loaded_template.query:
            # Merge template query with CLI arguments (CLI takes precedence)
            if not email and loaded_template.query.get("email"):
                email = loaded_template.query["email"]
            if not phone and loaded_template.query.get("phone"):
                phone = loaded_template.query["phone"]
            if not name and loaded_template.query.get("name"):
                name = loaded_template.query["name"]
            if not ip and loaded_template.query.get("ip"):
                ip = loaded_template.query["ip"]
            if not username and loaded_template.query.get("username"):
                username = loaded_template.query["username"]
            if not domain and loaded_template.query.get("domain"):
                domain = loaded_template.query["domain"]
            if not mac_address and loaded_template.query.get("mac_address"):
                mac_address = loaded_template.query["mac_address"]
            if not crypto_address and loaded_template.query.get("crypto_address"):
                crypto_address = loaded_template.query["crypto_address"]
            if not cve_id and loaded_template.query.get("cve_id"):
                cve_id = loaded_template.query["cve_id"]
            if not software and loaded_template.query.get("software"):
                software = loaded_template.query["software"]
        
        # Apply template format if not overridden by CLI
        if format == "json" and loaded_template.format != "json":
            format = loaded_template.format
        
        # Apply template scoring settings if not overridden by CLI
        if not no_scoring and not loaded_template.scoring_enabled:
            no_scoring = True
        if not no_deduplication and not loaded_template.deduplication_enabled:
            no_deduplication = True
        
        # Apply template parallel setting if not overridden by CLI
        parallel = loaded_template.parallel
        
        print_info(console, f"Using template: {template}")
    
    # Handle batch processing mode
    if batch:
        return run_batch_search(
            batch_file=batch,
            batch_format=batch_format,
            output_dir=batch_output_dir,
            output_format=format,
            output_file=output_file,
            verbose=verbose,
            no_scoring=no_scoring,
            min_score=min_score,
            no_deduplication=no_deduplication,
            no_cache=no_cache,
            proxy=proxy,
            tor=tor,
        )
    
    # Setup logging and progress tracking
    logger = setup_logging(verbose)
    progress_logger = ProgressLogger(logger, console)
    
    # Validate all input identifiers
    validation = validate_all_inputs(
        email, phone, name, ip, username, domain, mac_address,
        crypto_address, cve_id, software
    )
    
    # Check if at least one valid identifier was provided
    if not validation["overall"]["valid"]:
        print_error(console, validation['overall']['error'])
        raise typer.Exit(1)
    
    # Check individual field validations and report errors
    for field in ["email", "phone", "name", "ip", "username", "domain", "mac_address", "crypto_address", "cve_id", "software"]:
        if validation[field]["error"]:
            print_error(console, f"{field}: {validation[field]['error']}")
            raise typer.Exit(1)
    
    # Extract normalized values from validation
    normalized_email = validation["email"]["normalized"]
    normalized_phone = validation["phone"]["normalized"]
    normalized_name = validation["name"]["normalized"]
    normalized_domain = validation["domain"]["normalized"]
    normalized_mac = validation["mac_address"]["normalized"]
    normalized_cve = validation["cve_id"]["normalized"]
    
    # Load configuration from file
    config = config_manager.config
    
    # Override scoring configuration with CLI flags (CLI takes precedence)
    scoring_config = config.scoring
    if no_scoring:
        scoring_config.enabled = False
    if min_score is not None:
        scoring_config.min_score_threshold = min_score
    if no_deduplication:
        scoring_config.enable_deduplication = False
    
    # Override cache config with CLI flags
    cache_config = config.cache
    if no_cache:
        cache_config.enabled = False
    
    # Override proxy config with CLI flags
    proxy_config = config.proxy
    if proxy:
        proxy_config.enabled = True
        if proxy.startswith("socks5://"):
            proxy_config.socks5_proxy = proxy
        elif proxy.startswith("https://"):
            proxy_config.https_proxy = proxy
        else:
            proxy_config.http_proxy = proxy
    if tor:
        proxy_config.enabled = True
        proxy_config.tor_enabled = True
    
    # Build query
    query = {
        "email": normalized_email,
        "phone": normalized_phone,
        "name": normalized_name,
        "ip": ip,
        "username": username,
        "domain": normalized_domain,
        "mac_address": normalized_mac,
        "crypto_address": crypto_address,
        "crypto_type": crypto_type,
        "cve_id": normalized_cve,
        "software": software,
    }
    
    # Run search
    results = asyncio.run(run_search(query, config, progress_logger, cache_config, parallel))
    
    # Apply filtering and sorting
    from .utils.filtering import apply_filters_and_sorting
    results = apply_filters_and_sorting(
        results,
        filter_module=filter_module,
        filter_success=filter_success,
        sort_by=sort_by,
        sort_desc=sort_desc,
        limit=limit,
    )
    
    # Save to history
    from .utils.history import HistoryManager
    history_manager = HistoryManager(config.history)
    history_manager.add_entry(
        query=query,
        execution_time=sum(r.execution_time_ms for r in results) / 1000,
        results_count=sum(r.results_count for r in results),
        modules_run=len(results),
    )
    
    # Send notification if enabled
    from .utils.notifications import NotificationManager
    notification_manager = NotificationManager(config.notifications)
    notification_manager.send_notification(
        query=query,
        results=results,
        execution_time=sum(r.execution_time_ms for r in results) / 1000,
        success=all(r.success for r in results),
    )
    
    # Format and output results
    execution_time = sum(r.execution_time_ms for r in results) / 1000
    
    # Choose formatter based on format
    from .utils.formatters import format_results_csv, format_results_html, format_results_json, format_results_pdf
    
    if format == "html":
        output = format_results_html(query, results, execution_time, scoring_config)
    elif format == "csv":
        output = format_results_csv(query, results, execution_time, scoring_config)
    elif format == "pdf":
        output = format_results_pdf(query, results, execution_time, scoring_config)
    else:  # json (default)
        output = format_results_json(query, results, execution_time, scoring_config)
    
    if output_file:
        if format == "pdf":
            with open(output_file, "wb") as f:
                f.write(output)
        else:
            with open(output_file, "w") as f:
                f.write(output)
        print_success(console, f"Results saved to {output_file}")
    else:
        if format == "json":
            print_header(console, "Results", "Search output in JSON format")
            console.print(output)
        else:
            print_header(console, f"Results ({format.upper()})", "Search output in formatted format")
            console.print(output[:500] + "..." if len(output) > 500 else output)
    
    # Print result summary
    print_result_summary(
        console,
        total_results=sum(r.results_count for r in results),
        execution_time=execution_time,
        modules_run=len(results)
    )


@app.command()
def config_setup() -> None:
    """
    Interactive wizard for configuring API keys and settings.
    
    This command launches an interactive setup wizard that guides you through
    configuring API keys for various OSINT services. API keys are required for
    many modules to access premium data sources and avoid rate limits.
    
    **Supported Services:**
    Google Search, Bing Search, VirusTotal, Shodan, SecurityTrails, Censys,
    WhoisXML, Hunter.io, EmailRep.io, AbuseIPDB, NumVerify, Twilio, TrueCaller,
    Whitepages, Pipl, FullContact, Clearbit, Twitter, LinkedIn, Facebook,
    Instagram, Reddit, HaveIBeenPwned, BreachDirectory, and DeHashed.
    
    **Configuration:**
    API keys are stored in ~/.spectre/config.yaml. You can also edit this
    file manually or set environment variables.
    
    **Note:** Many modules work without API keys using free tiers, but
    premium data sources require authentication.
    """
    print_logo(console, small=True)
    print_header(console, "Spectre API Key Setup", "Configure API keys for premium OSINT services")
    
    config = config_manager.config
    
    # List of API keys to configure
    api_keys = [
        ("Google Search API Key", "google_search"),
        ("Google Custom Search Engine ID", "google_cx"),
        ("Bing Search API Key", "bing_search"),
        ("VirusTotal API Key", "virustotal"),
        ("Shodan API Key", "shodan"),
        ("SecurityTrails API Key", "securitytrails"),
        ("Censys API Key", "censys"),
        ("WhoisXML API Key", "whoisxml"),
        ("Hunter.io API Key", "hunter"),
        ("EmailRep.io API Key", "emailrep"),
        ("AbuseIPDB API Key", "abuseipdb"),
        ("NumVerify API Key", "numverify"),
        ("Twilio API Key", "twilio"),
        ("TrueCaller API Key", "truecaller"),
        ("Whitepages API Key", "whitepages"),
        ("Pipl API Key", "pipl"),
        ("FullContact API Key", "fullcontact"),
        ("Clearbit API Key", "clearbit"),
        ("Twitter API Key", "twitter"),
        ("LinkedIn API Key", "linkedin"),
        ("Facebook API Key", "facebook"),
        ("Instagram API Key", "instagram"),
        ("Reddit API Key", "reddit"),
        ("HaveIBeenPwned API Key", "haveibeenpwned"),
        ("BreachDirectory API Key", "breachdirectory"),
        ("DeHashed API Key", "dehashed"),
    ]
    
    for display_name, key_name in api_keys:
        current_value = getattr(config.api_keys, key_name, None)
        if current_value:
            console.print(f"[{Colors.DIM}]{display_name}: [{Colors.SUCCESS}]✓ configured[/{Colors.SUCCESS}][/{Colors.DIM}]")
        else:
            console.print(f"[{Colors.DIM}]{display_name}: [{Colors.WARNING}]✗ not configured[/{Colors.WARNING}][/{Colors.DIM}]")
    
    console.print()
    
    # Ask which keys to configure
    configure = questionary.confirm(
        "Would you like to configure API keys now?",
        default=True,
    ).ask()
    
    if not configure:
        print_warning(console, "Skipping API key configuration.")
        return
    
    # Configure each key
    for display_name, key_name in api_keys:
        should_configure = questionary.confirm(
            f"Configure {display_name}?",
            default=False,
        ).ask()
        
        if should_configure:
            api_key = questionary.password(
                f"Enter {display_name}:",
            ).ask()
            
            if api_key:
                config_manager.update_api_key(key_name, api_key)
                print_success(console, f"{display_name} configured")
    
    print_separator(console)
    print_success(console, f"Configuration saved to {config_manager.config_path}")


@app.command()
def list_modules() -> None:
    """
    Display all available OSINT modules and their status.
    
    This command lists all OSINT modules available in Spectre, including
    their descriptions and whether they are currently enabled or disabled
    in the configuration.
    
    **Module Categories:**
    - Data Breaches: Search for compromised credentials
    - DNS/Domain: Domain intelligence and DNS records
    - Email Reputation: Email security and deliverability
    - People Search: Find information about individuals
    - Phone Lookup: Identify phone number carriers
    - Search Engines: Query search engine results
    - Social Media: Find profiles across platforms
    - IP Lookup: Geolocation and threat intelligence
    - Username Search: Find usernames across platforms
    - Domain WHOIS: Domain registration information
    - SSL Certificates: Certificate transparency data
    - Cryptocurrency: Blockchain transaction history
    - MAC Address: Hardware vendor identification
    - CVE Lookup: Security vulnerability information
    - IP Reputation: Threat intelligence and blacklists
    
    **Configuration:**
    Modules can be enabled/disabled in ~/.spectre/config.yaml under the
    'modules' section.
    """
    config = config_manager.config
    
    print_header(console, "Available OSINT Modules", "OSINT data sources and their status")
    
    table = Table(title="", show_header=True, header_style=f"bold {Colors.PRIMARY}")
    table.add_column("Module", style=Colors.PRIMARY, width=20)
    table.add_column("Description", style="white", width=50)
    table.add_column("Status", width=12)
    
    modules = [
        ("search_engines", "Search engines (Google, Bing, DuckDuckGo, Yandex)", config.modules.search_engines),
        ("social_media", "Social media platforms (Twitter, LinkedIn, Facebook, Instagram, Reddit)", config.modules.social_media),
        ("data_breaches", "Data breach databases (HaveIBeenPwned, BreachDirectory, DeHashed)", config.modules.data_breaches),
        ("email_reputation", "Email reputation services (VirusTotal, AbuseIPDB, EmailRep, Hunter)", config.modules.email_reputation),
        ("dns_domain", "DNS and domain services (WhoisXML, Shodan, SecurityTrails, Censys)", config.modules.dns_domain),
        ("phone_lookup", "Phone lookup services (NumVerify, Twilio, TrueCaller)", config.modules.phone_lookup),
        ("people_search", "People search services (Whitepages, Pipl, FullContact, Clearbit)", config.modules.people_search),
        ("ip_lookup", "IP geolocation and threat intelligence", config.modules.ip_lookup),
        ("username_search", "Username search across platforms", config.modules.username_search),
        ("domain_whois", "Domain registration information", config.modules.domain_whois),
        ("ssl_cert", "SSL/TLS certificate information", config.modules.ssl_cert),
        ("crypto_address", "Cryptocurrency wallet lookup", config.modules.crypto_address),
        ("mac_address", "MAC address vendor identification", config.modules.mac_address),
        ("cve_lookup", "Security vulnerability information", config.modules.cve_lookup),
        ("ip_reputation", "IP threat intelligence and blacklists", config.modules.ip_reputation),
    ]
    
    for name, description, enabled in modules:
        status_icon = ICONS['success'] if enabled else ICONS['error']
        status_color = Colors.SUCCESS if enabled else Colors.ERROR
        status_text = f"[{status_color}]{status_icon} {'enabled' if enabled else 'disabled'}[/{status_color}]"
        table.add_row(name, description, status_text)
    
    console.print(table)


@app.command()
def cache_stats() -> None:
    """
    Display cache usage statistics and configuration.
    
    This command shows information about the result cache, including
    disk usage, number of cached entries, cache directory location,
    and configuration settings like TTL (time-to-live).
    
    **Cache Benefits:**
    - Faster results on repeated queries
    - Reduced API usage and rate limit hits
    - Lower costs for paid API services
    
    **Cache Configuration:**
    Cache settings can be configured in ~/.spectre/config.yaml
    under the 'cache' section.
    """
    from .utils.cache import CacheManager
    
    config = config_manager.config
    cache_manager = CacheManager(config.cache)
    
    stats = cache_manager.get_stats()
    
    print_header(console, "Cache Statistics", "Result cache usage and configuration")
    
    table = Table(title="", show_header=True, header_style=f"bold {Colors.PRIMARY}")
    table.add_column("Metric", style=Colors.PRIMARY, width=20)
    table.add_column("Value", style="white")
    
    table.add_row("Cache Directory", stats["cache_dir"])
    table.add_row("Size (MB)", f"{stats['size_mb']:.2f}")
    table.add_row("Entry Count", str(stats["entry_count"]))
    table.add_row("Enabled", f"{ICONS['success']} Yes" if stats["enabled"] else f"{ICONS['error']} No")
    table.add_row("TTL (hours)", str(stats["ttl_hours"]))
    
    console.print(table)
    cache_manager.close()


@app.command()
def clear_cache(
    module: Optional[str] = typer.Option(None, "--module", "-m", help="Clear cache only for the specified module (e.g., 'data_breaches', 'search_engines')"),
) -> None:
    """
    Clear cached search results to free disk space or force fresh queries.
    
    This command removes cached results from the cache database. You can
    clear all cache entries or target a specific module.
    
    **Use Cases:**
    - Force fresh API calls to get the most current data
    - Free up disk space when cache grows too large
    - Clear stale or outdated cached results
    
    **Options:**
    Without --module: Clears all cached results from all modules
    With --module: Clears only cached results for the specified module
    
    **Note:** After clearing cache, subsequent searches will be slower
    as they need to query APIs again, but results will be up-to-date.
    """
    from .utils.cache import CacheManager
    
    config = config_manager.config
    cache_manager = CacheManager(config.cache)
    
    if module:
        cache_manager.clear_module(module)
        print_success(console, f"Cache cleared for module: {module}")
    else:
        cache_manager.clear()
        print_success(console, "All cache cleared")
    
    cache_manager.close()


@app.command()
def history_list(
    limit: int = typer.Option(20, "--limit", "-l", help="Maximum number of history entries to display (default: 20)"),
) -> None:
    """
    Display search history with query details and statistics.
    
    This command shows recent searches performed with Spectre, including
    the query parameters, execution time, number of results, and timestamp.
    
    **History Features:**
    - Track all searches for audit purposes
    - Review past investigation results
    - Analyze search patterns and performance
    
    **Configuration:**
    History settings can be configured in ~/.spectre/config.yaml
    under the 'history' section, including max entries and storage location.
    
    **Privacy Note:**
    Search history may contain sensitive information. Clear it regularly
    if working with sensitive data or use clear-history command.
    """
    from .utils.history import HistoryManager
    
    config = config_manager.config
    history_manager = HistoryManager(config.history)
    
    entries = history_manager.get_entries(limit)
    
    if not entries:
        print_warning(console, "No search history found")
        return
    
    print_header(console, "Search History", f"Showing last {limit} entries")
    
    table = Table(title="", show_header=True, header_style=f"bold {Colors.PRIMARY}")
    table.add_column("ID", style=Colors.PRIMARY, width=6)
    table.add_column("Timestamp", style="white", width=20)
    table.add_column("Query", style="white", width=40)
    table.add_column("Time (s)", style=Colors.SUCCESS, width=10)
    table.add_column("Results", style=Colors.SUCCESS, width=8)
    
    for entry in entries:
        query_str = ", ".join([f"{k}={v}" for k, v in entry.query.items() if v])
        table.add_row(
            str(entry.id),
            entry.timestamp[:19],  # Truncate microseconds
            query_str[:38] + "..." if len(query_str) > 38 else query_str,
            f"{entry.execution_time:.2f}",
            str(entry.results_count),
        )
    
    console.print(table)


@app.command()
def history_show(
    entry_id: int = typer.Argument(..., help="Unique identifier of the history entry to display"),
) -> None:
    """
    Display detailed information about a specific search history entry.
    
    This command shows complete details of a past search, including all
    query parameters, results, execution time, and timestamps. Use this
    to review past investigations or re-run similar searches.
    
    **Finding Entry IDs:**
    Use 'spectre history-list' to see all history entries with their IDs.
    
    **Usage:**
    spectre history-show 42
    """
    from .utils.history import HistoryManager
    
    config = config_manager.config
    history_manager = HistoryManager(config.history)
    
    entry = history_manager.get_entry(entry_id)
    
    if not entry:
        print_error(console, f"History entry {entry_id} not found")
        raise typer.Exit(1)
    
    print_header(console, f"History Entry #{entry.id}", "Detailed search information")
    console.print(f"[{Colors.DIM}]Timestamp:[/{Colors.DIM}] {entry.timestamp}")
    console.print(f"[{Colors.DIM}]Execution Time:[/{Colors.DIM}] {entry.execution_time}s")
    console.print(f"[{Colors.DIM}]Results Count:[/{Colors.DIM}] {entry.results_count}")
    console.print(f"[{Colors.DIM}]Modules Run:[/{Colors.DIM}] {entry.modules_run}")
    console.print()
    print_header(console, "Query Parameters")
    for key, value in entry.query.items():
        if value:
            console.print(f"  [{Colors.PRIMARY}]{key}:[/{Colors.PRIMARY}] {value}")


@app.command()
def history_clear() -> None:
    """
    Delete all search history entries.
    
    This command permanently removes all search history from the database.
    This action cannot be undone.
    
    **Privacy:**
    Use this command to protect privacy when working with sensitive data
    or to clean up old search records.
    
    **Warning:**
    This action is irreversible. All history will be permanently deleted.
    """
    from .utils.history import HistoryManager
    
    config = config_manager.config
    history_manager = HistoryManager(config.history)
    
    history_manager.clear()
    print_success(console, "Search history cleared")


@app.command()
def history_stats() -> None:
    """
    Display aggregate statistics about search history.
    
    This command shows summary statistics including total number of searches,
    average execution time, average results per search, and configuration details.
    
    **Statistics Include:**
    - Total number of history entries
    - Maximum entries allowed
    - Average execution time per search
    - Average number of results per search
    - History file location
    """
    from .utils.history import HistoryManager
    
    config = config_manager.config
    history_manager = HistoryManager(config.history)
    
    stats = history_manager.get_stats()
    
    print_header(console, "History Statistics", "Aggregate search history metrics")
    
    table = Table(title="", show_header=True, header_style=f"bold {Colors.PRIMARY}")
    table.add_column("Metric", style=Colors.PRIMARY, width=25)
    table.add_column("Value", style="white")
    
    table.add_row("History File", stats["history_file"])
    table.add_row("Total Entries", str(stats["total_entries"]))
    table.add_row("Max Entries", str(stats["max_entries"]))
    table.add_row("Avg Execution Time (s)", f"{stats['avg_execution_time']:.2f}")
    table.add_row("Avg Results Count", f"{stats['avg_results_count']:.1f}")
    table.add_row("Enabled", f"{ICONS['success']} Yes" if stats["enabled"] else f"{ICONS['error']} No")
    
    console.print(table)


@app.command()
def api(
    host: str = typer.Option("0.0.0.0", "--host", "-h", help="Host to bind to"),
    port: int = typer.Option(8000, "--port", "-p", help="Port to bind to"),
) -> None:
    """
    Start the Spectre API server.

    Provides REST API endpoints for OSINT searches, history, cache, and configuration.

    **Examples:**
    - Start API server: spectre api
    - Start on custom port: spectre api --port 8080
    - Start on specific host: spectre api --host 127.0.0.1

    **Access the Web UI:**
    Open http://localhost:8000 in your browser after starting the server.

    **API Endpoints:**
    - POST /api/v1/search - Perform OSINT search
    - GET /api/v1/history - Get search history
    - GET /api/v1/cache/stats - Get cache statistics
    - DELETE /api/v1/cache - Clear cache
    - GET /api/v1/config - Get configuration
    """
    from .api import run_api

    console.print(f"[bold green]Starting Spectre API server on {host}:{port}[/bold green]")
    console.print(f"[cyan]API documentation available at http://{host}:{port}/docs[/cyan]\n")

    run_api(host=host, port=port)


async def run_search(
    query: dict,
    config: SpectreConfig,
    progress_logger: ProgressLogger,
    cache_config: Optional[CacheConfig] = None,
    parallel: bool = True,
) -> list:
    """
    Run OSINT search across all enabled modules.
    
    Args:
        query: Query parameters
        config: Spectre configuration
        progress_logger: Progress logger instance
        cache_config: Optional cache configuration
        parallel: Whether to run modules in parallel
        
    Returns:
        List of module results
    """
    from .utils.cache import CacheManager
    from .config import CacheConfig
    
    # Initialize cache manager
    if cache_config is None:
        cache_config = config.cache if hasattr(config, 'cache') else CacheConfig()
    cache_manager = CacheManager(cache_config)
    
    # Get enabled modules
    enabled_modules = get_enabled_modules(config)
    
    if parallel and len(enabled_modules) > 1:
        results = await _run_parallel_modules(query, enabled_modules, cache_manager, progress_logger)
    else:
        results = await _run_sequential_modules(query, enabled_modules, cache_manager, progress_logger)
    
    cache_manager.close()
    progress_logger.search_complete(sum(r.execution_time_ms for r in results) / 1000)
    
    return results


async def _run_sequential_modules(query, modules, cache_manager, progress_logger):
    """Run modules sequentially."""
    results = []
    
    for module in modules:
        progress_logger.module_start(module.name)
        
        # Check cache first
        cached_result = cache_manager.get(query, module.name)
        if cached_result:
            progress_logger.module_complete(module.name)
            results.append(ModuleResult(
                module_name=module.name,
                success=True,
                data=cached_result,
                results_count=len(cached_result) if isinstance(cached_result, list) else 1,
                execution_time_ms=0.0,
            ))
            continue
        
        # Run module search
        try:
            result = await module.search(query)
            results.append(result)
            
            # Cache the result
            if result.success and result.data:
                cache_manager.set(query, module.name, result.data)
            
            progress_logger.module_complete(module.name)
        except Exception as e:
            results.append(ModuleResult(
                module_name=module.name,
                success=False,
                error=str(e),
                results_count=0,
                execution_time_ms=0.0,
            ))
            progress_logger.module_error(module.name, str(e))
    
    return results


async def _run_parallel_modules(query, modules, cache_manager, progress_logger):
    """Run modules in parallel for better performance."""
    import asyncio
    
    async def run_single_module(module):
        progress_logger.module_start(module.name)
        
        # Check cache first
        cached_result = cache_manager.get(query, module.name)
        if cached_result:
            progress_logger.module_complete(module.name)
            return ModuleResult(
                module_name=module.name,
                success=True,
                data=cached_result,
                results_count=len(cached_result) if isinstance(cached_result, list) else 1,
                execution_time_ms=0.0,
            )
        
        # Run module search
        try:
            result = await module.search(query)
            
            # Cache the result
            if result.success and result.data:
                cache_manager.set(query, module.name, result.data)
            
            progress_logger.module_complete(module.name)
            return result
        except Exception as e:
            progress_logger.module_error(module.name, str(e))
            return ModuleResult(
                module_name=module.name,
                success=False,
                error=str(e),
                results_count=0,
                execution_time_ms=0.0,
            )
    
    # Run all modules in parallel
    results = await asyncio.gather(*[run_single_module(module) for module in modules])
    
    return results


def run_batch_search(
    batch_file: str,
    batch_format: str,
    output_dir: Optional[str],
    output_format: str,
    output_file: Optional[str],
    verbose: bool,
    no_scoring: bool,
    min_score: Optional[int],
    no_deduplication: bool,
    no_cache: bool,
    proxy: Optional[str],
    tor: bool,
) -> None:
    """
    Run batch search from file.
    
    Args:
        batch_file: Path to batch file
        batch_format: Format of batch file (csv or json)
        output_dir: Output directory for results
        output_format: Output format for results
        output_file: Single output file (optional)
        verbose: Verbose output
        no_scoring: Disable scoring
        min_score: Minimum score threshold
        no_deduplication: Disable deduplication
        no_cache: Disable caching
    """
    import csv
    import json
    from pathlib import Path
    
    # Load configuration
    config = config_manager.config
    
    # Override scoring config
    scoring_config = config.scoring
    if no_scoring:
        scoring_config.enabled = False
    if min_score is not None:
        scoring_config.min_score_threshold = min_score
    if no_deduplication:
        scoring_config.enable_deduplication = False
    
    # Override cache config
    cache_config = config.cache
    if no_cache:
        cache_config.enabled = False
    
    # Override proxy config with CLI flags
    proxy_config = config.proxy
    if proxy:
        proxy_config.enabled = True
        if proxy.startswith("socks5://"):
            proxy_config.socks5_proxy = proxy
        elif proxy.startswith("https://"):
            proxy_config.https_proxy = proxy
        else:
            proxy_config.http_proxy = proxy
    if tor:
        proxy_config.enabled = True
        proxy_config.tor_enabled = True
    
    # Load queries from file
    queries = []
    batch_path = Path(batch_file)
    
    if not batch_path.exists():
        console.print(f"[red]Error: Batch file not found: {batch_file}[/red]")
        raise typer.Exit(1)
    
    if batch_format == "csv":
        with open(batch_path, "r") as f:
            reader = csv.DictReader(f)
            for row in reader:
                queries.append({
                    "email": row.get("email") or None,
                    "phone": row.get("phone") or None,
                    "name": row.get("name") or None,
                })
    elif batch_format == "json":
        with open(batch_path, "r") as f:
            data = json.load(f)
            if isinstance(data, list):
                queries = data
            elif isinstance(data, dict) and "queries" in data:
                queries = data["queries"]
    
    if not queries:
        console.print("[red]Error: No queries found in batch file[/red]")
        raise typer.Exit(1)
    
    console.print(f"[bold]Processing {len(queries)} queries from {batch_file}[/bold]\n")
    
    # Setup output directory
    if output_dir:
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
    else:
        output_path = Path.cwd()
    
    # Process each query
    results_summary = []
    from .utils.formatters import format_results_csv, format_results_html, format_results_json
    
    for i, query in enumerate(queries, 1):
        # Validate query
        validation = validate_all_inputs(query.get("email"), query.get("phone"), query.get("name"))
        
        if not validation["overall"]["valid"]:
            console.print(f"[yellow]Skipping query {i}: {validation['overall']['error']}[/yellow]")
            continue
        
        # Normalize inputs
        normalized_query = {
            "email": validation["email"]["normalized"],
            "phone": validation["phone"]["normalized"],
            "name": validation["name"]["normalized"],
        }
        
        console.print(f"[cyan]Processing query {i}/{len(queries)}: {normalized_query}[/cyan]")
        
        # Run search
        logger = setup_logging(verbose)
        progress_logger = ProgressLogger(logger, console)
        
        try:
            results = asyncio.run(run_search(normalized_query, config, progress_logger, cache_config))
            
            # Save to history
            from .utils.history import HistoryManager
            history_manager = HistoryManager(config.history)
            history_manager.add_entry(
                query=normalized_query,
                execution_time=sum(r.execution_time_ms for r in results) / 1000,
                results_count=sum(r.results_count for r in results),
                modules_run=len(results),
            )
            
            # Format results
            execution_time = sum(r.execution_time_ms for r in results) / 1000
            
            if output_format == "html":
                output = format_results_html(normalized_query, results, execution_time, scoring_config)
            elif output_format == "csv":
                output = format_results_csv(normalized_query, results, execution_time, scoring_config)
            else:
                output = format_results_json(normalized_query, results, execution_time, scoring_config)
            
            # Save to file
            query_id = f"query_{i}"
            ext = output_format
            output_filename = output_path / f"{query_id}.{ext}"
            
            with open(output_filename, "w") as f:
                f.write(output)
            
            results_summary.append({
                "query": normalized_query,
                "status": "success",
                "results_count": sum(r.results_count for r in results),
                "execution_time": execution_time,
                "output_file": str(output_filename),
            })
            
            console.print(f"[green]✓ Query {i} completed: {output_filename}[/green]\n")
            
        except Exception as e:
            console.print(f"[red]✗ Query {i} failed: {str(e)}[/red]\n")
            results_summary.append({
                "query": normalized_query,
                "status": "failed",
                "error": str(e),
            })
    
    # Print summary
    console.print("[bold]Batch Processing Summary[/bold]")
    console.print(f"Total queries: {len(queries)}")
    console.print(f"Successful: {sum(1 for r in results_summary if r['status'] == 'success')}")
    console.print(f"Failed: {sum(1 for r in results_summary if r['status'] == 'failed')}")
    
    # Save summary if output file specified
    if output_file:
        with open(output_file, "w") as f:
            json.dump(results_summary, f, indent=2)
        console.print(f"\n[green]Summary saved to {output_file}[/green]")


def main() -> None:
    """Main entry point."""
    app()


if __name__ == "__main__":
    main()
