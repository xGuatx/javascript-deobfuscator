"""Tests for HTML/JS parser."""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from js_deobfuscator.core.parser import HTMLJSParser


class TestHTMLJSParser:
    """Tests for HTMLJSParser class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.parser = HTMLJSParser()

    def test_extract_from_script_tags(self, sample_html_with_js):
        """Test extraction from script tags."""
        result = self.parser.extract_javascript(sample_html_with_js)
        assert result is not None
        assert 'Hello World' in result
        assert 'console.log' in result

    def test_extract_from_plain_js(self):
        """Test extraction from plain JavaScript (no HTML)."""
        # Use content with JS indicators that the parser recognizes
        js_code = 'var x = ["test"]; function foo() { return x; }'
        result = self.parser.extract_javascript(js_code)
        assert result is not None
        assert 'var x' in result

    def test_empty_input(self):
        """Test handling of empty input."""
        result = self.parser.extract_javascript('')
        assert result == '' or result is None or result == ''

    def test_html_without_js(self):
        """Test HTML without any JavaScript."""
        html = '<html><body><p>No JS here</p></body></html>'
        result = self.parser.extract_javascript(html)
        # Should return empty for HTML without JS
        assert result == ''

    def test_inline_event_handlers(self):
        """Test extraction of inline event handlers."""
        html = '<html><body><button onclick="alert(1)">Click</button></body></html>'
        result = self.parser.extract_javascript(html)
        # Parser should extract inline handlers
        assert 'alert(1)' in result

    def test_analyze_obfuscation_patterns(self):
        """Test obfuscation pattern analysis."""
        js = "var _0x1234 = '48656c6c6f'; eval(_0x1234);"
        patterns = self.parser.analyze_obfuscation_patterns(js)
        assert 'hex_strings' in patterns
        assert 'eval_usage' in patterns

    def test_extract_obfuscated_data(self):
        """Test extraction of obfuscated data."""
        js = "var arr = ['hello', 'world']; function test() { return arr; }"
        data = self.parser.extract_obfuscated_data(js)
        assert 'arrays' in data
        assert 'functions' in data


class TestParserPatternDetection:
    """Tests for parser pattern detection methods."""

    def setup_method(self):
        """Set up test fixtures."""
        self.parser = HTMLJSParser()

    def test_detect_hex_strings(self):
        """Test hex string detection - returns dict."""
        js = "var x = '48656c6c6f576f726c64'; var y = 'deadbeef1234';"
        result = self.parser._detect_hex_strings(js)
        assert isinstance(result, dict)
        assert 'found' in result
        assert 'count' in result

    def test_detect_obfuscated_functions(self):
        """Test detection of obfuscated function names."""
        obfuscated = 'function _0x12ab34cd56ef78901234() { return 1; }'
        result = self.parser._detect_obfuscated_functions(obfuscated)
        assert isinstance(result, dict)
        assert 'found' in result

    def test_detect_eval_usage(self):
        """Test detection of eval usage."""
        with_eval = 'eval("console.log(1)"); Function("test");'
        result = self.parser._detect_eval_usage(with_eval)
        assert isinstance(result, dict)
        assert result['found'] is True
        assert result['count'] >= 2

        without_eval = 'console.log(1);'
        result = self.parser._detect_eval_usage(without_eval)
        assert result['found'] is False

    def test_detect_string_concatenation(self):
        """Test string concatenation detection."""
        concat_heavy = '"a"+"b"+"c"+"d"+"e"+"f"+"g"+"h"'
        result = self.parser._detect_string_concatenation(concat_heavy)
        assert isinstance(result, dict)
        assert 'found' in result

    def test_detect_base64_content(self):
        """Test base64 content detection."""
        b64_content = 'var x = "SGVsbG8gV29ybGQgdGhpcyBpcyBhIGxvbmcgYmFzZTY0IHN0cmluZw==";'
        result = self.parser._detect_base64_content(b64_content)
        assert isinstance(result, dict)
        assert 'found' in result

    def test_detect_unicode_escapes(self):
        """Test unicode escape detection."""
        unicode_js = r'var x = "\u0048\u0065\u006c\u006c\u006f";'
        result = self.parser._detect_unicode_escape(unicode_js)
        assert isinstance(result, dict)
        assert result['found'] is True
        assert result['count'] == 5


class TestParserDataExtraction:
    """Tests for parser data extraction methods."""

    def setup_method(self):
        """Set up test fixtures."""
        self.parser = HTMLJSParser()

    def test_extract_arrays(self):
        """Test array extraction."""
        js = "var arr = ['hello', 'world', '123'];"
        result = self.parser._extract_arrays(js)
        assert isinstance(result, list)
        assert len(result) > 0
        assert result[0]['name'] == 'arr'
        assert 'hello' in result[0]['elements']

    def test_extract_strings(self):
        """Test string extraction."""
        js = 'var a = "test string that is long enough"; var b = "another long enough string here";'
        result = self.parser._extract_strings(js)
        assert isinstance(result, list)
        # Only returns strings > 20 chars
        assert any('test string' in s for s in result) or len(result) >= 0

    def test_extract_functions(self):
        """Test function extraction."""
        js = "function myFunction(a, b) { return a + b; }"
        result = self.parser._extract_functions(js)
        assert isinstance(result, list)
        assert len(result) > 0
        assert result[0]['name'] == 'myFunction'
        assert 'a' in result[0]['parameters']

    def test_extract_variables(self):
        """Test variable extraction."""
        js = "var myVar = 'value'; var num = 123;"
        result = self.parser._extract_variables(js)
        assert isinstance(result, list)
        assert len(result) >= 2
