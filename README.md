# JavaScript Deobfuscator

A modular and scalable Python CLI tool for deobfuscating JavaScript code embedded in HTML files. Designed for security research and malware analysis.

## Features

- **Multiple Decoders**: Substitution, XOR, Hex/URL encoding, Advanced multi-stage
- **Pattern Detection**: Automatic detection of obfuscation techniques
- **IOC Extraction**: Extract URLs, IPs, domains, file paths from code
- **Web Interface**: Browser-based UI for easy deobfuscation
- **Extensible**: Easy to add custom decoders
- **Report Generation**: Detailed reports of the deobfuscation process

## Prerequisites

- Python 3.11.5+ (needed by the patched `soupsieve` pinned in `requirements.txt`)

## Installation

```bash
# Clone the repository
git clone https://github.com/xGuatx/javascript-deobfuscator.git
cd javascript-deobfuscator

# Install dependencies
pip install -r requirements.txt

# Or install as a package
pip install -e .
```

## Usage

### Basic Deobfuscation

```bash
# Deobfuscate a file
python deobfuscate.py obfuscated.js -o clean.js

# Deobfuscate from stdin
cat obfuscated.js | python deobfuscate.py -

# Multiple files
python deobfuscate.py file1.js file2.js -o output_dir/

# With verbose output
python deobfuscate.py obfuscated.js -v --report
```

### Command Line Options

```
python deobfuscate.py [options] <input_file(s)>

Options:
  -o, --output FILE      Output file or directory (default: stdout)
  -v, --verbose          Verbose output with detailed logs
  -b, --beautify         Beautify output (alias for --format pretty)
  --format FORMAT        Output format: raw, pretty, minified (default: pretty)
  --decoder DECODERS     Specific decoder(s) to use (comma-separated)
  --timeout SECONDS      Timeout for decoding (default: 30)
  --report               Generate a detailed decoding report
```

### Web Interface

```bash
# Start web server
python webserver.py

# Access at http://localhost:8000

# Custom host/port
python webserver.py --host 0.0.0.0 --port 5000
```

### IOC Extraction

```bash
# Extract IOCs from a file
python extract_iocs.py malicious.js

# Output to file
python extract_iocs.py malicious.js -o iocs.txt

# JSON format
python extract_iocs.py malicious.js --format json

# Deobfuscate first, then extract
python extract_iocs.py malicious.js --deobfuscate
```

**Extracted IOC types:**
- URLs
- IP addresses (IPv4, IPv6)
- Domains
- File paths (Windows, Unix)
- Email addresses
- Registry keys
- Cryptocurrency wallet addresses
- Base64 strings
- Suspicious function calls

## Decoders

### Available Decoders

| Decoder | Priority | Description |
|---------|----------|-------------|
| `substitution` | 95 | Simple character/word substitution obfuscation |
| `advanced` | 90 | Complex multi-stage obfuscation with hex arrays |
| `xor` | 80 | XOR-based encryption with key detection |
| `simple` | 60 | Basic hex and URL encoding |

### Decoder Selection

```bash
# Auto-detect (default)
python deobfuscate.py obfuscated.js

# Specific decoder
python deobfuscate.py obfuscated.js --decoder substitution

# Multiple decoders (tried in order)
python deobfuscate.py obfuscated.js --decoder substitution,advanced
```

## Examples

### Example 1: Hex Encoding

**Input:**
```javascript
var _0x1234=['\x48\x65\x6c\x6c\x6f','\x57\x6f\x72\x6c\x64'];
console['\x6c\x6f\x67'](_0x1234[0x0]+' '+_0x1234[0x1]);
```

**Command:**
```bash
python deobfuscate.py hex_encoded.js
```

**Output:**
```javascript
var _0x1234=['Hello','World'];
console['log'](_0x1234[0x0]+' '+_0x1234[0x1]);
```

### Example 2: Substitution Obfuscation

**Input:**
```javascript
jurgtisr test() {
    dsgumert.write("Hello");
    vetuvr true;
}
```

**Command:**
```bash
python deobfuscate.py substitution.js
```

**Output:**
```javascript
function test() {
    document.write("Hello");
    return true;
}
```

## Development

### Running Tests

```bash
# Install dev dependencies
pip install -e ".[dev]"

# Run all tests
pytest tests/

# With coverage
pytest tests/ --cov=js_deobfuscator --cov-report=html
```

### Adding a Custom Decoder

1. Create a new decoder in `js_deobfuscator/decoders/`:

```python
from js_deobfuscator.decoders.base import BaseDecoder, DecodingResult

class CustomDecoder(BaseDecoder):
    """Custom decoder implementation."""

    def __init__(self):
        super().__init__("Custom_Decoder")

    def get_priority(self) -> int:
        return 70  # 0-100, higher = tried first

    def can_decode(self, content: str) -> bool:
        # Return True if this decoder can handle the content
        return 'custom_pattern' in content

    def get_confidence(self, content: str) -> float:
        # Return confidence score 0.0-1.0
        return 0.8 if self.can_decode(content) else 0.0

    def decode(self, content: str) -> DecodingResult:
        # Perform decoding
        try:
            decoded = self._custom_decode(content)
            return DecodingResult(
                success=True,
                decoded_content=decoded,
                metadata={'decoder': 'custom'}
            )
        except Exception as e:
            return DecodingResult(
                success=False,
                error=str(e)
            )
```

2. The decoder will be auto-discovered and loaded.

## Project Structure

```
javascript-deobfuscator/
|---- deobfuscate.py          # Main CLI entry point
|---- webserver.py            # Flask web interface
|---- extract_iocs.py         # IOC extraction tool
|---- requirements.txt        # Python dependencies
|---- setup.py                # Package setup
|---- js_deobfuscator/
|   |---- __init__.py
|   |---- main.py             # Alternative entry point
|   |---- core/
|   |   |---- parser.py       # HTML/JS extraction
|   |   \---- decoder.py      # Decoder engine
|   |---- decoders/
|   |   |---- base.py         # Base decoder classes
|   |   |---- simple_decoder.py
|   |   |---- substitution_decoder.py
|   |   |---- xor_decoder.py
|   |   \---- advanced_decoder.py
|   |---- patterns/
|   |   \---- __init__.py     # Pattern detection
|   \---- output/
|       \---- formatter.py    # Output formatting
\---- tests/
    |---- test_parser.py
    |---- test_decoders.py
    |---- test_patterns.py
    |---- test_engine.py
    \---- test_ioc_extractor.py
```

## Limitations

- Cannot deobfuscate encrypted code without the key
- Some `eval()` constructs may not be fully resolved
- Dynamic code generation is challenging to analyze
- May not work with highly custom obfuscators
- No AST-based transformations (planned for future)

## Security Notice

This tool is designed for **security research and malware analysis only**. Always:

- Work in an isolated/sandboxed environment
- Never execute untrusted deobfuscated code
- Backup original files before processing
- Validate output before trusting results

## License

MIT License - Copyright (c) 2024-2026 GuatX

## Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

## Related Tools

- [js-beautify](https://github.com/beautify-web/js-beautify) - Code formatting
- [ESLint](https://eslint.org/) - Code analysis
- [de4js](https://lelinhtinh.github.io/de4js/) - Online deobfuscator
- [Synchrony](https://github.com/niclaswue/synchrony) - Advanced deobfuscator
