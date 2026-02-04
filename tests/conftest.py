"""Pytest configuration and shared fixtures."""

import pytest
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))


@pytest.fixture
def sample_html_with_js():
    """Sample HTML with embedded JavaScript."""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <script>
            var message = "Hello World";
            console.log(message);
        </script>
    </head>
    <body>
        <script>
            document.write("Test");
        </script>
    </body>
    </html>
    '''


@pytest.fixture
def hex_encoded_js():
    """Sample hex-encoded JavaScript."""
    return r'var msg = "\x48\x65\x6c\x6c\x6f";'


@pytest.fixture
def unicode_encoded_js():
    """Sample unicode-encoded JavaScript."""
    return r'var msg = "\u0048\u0065\u006c\u006c\u006f";'


@pytest.fixture
def obfuscated_array_js():
    """Sample array-based obfuscation."""
    return '''
    var _0x1234 = ['Hello', 'World', 'log', 'console'];
    var _0xabcd = function(_0x1) { return _0x1234[_0x1]; };
    window[_0xabcd(0x3)][_0xabcd(0x2)](_0xabcd(0x0));
    '''


@pytest.fixture
def simple_substitution_js():
    """Sample with simple substitution obfuscation using known patterns."""
    # Uses patterns: jurgtisr, vetuvr, gsrtirue (need 3+ matches)
    return '''
    jurgtisr test() {
        vetuvr true;
        gsrtirue;
    }
    '''


@pytest.fixture
def packer_signature_js():
    """Sample Dean Edwards Packer signature."""
    return '''eval(function(p,a,c,k,e,d){e=function(c){return c};if(!''.replace(/^/,String)){while(c--){d[c]=k[c]||c}k=[function(e){return d[e]}];e=function(){return'\\w+'};c=1};while(c--){if(k[c]){p=p.replace(new RegExp('\\b'+e(c)+'\\b','g'),k[c])}}return p}('0.1("2");',3,3,'console|log|Hello'.split('|'),0,{}))'''
