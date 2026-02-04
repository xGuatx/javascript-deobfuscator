"""
Pattern detection module for JavaScript deobfuscation.
Provides centralized, pre-compiled regex patterns for detecting various obfuscation techniques.
"""

import re
from typing import Dict, List, Tuple, Optional, NamedTuple
from dataclasses import dataclass


class PatternMatch(NamedTuple):
    """Represents a pattern match result."""
    pattern_name: str
    match: str
    start: int
    end: int
    confidence: float


@dataclass
class ObfuscationIndicators:
    """Container for obfuscation detection results."""
    hex_encoding: bool = False
    unicode_encoding: bool = False
    base64_encoding: bool = False
    string_array: bool = False
    control_flow_flat: bool = False
    eval_usage: bool = False
    packer_signature: bool = False
    variable_mangling: bool = False
    dead_code: bool = False

    def get_active_indicators(self) -> List[str]:
        """Return list of detected obfuscation techniques."""
        indicators = []
        if self.hex_encoding:
            indicators.append('hex_encoding')
        if self.unicode_encoding:
            indicators.append('unicode_encoding')
        if self.base64_encoding:
            indicators.append('base64_encoding')
        if self.string_array:
            indicators.append('string_array')
        if self.control_flow_flat:
            indicators.append('control_flow_flattening')
        if self.eval_usage:
            indicators.append('eval_usage')
        if self.packer_signature:
            indicators.append('packer_signature')
        if self.variable_mangling:
            indicators.append('variable_mangling')
        if self.dead_code:
            indicators.append('dead_code')
        return indicators

    @property
    def obfuscation_score(self) -> float:
        """Calculate obfuscation likelihood score (0.0-1.0)."""
        indicators = self.get_active_indicators()
        if not indicators:
            return 0.0
        # Each indicator contributes ~0.15 to score, max ~1.0
        return min(1.0, len(indicators) * 0.15)


class Patterns:
    """
    Centralized pattern definitions for JavaScript obfuscation detection.
    All patterns are pre-compiled for performance.
    """

    # ========== String Encoding Patterns ==========

    # Hexadecimal escape sequences (\x41)
    HEX_ESCAPE = re.compile(r'\\x[0-9a-fA-F]{2}')

    # Unicode escape sequences (\u0041)
    UNICODE_ESCAPE = re.compile(r'\\u[0-9a-fA-F]{4}')

    # Unicode code point escapes (\u{1F600})
    UNICODE_CODEPOINT = re.compile(r'\\u\{[0-9a-fA-F]+\}')

    # Octal escape sequences (\101)
    OCTAL_ESCAPE = re.compile(r'\\[0-7]{1,3}')

    # Base64 strings (minimum 20 chars)
    BASE64_STRING = re.compile(r'[A-Za-z0-9+/]{20,}={0,2}')

    # Long hex strings (32+ chars, potential encoded data)
    HEX_STRING = re.compile(r'(?:0x)?[0-9a-fA-F]{32,}')

    # ========== Variable/Function Naming Patterns ==========

    # Obfuscated variable names (_0x1234, _0xabcd)
    HEX_VAR_NAME = re.compile(r'\b_0x[a-fA-F0-9]{4,}\b')

    # Random-looking variable names (a1b2c3, xYz123)
    RANDOM_VAR_NAME = re.compile(r'\b[a-zA-Z][a-zA-Z0-9]{15,}\b')

    # Short repeated variable names (aa, aaa, aaaa)
    REPEATED_CHAR_VAR = re.compile(r'\b([a-zA-Z])\1{2,}\b')

    # ========== Array-based Obfuscation ==========

    # String array declaration
    STRING_ARRAY = re.compile(
        r'var\s+[a-zA-Z_$][\w$]*\s*=\s*\[\s*[\'"][^\'"]*[\'"](?:\s*,\s*[\'"][^\'"]*[\'"]){3,}\s*\]',
        re.MULTILINE
    )

    # Array access with hex index (arr[0x0])
    HEX_ARRAY_ACCESS = re.compile(r'\[[\'"]?\s*0x[0-9a-fA-F]+\s*[\'"]?\]')

    # Numeric array access (arr[0], arr[1], ...)
    NUMERIC_ARRAY_ACCESS = re.compile(r'\[\s*\d+\s*\]')

    # ========== Dynamic Code Execution ==========

    # eval() calls
    EVAL_CALL = re.compile(r'\beval\s*\(', re.IGNORECASE)

    # Function constructor (new Function())
    FUNCTION_CONSTRUCTOR = re.compile(r'\bnew\s+Function\s*\(', re.IGNORECASE)

    # setTimeout/setInterval with string
    SET_TIMEOUT_STRING = re.compile(r'\bset(?:Timeout|Interval)\s*\(\s*[\'"]')

    # document.write
    DOCUMENT_WRITE = re.compile(r'\bdocument\.write(?:ln)?\s*\(')

    # ========== Control Flow Patterns ==========

    # Switch-case control flow (potential flattening)
    CONTROL_FLOW_SWITCH = re.compile(
        r'while\s*\(\s*(?:true|!0|1)\s*\)\s*\{[^}]*switch\s*\(',
        re.MULTILINE | re.DOTALL
    )

    # State machine pattern
    STATE_MACHINE = re.compile(
        r'(?:case|if)\s*\(\s*\w+\s*===?\s*(?:0x)?[\da-fA-F]+\s*\)',
        re.MULTILINE
    )

    # ========== Packer Signatures ==========

    # Dean Edwards Packer signature
    PACKER_SIGNATURE = re.compile(
        r'eval\s*\(\s*function\s*\(\s*p\s*,\s*a\s*,\s*c\s*,\s*k\s*,\s*e\s*,\s*[rd]\s*\)',
        re.IGNORECASE
    )

    # JSFuck pattern (uses only []()!+)
    JSFUCK_PATTERN = re.compile(r'^[\[\]\(\)!+]+$')

    # JJEncode pattern
    JJENCODE_PATTERN = re.compile(r'\$=~\[\]')

    # AAEncode pattern
    AAENCODE_PATTERN = re.compile(r'ﾟωﾟ|ﾟΘﾟ|ﾟДﾟ')

    # ========== Suspicious Patterns ==========

    # String concatenation obfuscation
    STRING_CONCAT_HEAVY = re.compile(r'(?:[\'"][^\'"]{0,3}[\'"][\s+]*){5,}')

    # Character code conversion
    CHAR_CODE = re.compile(r'String\.fromCharCode\s*\(|\.charCodeAt\s*\(')

    # parseInt with radix conversion
    PARSE_INT_RADIX = re.compile(r'parseInt\s*\([^,]+,\s*(?:8|16|32|36)\s*\)')

    # Bitwise XOR operations
    XOR_OPERATION = re.compile(r'\^\s*(?:0x)?[\da-fA-F]+|\w+\s*\^\s*\w+')

    # ========== Dead Code Patterns ==========

    # Always false conditions
    DEAD_CODE_FALSE = re.compile(r'if\s*\(\s*(?:false|0|null|undefined|!\s*1)\s*\)')

    # Always true conditions (ternary)
    DEAD_CODE_TERNARY = re.compile(r'\?\s*[\'"][^\'"]+[\'"]\s*:\s*[\'"][^\'"]+[\'"]')

    # ========== Decoder Function Patterns ==========

    # TextDecoder usage
    TEXT_DECODER = re.compile(r'new\s+TextDecoder\s*\(')

    # Uint8Array usage
    UINT8_ARRAY = re.compile(r'new\s+Uint8Array\s*\(')

    # atob/btoa usage
    ATOB_BTOA = re.compile(r'\b(?:atob|btoa)\s*\(')

    # unescape usage
    UNESCAPE = re.compile(r'\bunescape\s*\(')


class PatternDetector:
    """
    High-level pattern detection for obfuscated JavaScript.
    Analyzes content and returns structured detection results.
    """

    def __init__(self):
        self.patterns = Patterns()

    def analyze(self, content: str) -> ObfuscationIndicators:
        """
        Analyze content for obfuscation indicators.

        Args:
            content: JavaScript code to analyze

        Returns:
            ObfuscationIndicators with detection results
        """
        indicators = ObfuscationIndicators()

        # Check hex encoding
        hex_escapes = len(self.patterns.HEX_ESCAPE.findall(content))
        if hex_escapes > 5:
            indicators.hex_encoding = True

        # Check unicode encoding
        unicode_escapes = len(self.patterns.UNICODE_ESCAPE.findall(content))
        if unicode_escapes > 5:
            indicators.unicode_encoding = True

        # Check base64
        if self.patterns.BASE64_STRING.search(content):
            indicators.base64_encoding = True

        # Check string arrays
        if self.patterns.STRING_ARRAY.search(content):
            indicators.string_array = True

        # Check control flow flattening
        if self.patterns.CONTROL_FLOW_SWITCH.search(content):
            indicators.control_flow_flat = True

        # Check eval usage
        if self.patterns.EVAL_CALL.search(content) or \
           self.patterns.FUNCTION_CONSTRUCTOR.search(content):
            indicators.eval_usage = True

        # Check packer signatures
        if self.patterns.PACKER_SIGNATURE.search(content) or \
           self.patterns.JSFUCK_PATTERN.search(content) or \
           self.patterns.JJENCODE_PATTERN.search(content) or \
           self.patterns.AAENCODE_PATTERN.search(content):
            indicators.packer_signature = True

        # Check variable mangling
        hex_vars = len(self.patterns.HEX_VAR_NAME.findall(content))
        if hex_vars > 3:
            indicators.variable_mangling = True

        # Check dead code
        if self.patterns.DEAD_CODE_FALSE.search(content):
            indicators.dead_code = True

        return indicators

    def find_patterns(self, content: str, pattern_names: Optional[List[str]] = None) -> List[PatternMatch]:
        """
        Find all matches for specified patterns.

        Args:
            content: JavaScript code to analyze
            pattern_names: List of pattern names to check (None = all)

        Returns:
            List of PatternMatch results
        """
        matches = []

        # Get all pattern attributes if none specified
        if pattern_names is None:
            pattern_names = [
                name for name in dir(self.patterns)
                if not name.startswith('_') and isinstance(getattr(self.patterns, name), re.Pattern)
            ]

        for name in pattern_names:
            pattern = getattr(self.patterns, name, None)
            if pattern and isinstance(pattern, re.Pattern):
                for match in pattern.finditer(content):
                    confidence = self._calculate_confidence(name, match.group())
                    matches.append(PatternMatch(
                        pattern_name=name,
                        match=match.group()[:100],  # Truncate long matches
                        start=match.start(),
                        end=match.end(),
                        confidence=confidence
                    ))

        return matches

    def _calculate_confidence(self, pattern_name: str, match: str) -> float:
        """Calculate confidence score for a pattern match."""
        # High confidence patterns
        high_conf = ['PACKER_SIGNATURE', 'JSFUCK_PATTERN', 'EVAL_CALL', 'DOCUMENT_WRITE']
        if pattern_name in high_conf:
            return 0.9

        # Medium confidence patterns
        med_conf = ['HEX_ESCAPE', 'UNICODE_ESCAPE', 'STRING_ARRAY', 'HEX_VAR_NAME']
        if pattern_name in med_conf:
            return 0.7

        # Low confidence (could be normal code)
        return 0.5

    def get_recommended_decoders(self, content: str) -> List[Tuple[str, float]]:
        """
        Recommend decoders based on detected patterns.

        Returns:
            List of (decoder_name, confidence) tuples, sorted by confidence
        """
        indicators = self.analyze(content)
        recommendations = []

        # Substitution decoder for variable mangling
        if indicators.variable_mangling:
            recommendations.append(('substitution', 0.8))

        # Advanced decoder for hex/unicode encoding
        if indicators.hex_encoding or indicators.unicode_encoding:
            recommendations.append(('advanced', 0.85))

        # XOR decoder for XOR patterns
        if self.patterns.XOR_OPERATION.search(content):
            recommendations.append(('xor', 0.75))

        # Simple decoder as fallback
        if indicators.base64_encoding or indicators.eval_usage:
            recommendations.append(('simple', 0.6))

        # Sort by confidence descending
        recommendations.sort(key=lambda x: x[1], reverse=True)

        return recommendations


# Convenience functions
def detect_obfuscation(content: str) -> ObfuscationIndicators:
    """Quick function to detect obfuscation indicators."""
    detector = PatternDetector()
    return detector.analyze(content)


def get_obfuscation_score(content: str) -> float:
    """Get a single obfuscation likelihood score (0.0-1.0)."""
    indicators = detect_obfuscation(content)
    return indicators.obfuscation_score


__all__ = [
    'Patterns',
    'PatternDetector',
    'PatternMatch',
    'ObfuscationIndicators',
    'detect_obfuscation',
    'get_obfuscation_score',
]
