#!/usr/bin/env python3
"""
IOC (Indicators of Compromise) Extractor for JavaScript code.
Extracts URLs, IP addresses, domains, file paths, and other indicators.

Usage:
    python extract_iocs.py <input_file> [options]
"""

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Dict, List, Set
from dataclasses import dataclass, field, asdict

# Add module path
sys.path.insert(0, str(Path(__file__).parent))

try:
    from js_deobfuscator.core.parser import HTMLJSParser
except ImportError:
    HTMLJSParser = None


@dataclass
class IOCResult:
    """Container for extracted IOCs."""
    urls: Set[str] = field(default_factory=set)
    domains: Set[str] = field(default_factory=set)
    ip_addresses: Set[str] = field(default_factory=set)
    file_paths: Set[str] = field(default_factory=set)
    email_addresses: Set[str] = field(default_factory=set)
    registry_keys: Set[str] = field(default_factory=set)
    crypto_wallets: Set[str] = field(default_factory=set)
    base64_strings: Set[str] = field(default_factory=set)
    hex_strings: Set[str] = field(default_factory=set)
    suspicious_functions: Set[str] = field(default_factory=set)

    def to_dict(self) -> Dict:
        """Convert to dictionary with lists instead of sets."""
        return {
            'urls': sorted(self.urls),
            'domains': sorted(self.domains),
            'ip_addresses': sorted(self.ip_addresses),
            'file_paths': sorted(self.file_paths),
            'email_addresses': sorted(self.email_addresses),
            'registry_keys': sorted(self.registry_keys),
            'crypto_wallets': sorted(self.crypto_wallets),
            'base64_strings': sorted(self.base64_strings),
            'hex_strings': sorted(self.hex_strings),
            'suspicious_functions': sorted(self.suspicious_functions)
        }

    def has_iocs(self) -> bool:
        """Check if any IOCs were found."""
        return any([
            self.urls, self.domains, self.ip_addresses, self.file_paths,
            self.email_addresses, self.registry_keys, self.crypto_wallets,
            self.base64_strings, self.hex_strings, self.suspicious_functions
        ])


class IOCExtractor:
    """Extract Indicators of Compromise from JavaScript code."""

    # URL pattern
    URL_PATTERN = re.compile(
        r'https?://[^\s<>"\'`\)\]\}]+',
        re.IGNORECASE
    )

    # Domain pattern (more permissive)
    DOMAIN_PATTERN = re.compile(
        r'\b(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+(?:com|net|org|io|info|biz|co|ru|cn|tk|ml|ga|cf|gq|xyz|top|work|click|link|online|site|tech|pro|pw|cc|ws|su|name|me|tv|in|de|uk|fr|it|es|nl|au|br|jp|kr|eu)\b',
        re.IGNORECASE
    )

    # IPv4 pattern
    IPV4_PATTERN = re.compile(
        r'\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b'
    )

    # IPv6 pattern (simplified)
    IPV6_PATTERN = re.compile(
        r'\b(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}\b'
    )

    # Windows file path
    WINDOWS_PATH_PATTERN = re.compile(
        r'\b[A-Za-z]:\\{1,2}(?:[^\\/:*?"\'<>|\r\n]+\\{1,2})*[^\\/:*?"\'<>|\r\n]*',
        re.IGNORECASE
    )

    # Unix file path
    UNIX_PATH_PATTERN = re.compile(
        r'(?:/(?:usr|etc|var|tmp|home|root|bin|sbin|opt|dev|proc|sys|mnt|media|srv|boot)[^\s<>"\'`\)\]\}]*)',
        re.IGNORECASE
    )

    # Email pattern
    EMAIL_PATTERN = re.compile(
        r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b'
    )

    # Windows registry keys
    REGISTRY_PATTERN = re.compile(
        r'(?:HKEY_(?:LOCAL_MACHINE|CURRENT_USER|CLASSES_ROOT|USERS|CURRENT_CONFIG)|HKLM|HKCU|HKCR|HKU|HKCC)\\[^\s<>"\'`\)\]\}]+',
        re.IGNORECASE
    )

    # Bitcoin addresses
    BITCOIN_PATTERN = re.compile(
        r'\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b'
    )

    # Ethereum addresses
    ETHEREUM_PATTERN = re.compile(
        r'\b0x[a-fA-F0-9]{40}\b'
    )

    # Base64 strings (minimum 20 chars, looks like base64)
    BASE64_PATTERN = re.compile(
        r'[A-Za-z0-9+/]{20,}={0,2}'
    )

    # Long hex strings (potential encoded data)
    HEX_STRING_PATTERN = re.compile(
        r'(?:0x)?[0-9a-fA-F]{32,}'
    )

    # Suspicious function calls
    SUSPICIOUS_FUNCTIONS = [
        'eval', 'Function', 'setTimeout', 'setInterval',
        'document.write', 'innerHTML', 'outerHTML',
        'XMLHttpRequest', 'fetch', 'ActiveXObject',
        'WScript.Shell', 'Scripting.FileSystemObject',
        'powershell', 'cmd.exe', 'wscript', 'cscript',
        'fromCharCode', 'charCodeAt', 'atob', 'btoa',
        'unescape', 'decodeURIComponent', 'decodeURI',
        'createElement', 'appendChild', 'insertBefore'
    ]

    # Common obfuscation indicators
    OBFUSCATION_INDICATORS = [
        r'_0x[a-f0-9]{4,}',  # Hex variable names
        r'\\x[0-9a-fA-F]{2}',  # Hex escapes
        r'\\u[0-9a-fA-F]{4}',  # Unicode escapes
        r'String\.fromCharCode',
        r'parseInt\s*\([^)]*,\s*\d+\)',  # Base conversion
    ]

    def __init__(self):
        self.result = IOCResult()

    def extract(self, content: str) -> IOCResult:
        """Extract all IOCs from content."""
        self.result = IOCResult()

        # Extract URLs
        self._extract_urls(content)

        # Extract domains (not in URLs)
        self._extract_domains(content)

        # Extract IP addresses
        self._extract_ips(content)

        # Extract file paths
        self._extract_file_paths(content)

        # Extract email addresses
        self._extract_emails(content)

        # Extract registry keys
        self._extract_registry_keys(content)

        # Extract crypto wallets
        self._extract_crypto_wallets(content)

        # Extract base64 strings
        self._extract_base64(content)

        # Extract hex strings
        self._extract_hex_strings(content)

        # Detect suspicious functions
        self._detect_suspicious_functions(content)

        return self.result

    def _extract_urls(self, content: str) -> None:
        """Extract URLs."""
        matches = self.URL_PATTERN.findall(content)
        for url in matches:
            # Clean up common trailing chars
            url = url.rstrip('.,;:\'")]}>')
            if len(url) > 10:  # Filter very short matches
                self.result.urls.add(url)

    def _extract_domains(self, content: str) -> None:
        """Extract domains not part of URLs."""
        # Get domains from URLs first
        url_domains = set()
        for url in self.result.urls:
            match = re.search(r'://([^/:]+)', url)
            if match:
                url_domains.add(match.group(1).lower())

        # Find standalone domains
        matches = self.DOMAIN_PATTERN.findall(content)
        for domain in matches:
            domain = domain.lower()
            # Exclude if it's part of a URL we already have
            if domain not in url_domains:
                # Exclude common false positives
                if not self._is_common_domain(domain):
                    self.result.domains.add(domain)

    def _is_common_domain(self, domain: str) -> bool:
        """Check if domain is a common false positive."""
        common = [
            'example.com', 'test.com', 'localhost.com',
            'jquery.com', 'googleapis.com', 'gstatic.com',
            'google.com', 'facebook.com', 'twitter.com',
            'github.com', 'microsoft.com', 'apple.com',
            'mozilla.org', 'w3.org', 'ecma.org'
        ]
        return domain in common

    def _extract_ips(self, content: str) -> None:
        """Extract IP addresses."""
        # IPv4
        for ip in self.IPV4_PATTERN.findall(content):
            # Exclude common local/invalid IPs
            if not ip.startswith(('0.', '127.', '255.')):
                self.result.ip_addresses.add(ip)

        # IPv6
        for ip in self.IPV6_PATTERN.findall(content):
            if ip != '0:0:0:0:0:0:0:0' and ip != '::1':
                self.result.ip_addresses.add(ip)

    def _extract_file_paths(self, content: str) -> None:
        """Extract file paths."""
        # Windows paths
        for path in self.WINDOWS_PATH_PATTERN.findall(content):
            if len(path) > 5:
                self.result.file_paths.add(path)

        # Unix paths
        for path in self.UNIX_PATH_PATTERN.findall(content):
            if len(path) > 5:
                self.result.file_paths.add(path)

    def _extract_emails(self, content: str) -> None:
        """Extract email addresses."""
        for email in self.EMAIL_PATTERN.findall(content):
            # Exclude common placeholders
            if not email.lower().startswith(('example@', 'test@', 'user@')):
                self.result.email_addresses.add(email.lower())

    def _extract_registry_keys(self, content: str) -> None:
        """Extract Windows registry keys."""
        for key in self.REGISTRY_PATTERN.findall(content):
            self.result.registry_keys.add(key)

    def _extract_crypto_wallets(self, content: str) -> None:
        """Extract cryptocurrency wallet addresses."""
        # Bitcoin
        for wallet in self.BITCOIN_PATTERN.findall(content):
            self.result.crypto_wallets.add(f"BTC:{wallet}")

        # Ethereum
        for wallet in self.ETHEREUM_PATTERN.findall(content):
            self.result.crypto_wallets.add(f"ETH:{wallet}")

    def _extract_base64(self, content: str) -> None:
        """Extract base64-encoded strings."""
        for match in self.BASE64_PATTERN.findall(content):
            # Verify it looks like real base64 (mix of cases, digits)
            if (len(match) >= 20 and
                re.search(r'[a-z]', match) and
                re.search(r'[A-Z]', match) and
                re.search(r'[0-9]', match)):
                self.result.base64_strings.add(match[:100] + ('...' if len(match) > 100 else ''))

    def _extract_hex_strings(self, content: str) -> None:
        """Extract long hex strings that may be encoded data."""
        for match in self.HEX_STRING_PATTERN.findall(content):
            if len(match) >= 32:
                self.result.hex_strings.add(match[:64] + ('...' if len(match) > 64 else ''))

    def _detect_suspicious_functions(self, content: str) -> None:
        """Detect suspicious function calls."""
        content_lower = content.lower()
        for func in self.SUSPICIOUS_FUNCTIONS:
            if func.lower() in content_lower:
                self.result.suspicious_functions.add(func)


def format_output(result: IOCResult, format_type: str = 'text') -> str:
    """Format the extraction results."""
    if format_type == 'json':
        return json.dumps(result.to_dict(), indent=2)

    # Text format
    lines = []
    lines.append("=" * 60)
    lines.append("IOC Extraction Report")
    lines.append("=" * 60)

    sections = [
        ('URLs', result.urls),
        ('Domains', result.domains),
        ('IP Addresses', result.ip_addresses),
        ('File Paths', result.file_paths),
        ('Email Addresses', result.email_addresses),
        ('Registry Keys', result.registry_keys),
        ('Crypto Wallets', result.crypto_wallets),
        ('Base64 Strings', result.base64_strings),
        ('Hex Strings', result.hex_strings),
        ('Suspicious Functions', result.suspicious_functions),
    ]

    for title, items in sections:
        if items:
            lines.append(f"\n[{title}] ({len(items)} found)")
            lines.append("-" * 40)
            for item in sorted(items):
                lines.append(f"  - {item}")

    if not result.has_iocs():
        lines.append("\nNo IOCs found in the provided content.")

    lines.append("\n" + "=" * 60)
    return "\n".join(lines)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description='Extract IOCs from JavaScript/HTML files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python extract_iocs.py malicious.js
    python extract_iocs.py malicious.js -o iocs.txt
    python extract_iocs.py malicious.js --format json
    python extract_iocs.py malicious.html --deobfuscate
        """
    )

    parser.add_argument('input_file', help='Input file to analyze')
    parser.add_argument('-o', '--output', help='Output file (default: stdout)')
    parser.add_argument('--format', choices=['text', 'json'], default='text',
                        help='Output format (default: text)')
    parser.add_argument('--deobfuscate', action='store_true',
                        help='Deobfuscate content before extracting IOCs')

    args = parser.parse_args()

    # Read input file
    try:
        with open(args.input_file, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
    except FileNotFoundError:
        print(f"Error: File not found: {args.input_file}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Error reading file: {e}", file=sys.stderr)
        sys.exit(1)

    # Optionally deobfuscate first
    if args.deobfuscate:
        try:
            from js_deobfuscator.core.parser import HTMLJSParser
            from js_deobfuscator.core.decoder import DecoderEngine

            parser_obj = HTMLJSParser()
            js_content = parser_obj.extract_javascript(content) or content

            engine = DecoderEngine()
            result = engine.decode_content(js_content)

            if result.success:
                content = result.decoded_content
                print("Content deobfuscated successfully.", file=sys.stderr)
        except Exception as e:
            print(f"Warning: Deobfuscation failed: {e}", file=sys.stderr)

    # Extract IOCs
    extractor = IOCExtractor()
    result = extractor.extract(content)

    # Format output
    output = format_output(result, args.format)

    # Write output
    if args.output:
        with open(args.output, 'w', encoding='utf-8') as f:
            f.write(output)
        print(f"IOCs written to: {args.output}", file=sys.stderr)
    else:
        print(output)


if __name__ == '__main__':
    main()
