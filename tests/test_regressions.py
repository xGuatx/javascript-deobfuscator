"""Decoding checks on small obfuscated samples."""

import time

import pytest

from js_deobfuscator.core.decoder import DecoderEngine
from js_deobfuscator.decoders.base import BaseDecoder
from js_deobfuscator.output.formatter import OutputFormatter
from extract_iocs import IOCExtractor

PAYLOAD = (
    'function run(){var u="http://evil-host.xyz/a.php";'
    'for(var i=0;i<3;i++){document.title=u+i;}window.location=u;return "a;b{c}";}'
)


def test_hex_payload_is_kept_intact():
    content = "var data = ['%s'];document.write(unescape(data[0]));" % PAYLOAD.encode().hex()
    result = DecoderEngine().decode_content(content)
    assert result.success
    assert result.decoded_content == PAYLOAD


def test_xor_decoder_by_short_name():
    encoded = bytes(b ^ 0x5A for b in PAYLOAD.encode()).hex()
    content = (
        "var data = ['%s'];function dec(s){return String.fromCharCode(parseInt(s, 16) ^ key);}"
        % encoded
    )
    engine = DecoderEngine()
    engine.set_decoders(['xor'])
    assert engine.get_available_decoders() == ['XOR_Decoder']
    result = engine.decode_content(content)
    assert result.success
    assert result.decoded_content == PAYLOAD


def test_hex_escapes():
    result = DecoderEngine().decode_content(r"var a=['\x48\x65\x6c\x6c\x6f\x27'];")
    assert result.success
    assert result.decoded_content == r"var a=['Hello\x27'];"


@pytest.mark.parametrize('format_type', ['pretty', 'minified', 'raw'])
def test_formats_do_not_touch_strings(format_type):
    output = OutputFormatter().format(PAYLOAD, format_type)
    assert '"http://evil-host.xyz/a.php"' in output
    assert '"a;b{c}"' in output
    assert 'for(var i=0;i<3;i++)' in output


def test_timeout_is_respected():
    class SlowDecoder(BaseDecoder):
        def can_decode(self, content):
            return True

        def get_confidence(self, content):
            return 1.0

        def decode(self, content):
            time.sleep(5)

    engine = DecoderEngine(timeout=0.1)
    engine.decoders = [SlowDecoder('Slow')]
    start = time.time()
    assert not engine.decode_content('x').success
    assert time.time() - start < 2


def test_escaped_windows_path():
    result = IOCExtractor().extract(r'var p="C:\Users\Public\evil.exe";')
    assert result.file_paths == {r'C:\Users\Public\evil.exe'}
