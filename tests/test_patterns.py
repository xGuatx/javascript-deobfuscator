"""Tests for pattern detection module."""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from js_deobfuscator.patterns import (
    Patterns,
    PatternDetector,
    ObfuscationIndicators,
    detect_obfuscation,
    get_obfuscation_score,
)


class TestPatterns:
    """Tests for Patterns class."""

    def test_hex_escape_pattern(self):
        """Test hex escape detection."""
        content = r'\x48\x65\x6c\x6c\x6f'
        matches = Patterns.HEX_ESCAPE.findall(content)
        assert len(matches) == 5

    def test_unicode_escape_pattern(self):
        """Test unicode escape detection."""
        content = r'\u0048\u0065\u006c\u006c\u006f'
        matches = Patterns.UNICODE_ESCAPE.findall(content)
        assert len(matches) == 5

    def test_hex_var_name_pattern(self):
        """Test hex variable name detection."""
        content = 'var _0x1234 = 1; var _0xabcdef = 2;'
        matches = Patterns.HEX_VAR_NAME.findall(content)
        assert len(matches) == 2

    def test_eval_call_pattern(self):
        """Test eval call detection."""
        content = 'eval("code"); EVAL("more");'
        matches = Patterns.EVAL_CALL.findall(content)
        assert len(matches) == 2  # Case insensitive

    def test_packer_signature_pattern(self, packer_signature_js):
        """Test Dean Edwards Packer signature detection."""
        match = Patterns.PACKER_SIGNATURE.search(packer_signature_js)
        assert match is not None

    def test_document_write_pattern(self):
        """Test document.write detection."""
        content = 'document.write("test"); document.writeln("more");'
        matches = Patterns.DOCUMENT_WRITE.findall(content)
        assert len(matches) == 2


class TestPatternDetector:
    """Tests for PatternDetector class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.detector = PatternDetector()

    def test_analyze_clean_code(self):
        """Test analysis of clean JavaScript."""
        clean_js = '''
        function greet(name) {
            return "Hello, " + name;
        }
        console.log(greet("World"));
        '''
        indicators = self.detector.analyze(clean_js)
        assert indicators.obfuscation_score < 0.3

    def test_analyze_hex_encoded(self, hex_encoded_js):
        """Test analysis of hex-encoded content."""
        # Create content with many hex escapes
        heavy_hex = r'var x = "\x48\x65\x6c\x6c\x6f\x20\x57\x6f\x72\x6c\x64";'
        indicators = self.detector.analyze(heavy_hex)
        assert indicators.hex_encoding is True

    def test_analyze_packer(self, packer_signature_js):
        """Test analysis of packed code."""
        indicators = self.detector.analyze(packer_signature_js)
        assert indicators.packer_signature is True
        assert indicators.eval_usage is True

    def test_find_patterns(self):
        """Test pattern finding."""
        content = '_0x1234 _0xabcd eval("test")'
        matches = self.detector.find_patterns(content)
        assert len(matches) > 0

    def test_get_recommended_decoders(self):
        """Test decoder recommendations."""
        obfuscated = '''
        var _0x1234 = ['\x48\x65\x6c\x6c\x6f'];
        eval(_0x1234[0]);
        '''
        recommendations = self.detector.get_recommended_decoders(obfuscated)
        assert isinstance(recommendations, list)
        # Should have some recommendations
        if recommendations:
            assert all(isinstance(r, tuple) for r in recommendations)
            assert all(len(r) == 2 for r in recommendations)


class TestObfuscationIndicators:
    """Tests for ObfuscationIndicators class."""

    def test_default_values(self):
        """Test default indicator values."""
        indicators = ObfuscationIndicators()
        assert indicators.hex_encoding is False
        assert indicators.obfuscation_score == 0.0

    def test_active_indicators(self):
        """Test getting active indicators."""
        indicators = ObfuscationIndicators(
            hex_encoding=True,
            eval_usage=True
        )
        active = indicators.get_active_indicators()
        assert 'hex_encoding' in active
        assert 'eval_usage' in active

    def test_obfuscation_score(self):
        """Test obfuscation score calculation."""
        # Empty indicators
        empty = ObfuscationIndicators()
        assert empty.obfuscation_score == 0.0

        # Some indicators
        some = ObfuscationIndicators(
            hex_encoding=True,
            eval_usage=True,
            variable_mangling=True
        )
        assert 0.3 < some.obfuscation_score < 0.6

        # Many indicators
        many = ObfuscationIndicators(
            hex_encoding=True,
            unicode_encoding=True,
            base64_encoding=True,
            string_array=True,
            eval_usage=True,
            packer_signature=True,
            variable_mangling=True
        )
        assert many.obfuscation_score >= 0.9


class TestConvenienceFunctions:
    """Tests for convenience functions."""

    def test_detect_obfuscation(self):
        """Test detect_obfuscation function."""
        result = detect_obfuscation('var x = 1;')
        assert isinstance(result, ObfuscationIndicators)

    def test_get_obfuscation_score(self):
        """Test get_obfuscation_score function."""
        clean = 'function test() { return 1; }'
        score = get_obfuscation_score(clean)
        assert isinstance(score, float)
        assert 0.0 <= score <= 1.0

    def test_obfuscation_score_increases(self):
        """Test that score increases with more obfuscation."""
        clean = 'function test() { return 1; }'
        obfuscated = '''
        var _0x1234 = ["\x48\x65\x6c\x6c\x6f"];
        eval(_0x1234[0]);
        var _0xabcd = function(){};
        '''
        clean_score = get_obfuscation_score(clean)
        obf_score = get_obfuscation_score(obfuscated)
        assert obf_score > clean_score
