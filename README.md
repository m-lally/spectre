# Spectre - OSINT CLI Tool

A production-ready command-line tool for deep OSINT (Open Source Intelligence) analysis and data gathering. Spectre aggregates intelligence from multiple sources to provide comprehensive insights on email addresses, phone numbers, names, IP addresses, domains, usernames, MAC addresses, cryptocurrency addresses, and security vulnerabilities.

## Features

- **Multi-source OSINT**: Search across 35+ OSINT databases and services
- **Flexible Input**: Search by email, phone number, name, IP, username, domain, MAC address, crypto address, CVE ID, or software
- **Comprehensive Modules**:
  - Search Engines (Google, Bing, DuckDuckGo, Yandex)
  - Social Media (Twitter, LinkedIn, Facebook, Instagram, Reddit, GitHub, TikTok, Pinterest, YouTube, Discord, Telegram, Snapchat, Twitch, Medium, Dev.to)
  - Data Breaches (HaveIBeenPwned, BreachDirectory, DeHashed, Intelligence X, Leak-Lookup, Scattered Secrets)
  - Email Reputation (VirusTotal, EmailRep, Hunter, Reacher, NeverBounce, ZeroBounce)
  - DNS/Domain (WhoisXML, Shodan, SecurityTrails, Censys)
  - Phone Lookup (NumVerify, Twilio, TrueCaller)
  - People Search (Whitepages, Pipl, FullContact, Clearbit)
  - Domain WHOIS (WHOIS XML API, RDAP)
  - SSL Certificates (Certificate transparency data)
  - Certificate Transparency (crt.sh, Censys, CertSpotter, Facebook CT)
  - Dark Web Intelligence (Intelligence X dark web, credential leaks, paste monitoring, threat intel)
  - Cryptocurrency (Bitcoin, Ethereum blockchain lookup)
  - MAC Address (Hardware vendor identification)
  - CVE Lookup (NIST NVD vulnerability database)
  - IP Reputation (VirusTotal, AbuseIPDB threat intelligence)
- **Multiple Output Formats**: JSON, HTML, CSV, PDF
- **Result Scoring**: Automatic relevance scoring and prioritization
- **Deduplication**: Smart duplicate removal across modules
- **Caching**: Intelligent caching for faster repeated searches
- **Batch Processing**: Process multiple queries from CSV or JSON files
- **Search Templates**: Save and reuse common search configurations
- **Search History**: Track and review past searches
- **Tor/Proxy Support**: Anonymous searching via Tor or custom proxies
- **REST API**: Built-in FastAPI server for programmatic access
- **Web UI**: Interactive web interface for browser-based searches
- **Real-time Progress**: Live updates during searches
- **Global CLI**: Works globally via symbolic link

## Installation

### Prerequisites

- Python 3.9 or higher (3.11+ recommended)
- pip (comes with Python)
- Git (for cloning from source)

### Platform-Specific Installation

#### Installation Modes

**Global Installation (System-wide):**
- Installs to system Python directory
- Requires admin/sudo privileges
- Available to all users on the system
- Not recommended for development

**User Installation (Current user only):**
- Installs to user home directory (`~/.local/` on Unix, `%APPDATA%` on Windows)
- No admin privileges required
- Available only to the current user
- Recommended for personal use

**Virtual Environment (Isolated):**
- Installs to a dedicated Python environment
- No admin privileges required
- Isolated from system Python
- Recommended for development and testing

#### macOS

**Option 1: User installation (recommended)**
```bash
cd /path/to/spectre
pip install --user -e .
```
The `spectre` command will be available to your user account only.

**Option 2: Using setup script (development)**
```bash
cd /path/to/spectre
./setup.sh
```
This uses the default pip behavior (usually user installation).

**Option 3: Global installation (requires sudo)**
```bash
cd /path/to/spectre
sudo pip install -e .
```
The `spectre` command will be available system-wide to all users.

**Option 4: Virtual environment (isolated development)**
```bash
cd /path/to/spectre
python3 -m venv venv
source venv/bin/activate
pip install -e .
```
The `spectre` command is available only when the virtual environment is active.

#### Linux (Ubuntu/Debian)

**Option 1: User installation (recommended)**
```bash
cd /path/to/spectre
pip install --user -e .
```
The `spectre` command will be available to your user account only.

**Option 2: Using setup script (development)**
```bash
cd /path/to/spectre
chmod +x setup.sh
./setup.sh
```
This uses the default pip behavior (usually user installation).

**Option 3: Global installation (requires sudo)**
```bash
cd /path/to/spectre
sudo pip install -e .
```
The `spectre` command will be available system-wide to all users.

**Option 4: Virtual environment (isolated development)**
```bash
cd /path/to/spectre
python3 -m venv venv
source venv/bin/activate
pip install -e .
```
The `spectre` command is available only when the virtual environment is active.

**Note:** On some Linux distributions, you may need to use `pip3` instead of `pip`:
```bash
pip3 install --user -e .
```

#### Windows

**Option 1: User installation (recommended)**
```cmd
cd C:\path\to\spectre
pip install --user -e .
```
The `spectre` command will be available to your user account only.

**Option 2: Using setup script (development)**
```cmd
cd C:\path\to\spectre
setup.bat
```
This uses the default pip behavior (usually user installation).

**Option 3: Global installation (requires Administrator)**
```cmd
cd C:\path\to\spectre
# Run Command Prompt as Administrator
pip install -e .
```
The `spectre` command will be available system-wide to all users.

**Option 4: Virtual environment (isolated development)**
```cmd
cd C:\path\to\spectre
python -m venv venv
venv\Scripts\activate
pip install -e .
```
The `spectre` command is available only when the virtual environment is active.

**Option 5: Using PowerShell**
```powershell
cd C:\path\to\spectre
pip install --user -e .
```

**Note:** On Windows, you may need to restart your terminal or add Python Scripts to your PATH if the command is not found immediately.

#### Installing from PyPI (Production)

For production use, you can install directly from PyPI (when published):

**User installation (recommended):**
```bash
pip install --user spectre-osint
```

**Global installation:**
```bash
pip install spectre-osint
```

This works on all platforms (macOS, Linux, Windows).

### Installation Troubleshooting

#### Command not found after installation

**macOS/Linux:**
```bash
# Check if pip installed to user directory
which spectre
# If not found, check Python user bin directory
python3 -m site --user-base
# Add the user bin directory to your PATH
export PATH="$HOME/.local/bin:$PATH"
# Add to ~/.bashrc or ~/.zshrc for persistence
echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
```

**Windows:**
```cmd
# Check if Python Scripts is in PATH
where spectre
# If not found, find Python Scripts directory
python -m site --user-base
# Add the Scripts directory to your PATH
# Example: C:\Users\YourName\AppData\Roaming\Python\Python39\Scripts
# Add via System Properties > Environment Variables > Path
```

#### Permission errors during installation

**macOS/Linux:**
```bash
# Use user installation to avoid sudo
pip install --user -e .
# Or use a virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

**Windows:**
```cmd
# Run Command Prompt as Administrator
# Or use user installation
pip install --user -e .
# Or use a virtual environment
python -m venv venv
venv\Scripts\activate
pip install -e .
```

#### Python version issues

```bash
# Check Python version
python --version
# Should be 3.9 or higher

# Install correct Python version
# macOS: brew install python@3.11
# Ubuntu: sudo apt install python3.11
# Windows: Download from python.org
```

#### pip not found

**macOS/Linux:**
```bash
# Install pip
python3 -m ensurepip --upgrade
# Or use system package manager
# Ubuntu/Debian: sudo apt install python3-pip
# macOS: brew install python
```

**Windows:**
```cmd
# Reinstall Python and ensure "Add Python to PATH" is checked during installation
# Or use python -m pip
python -m pip install -e .
```

#### Virtual environment issues

```bash
# Create and activate virtual environment
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
venv\Scripts\activate     # Windows

# Install in virtual environment
pip install -e .

# Deactivate when done
deactivate
```

## Configuration

### Initial Setup

Run the configuration wizard to set up API keys:

```bash
spectre config-setup
```

This will guide you through configuring API keys for various OSINT services.

### Manual Configuration

API keys are stored in `~/.spectre/config.yaml`. You can also manually edit this file.

See `config/config.yaml.example` for the full configuration template.

### Configuration Options

The configuration file supports:
- **API Keys**: Credentials for each OSINT service
- **Module Settings**: Enable/disable individual modules
- **Output Settings**: Default output format and file paths
- **Scoring Settings**: Configure result scoring thresholds and weights
- **Cache Settings**: Cache location, TTL, and size limits
- **History Settings**: History file location and max entries
- **Proxy Settings**: Default proxy configuration
- **Notification Settings**: Webhook and notification configurations

## Usage

### Basic Search

Search by email:
```bash
spectre search --email user@example.com
```

Search by phone:
```bash
spectre search --phone "+1234567890"
```

Search by name:
```bash
spectre search --name "John Doe"
```

Search by IP address:
```bash
spectre search --ip "8.8.8.8"
```

Search by domain:
```bash
spectre search --domain "example.com"
```

Search by username:
```bash
spectre search --username "johndoe"
```

Search by MAC address:
```bash
spectre search --mac "00:1A:2B:3C:4D:5E"
```

Search by cryptocurrency address:
```bash
spectre search --crypto "1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa" --crypto-type btc
```

Search by CVE ID:
```bash
spectre search --cve "CVE-2023-23397"
```

Search by software name:
```bash
spectre search --software "Apache Tomcat"
```

### Combined Search

Use multiple identifiers for cross-referencing:
```bash
spectre search --email user@example.com --name "John Doe" --phone "+1234567890"
```

### Output Formats

Save results as JSON (default):
```bash
spectre search --email user@example.com --output results.json
```

Save results as HTML:
```bash
spectre search --email user@example.com --format html --output results.html
```

Save results as CSV:
```bash
spectre search --email user@example.com --format csv --output results.csv
```

Save results as PDF:
```bash
spectre search --email user@example.com --format pdf --output results.pdf
```

### Advanced Features

#### Result Scoring

Enable automatic result scoring (default):
```bash
spectre search --email user@example.com
```

Disable scoring:
```bash
spectre search --email user@example.com --no-scoring
```

Set minimum score threshold:
```bash
spectre search --email user@example.com --min-score 70
```

#### Deduplication

Enable deduplication (default):
```bash
spectre search --email user@example.com
```

Disable deduplication:
```bash
spectre search --email user@example.com --no-deduplication
```

#### Caching

Use cache for faster results (default):
```bash
spectre search --email user@example.com
```

Disable cache for fresh data:
```bash
spectre search --email user@example.com --no-cache
```

#### Filtering Results

Filter by module:
```bash
spectre search --email user@example.com --filter-module data_breaches
```

Filter by success status:
```bash
spectre search --email user@example.com --filter-success true
```

#### Sorting Results

Sort by score:
```bash
spectre search --email user@example.com --sort-by score
```

Sort by execution time:
```bash
spectre search --email user@example.com --sort-by time
```

Sort in descending order:
```bash
spectre search --email user@example.com --sort-by score --sort-desc
```

#### Limit Results

Limit number of results:
```bash
spectre search --email user@example.com --limit 50
```

#### Batch Processing

Process multiple queries from CSV file:
```bash
spectre search --batch queries.csv
```

Process multiple queries from JSON file:
```bash
spectre search --batch queries.json --batch-format json
```

Specify output directory for batch results:
```bash
spectre search --batch queries.csv --batch-output-dir ./results
```

#### Search Templates

List available templates:
```bash
spectre template --list
```

View template details:
```bash
spectre template phishing_investigation
```

Use a template:
```bash
spectre search --template phishing_investigation
```

#### Anonymous Searching

Use Tor for anonymous searches:
```bash
spectre search --email user@example.com --tor
```

Use custom proxy:
```bash
spectre search --email user@example.com --proxy http://proxy.example.com:8080
```

### History Management

List search history:
```bash
spectre history-list
```

List history with limit:
```bash
spectre history-list --limit 50
```

View specific history entry:
```bash
spectre history-show 42
```

Clear all history:
```bash
spectre history-clear
```

View history statistics:
```bash
spectre history-stats
```

### Cache Management

View cache statistics:
```bash
spectre cache-stats
```

Clear all cache:
```bash
spectre clear-cache
```

Clear cache for specific module:
```bash
spectre clear-cache --module data_breaches
```

### Module Management

List all available modules:
```bash
spectre list-modules
```

### REST API

Start the API server:
```bash
spectre api
```

Start API on custom port:
```bash
spectre api --port 8080
```

Access web UI:
```
Open http://localhost:8000 in your browser
```

API endpoints:
- `POST /api/v1/search` - Perform OSINT search
- `GET /api/v1/history` - Get search history
- `GET /api/v1/cache/stats` - Get cache statistics
- `DELETE /api/v1/cache` - Clear cache
- `GET /api/v1/config` - Get configuration

## API Keys

Many OSINT services require API keys. Here's where to get them:

### Search Engines
- **Google Custom Search**: https://developers.google.com/custom-search/v1/overview
- **Bing Search**: https://www.microsoft.com/en-us/bing/apis/bing-web-search-api

### Social Media
- **Twitter/X**: https://developer.twitter.com/
- **LinkedIn**: https://developer.linkedin.com/
- **Facebook**: https://developers.facebook.com/
- **Reddit**: https://www.reddit.com/dev/api/

### Data Breaches
- **HaveIBeenPwned**: https://haveibeenpwned.com/API/Key
- **BreachDirectory**: https://breachdirectory.org/
- **DeHashed**: https://dehashed.com/
- **Intelligence X**: https://intelx.io/
- **Leak-Lookup**: https://leak-lookup.com/
- **Scattered Secrets**: https://scatteredsecrets.com/

### Email Reputation
- **VirusTotal**: https://www.virustotal.com/
- **EmailRep**: https://emailrep.io/ (free tier available)
- **Hunter.io**: https://hunter.io/
- **Reacher.email**: https://reacher.email/ (free tier available)
- **NeverBounce**: https://neverbounce.com/
- **ZeroBounce**: https://www.zerobounce.net/

### DNS/Domain
- **WhoisXML**: https://www.whoisxmlapi.com/
- **Shodan**: https://developer.shodan.io/
- **SecurityTrails**: https://securitytrails.com/
- **Censys**: https://censys.io/

### Phone Lookup
- **NumVerify**: https://numverify.com/
- **Twilio**: https://www.twilio.com/
- **TrueCaller**: https://developer.truecaller.com/

### People Search
- **Whitepages**: https://developer.whitepages.com/
- **Pipl**: https://pipl.com/
- **FullContact**: https://www.fullcontact.com/
- **Clearbit**: https://clearbit.com/

### Dark Web Intelligence
- **Intelligence X**: https://intelx.io/ (dark web search)
- **ThreatCrowd**: https://www.threatcrowd.org/ (free threat intel)

### Certificate Transparency
- **crt.sh**: https://crt.sh/ (free, no API key required)
- **Censys**: https://censys.io/ (requires API ID and Secret)
- **CertSpotter**: https://sslmate.com/certspotter/ (free tier available)

## Output Format

Results are returned in JSON format by default with the following structure:

```json
{
  "query": {
    "email": "user@example.com",
    "phone": "+1234567890",
    "name": "John Doe"
  },
  "timestamp": "2024-04-28T00:00:00Z",
  "results": {
    "search_engines": {
      "success": true,
      "results_count": 15,
      "execution_time_ms": 1234.56,
      "data": { ... }
    },
    "social_media": { ... },
    "data_breaches": { ... }
  },
  "summary": {
    "total_modules_run": 7,
    "modules_with_results": 5,
    "execution_time_seconds": 12.5
  },
  "scored_results": {
    "high_priority": [...],
    "medium_priority": [...],
    "low_priority": [...]
  },
  "deduplication_summary": {
    "total_raw_results": 100,
    "unique_results": 75,
    "duplicates_removed": 25,
    "deduplication_rate": "25%"
  }
}
```

## Use Cases

### Security Investigations
Investigate suspicious email addresses or domains:
```bash
spectre search --email suspicious@malicious.com --domain suspicious-site.com
```

### Threat Intelligence
Analyze IP addresses for threat intelligence:
```bash
spectre search --ip 192.168.1.1 --format html --output threat-report.html
```

### Vulnerability Research
Look up CVEs and software vulnerabilities:
```bash
spectre search --cve CVE-2023-23397 --software "Microsoft Exchange"
```

### Digital Forensics
Investigate cryptocurrency transactions:
```bash
spectre search --crypto 1A1zP1eP5QGefi2DMPTfTL5SLmv7DivfNa --crypto-type btc
```

### Background Checks
Perform comprehensive background checks:
```bash
spectre search --email target@example.com --name "John Doe" --phone "+1234567890"
```

## Troubleshooting

### Common Issues

**Module returns no results:**
- Check if the module is enabled in config.yaml
- Verify API keys are configured correctly
- Some modules require specific input types (e.g., domains for WHOIS)

**Slow performance:**
- Use cache to speed up repeated searches
- Reduce the number of enabled modules
- Use parallel execution (enabled by default)

**API rate limits:**
- Configure API keys to increase rate limits
- Use cache to avoid repeated API calls
- Add delays between requests in configuration

**Tor connection fails:**
- Ensure Tor service is running on localhost:9050
- Check firewall settings
- Use alternative proxy configuration

## Development

### Install Development Dependencies

```bash
pip install -e ".[dev]"
```

### Run Tests

```bash
pytest
```

### Run Tests with Coverage

```bash
pytest --cov=spectre --cov-report=html
```

### Code Formatting

```bash
black src/spectre
ruff check src/spectre
```

### Type Checking

```bash
mypy src/spectre
```

## Architecture

```
spectre/
├── src/spectre/
│   ├── cli.py              # Main CLI entry point with all commands
│   ├── api.py              # FastAPI REST API server
│   ├── config.py           # Configuration management with Pydantic models
│   ├── logger.py           # Logging setup and configuration
│   ├── validators.py       # Input validation for all identifier types
│   ├── modules/            # OSINT modules
│   │   ├── base.py         # Base module class and ModuleResult
│   │   ├── search_engines.py
│   │   ├── social_media.py
│   │   ├── data_breaches.py
│   │   ├── email_reputation.py
│   │   ├── dns_domain.py
│   │   ├── phone_lookup.py
│   │   ├── people_search.py
│   │   ├── domain_whois.py
│   │   ├── ssl_cert.py
│   │   ├── crypto_address.py
│   │   ├── mac_address.py
│   │   ├── cve_lookup.py
│   │   └── ip_reputation.py
│   └── utils/
│       ├── formatters.py    # JSON, HTML, CSV, PDF output formatting
│       ├── scoring.py       # Result scoring and deduplication
│       ├── cache.py         # Result caching with SQLite
│       ├── history.py       # Search history management
│       ├── notifications.py # Webhook and notification support
│       ├── proxy.py         # Proxy and Tor support
│       ├── templates.py     # Search template management
│       └── filtering.py     # Result filtering and sorting
├── tests/                  # Test suite
├── config/                 # Configuration templates
├── web/                    # Web UI static files
└── setup.sh               # Installation script
```

## License

MIT License

## Disclaimer

This tool is for educational and authorized security research purposes only. Users are responsible for ensuring compliance with applicable laws and regulations. The authors are not responsible for misuse of this tool.

## Contributing

Contributions are welcome! Please submit pull requests or open issues for bugs and feature requests.
