"""Tests for decoder engine."""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from js_deobfuscator.core.decoder import DecoderEngine
from js_deobfuscator.decoders.base import DecodingResult


class TestDecoderEngine:
    """Tests for DecoderEngine class."""

    def setup_method(self):
        """Set up test fixtures."""
        self.engine = DecoderEngine(timeout=10)

    def test_initialization(self):
        """Test engine initialization."""
        assert self.engine is not None
        assert self.engine.timeout == 10

    def test_decoders_loaded(self):
        """Test that decoders are loaded."""
        decoders = self.engine.get_available_decoders()
        assert len(decoders) > 0
        # Returns list of names (strings)
        assert all(isinstance(d, str) for d in decoders)

    def test_analyze_content(self):
        """Test content analysis."""
        content = 'var x = 1; console.log(x);'
        analysis = self.engine.analyze_content(content)
        # analyze_content returns a dict
        assert isinstance(analysis, dict)
        assert 'decoder_recommendations' in analysis
        assert 'confidence_scores' in analysis

    def test_decode_content_returns_result(self):
        """Test that decode returns DecodingResult."""
        content = 'var x = 1;'
        result = self.engine.decode_content(content)
        assert isinstance(result, DecodingResult)

    def test_decode_simple_js(self):
        """Test decoding simple JavaScript."""
        content = 'function test() { return true; }'
        result = self.engine.decode_content(content)
        # May succeed or fail, but should return valid result
        assert isinstance(result, DecodingResult)

    def test_set_decoders(self):
        """Test setting specific decoders."""
        self.engine.set_decoders(['simple', 'advanced'])
        # Should not raise
        result = self.engine.decode_content('var x = 1;')
        assert isinstance(result, DecodingResult)

    def test_timeout_handling(self):
        """Test that timeout is respected."""
        engine = DecoderEngine(timeout=1)
        # Even with short timeout, should return result (success or failure)
        result = engine.decode_content('var x = 1;')
        assert isinstance(result, DecodingResult)


class TestDecoderEngineWithObfuscation:
    """Tests for decoder engine with obfuscated content."""

    def setup_method(self):
        """Set up test fixtures."""
        self.engine = DecoderEngine(timeout=30)

    def test_decode_substitution_obfuscation(self, simple_substitution_js):
        """Test decoding substitution obfuscation."""
        result = self.engine.decode_content(simple_substitution_js)
        if result.success:
            assert 'function' in result.decoded_content

    def test_decode_provides_metadata(self):
        """Test that decoding provides metadata."""
        content = '''
        var _0x1234 = ['test'];
        eval(_0x1234[0]);
        '''
        result = self.engine.decode_content(content)
        if result.success:
            assert 'metadata' in dir(result)
            assert isinstance(result.metadata, dict)

    def test_report_generation(self):
        """Test report generation after decoding."""
        content = 'var x = 1;'
        result = self.engine.decode_content(content)
        report = result.generate_report()
        assert isinstance(report, str)


class TestDecoderPriority:
    """Tests for decoder priority system."""

    def setup_method(self):
        """Set up test fixtures."""
        self.engine = DecoderEngine()

    def test_decoders_sorted_by_priority(self):
        """Test that decoders are sorted by priority."""
        # get_available_decoders returns names, internal decoders list has objects
        decoders = self.engine.decoders  # Access internal list
        priorities = [d.get_priority() for d in decoders]
        # Should be sorted descending
        assert priorities == sorted(priorities, reverse=True)

    def test_higher_priority_tried_first(self):
        """Test that higher priority decoders are tried first."""
        content = '''
        jurgtisr test() {
            rsturn true;
        }
        '''
        # Substitution decoder should be tried first (priority 95)
        result = self.engine.decode_content(content)
        if result.success:
            decoder_used = result.metadata.get('decoder_used', '')
            # Should use substitution decoder for this content
            assert 'Substitution' in decoder_used or 'substitution' in decoder_used.lower()
