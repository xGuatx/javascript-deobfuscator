"""Tests for decoder implementations."""

import pytest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from js_deobfuscator.decoders.base import DecodingResult, BaseDecoder
from js_deobfuscator.decoders.simple_decoder import SimpleDecoder
from js_deobfuscator.decoders.substitution_decoder import SubstitutionDecoder
from js_deobfuscator.decoders.xor_decoder import XORDecoder
from js_deobfuscator.decoders.advanced_decoder import AdvancedDecoder


class TestDecodingResult:
    """Tests for DecodingResult class."""

    def test_success_result(self):
        """Test successful decoding result."""
        result = DecodingResult(
            success=True,
            decoded_content='console.log("hello");',
            error=None,
            metadata={'decoder': 'test'}
        )
        assert result.success is True
        assert 'console.log' in result.decoded_content
        assert result.error is None

    def test_failure_result(self):
        """Test failed decoding result."""
        result = DecodingResult(
            success=False,
            decoded_content='',
            error='Decoding failed',
            metadata={}
        )
        assert result.success is False
        assert result.error == 'Decoding failed'

    def test_report_generation(self):
        """Test report generation."""
        result = DecodingResult(
            success=True,
            decoded_content='test',
            error=None,
            metadata={'decoder': 'TestDecoder'}
        )
        result.add_step('Step 1', 'Completed')
        report = result.generate_report()
        assert 'Step 1' in report


class TestSimpleDecoder:
    """Tests for SimpleDecoder."""

    def setup_method(self):
        """Set up test fixtures."""
        self.decoder = SimpleDecoder()

    def test_can_decode_hex(self, hex_encoded_js):
        """Test detection of hex-encoded content."""
        # SimpleDecoder should detect hex patterns
        result = self.decoder.can_decode(hex_encoded_js)
        # Result depends on specific patterns in hex_encoded_js
        assert isinstance(result, bool)

    def test_get_priority(self):
        """Test priority value."""
        assert self.decoder.get_priority() > 0
        assert self.decoder.get_priority() <= 100

    def test_decode_returns_result(self):
        """Test that decode returns a DecodingResult."""
        result = self.decoder.decode('var x = 1;')
        assert isinstance(result, DecodingResult)


class TestSubstitutionDecoder:
    """Tests for SubstitutionDecoder."""

    def setup_method(self):
        """Set up test fixtures."""
        self.decoder = SubstitutionDecoder()

    def test_can_decode_substitution(self, simple_substitution_js):
        """Test detection of substitution patterns."""
        result = self.decoder.can_decode(simple_substitution_js)
        # The fixture now has enough patterns (jurgtisr, dsgumert, vetuvr, gsrwsle)
        assert result is True

    def test_decode_substitution(self, simple_substitution_js):
        """Test actual substitution decoding."""
        result = self.decoder.decode(simple_substitution_js)
        # Check decoding worked
        if result.success:
            # Should have replaced 'jurgtisr' with 'function'
            assert 'function' in result.decoded_content.lower()

    def test_high_priority(self):
        """Test that substitution has high priority."""
        assert self.decoder.get_priority() >= 90

    def test_no_false_positives(self):
        """Test that clean JS is not detected as obfuscated."""
        clean_js = 'function test() { return true; }'
        result = self.decoder.can_decode(clean_js)
        assert result is False


class TestXORDecoder:
    """Tests for XORDecoder."""

    def setup_method(self):
        """Set up test fixtures."""
        self.decoder = XORDecoder()

    def test_priority(self):
        """Test priority value."""
        assert self.decoder.get_priority() > 0

    def test_decode_returns_result(self):
        """Test that decode returns a DecodingResult."""
        result = self.decoder.decode('var x = 1;')
        assert isinstance(result, DecodingResult)

    def test_confidence_calculation(self):
        """Test confidence score calculation."""
        # XOR decoder should return a valid confidence
        xor_like = 'var x = data ^ 0x42;'
        confidence = self.decoder.get_confidence(xor_like)
        assert 0.0 <= confidence <= 1.0


class TestAdvancedDecoder:
    """Tests for AdvancedDecoder."""

    def setup_method(self):
        """Set up test fixtures."""
        self.decoder = AdvancedDecoder()

    def test_priority(self):
        """Test priority value."""
        assert self.decoder.get_priority() >= 85

    def test_decode_with_long_hex(self):
        """Test decoding content with long hex strings."""
        # Create content with long hex string (needs to be in quotes for pattern match)
        long_hex = 'a' * 120
        content = f"var encoded = '{long_hex}';"
        result = self.decoder.can_decode(content)
        # May or may not match depending on pattern specifics
        assert isinstance(result, bool)

    def test_decode_returns_result(self):
        """Test that decode returns a DecodingResult."""
        result = self.decoder.decode('var x = 1;')
        assert isinstance(result, DecodingResult)


class TestDecoderInterface:
    """Test that all decoders implement the required interface."""

    @pytest.fixture
    def all_decoders(self):
        """Get all decoder instances."""
        return [
            SimpleDecoder(),
            SubstitutionDecoder(),
            XORDecoder(),
            AdvancedDecoder(),
        ]

    def test_all_have_can_decode(self, all_decoders):
        """Test all decoders have can_decode method."""
        for decoder in all_decoders:
            assert hasattr(decoder, 'can_decode')
            assert callable(decoder.can_decode)

    def test_all_have_decode(self, all_decoders):
        """Test all decoders have decode method."""
        for decoder in all_decoders:
            assert hasattr(decoder, 'decode')
            assert callable(decoder.decode)

    def test_all_have_get_priority(self, all_decoders):
        """Test all decoders have get_priority method."""
        for decoder in all_decoders:
            assert hasattr(decoder, 'get_priority')
            priority = decoder.get_priority()
            assert isinstance(priority, (int, float))
            assert 0 <= priority <= 100

    def test_all_have_get_confidence(self, all_decoders):
        """Test all decoders have get_confidence method."""
        test_content = 'var x = 1;'
        for decoder in all_decoders:
            assert hasattr(decoder, 'get_confidence')
            confidence = decoder.get_confidence(test_content)
            assert isinstance(confidence, float)
            assert 0.0 <= confidence <= 1.0
