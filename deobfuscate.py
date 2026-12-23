#!/usr/bin/env python3
"""
JavaScript Deobfuscator - Main Entry Point

A modular and scalable CLI tool for deobfuscating JavaScript code
embedded in HTML files. Designed for security research and malware analysis.

Usage:
    python deobfuscate.py <input_file> [options]
    python deobfuscate.py obfuscated.js -o clean.js
    cat obfuscated.js | python deobfuscate.py -
    python deobfuscate.py file1.js file2.js file3.js

For interactive mode (mentioned in docs but handled via stdin):
    cat file.js | python deobfuscate.py -

Copyright (c) 2024-2026 GuatX
Licensed under MIT License
"""

import argparse
import sys
import os
import logging
from pathlib import Path

# Add the module path
sys.path.insert(0, str(Path(__file__).parent))

from js_deobfuscator.core.parser import HTMLJSParser
from js_deobfuscator.core.decoder import DecoderEngine
from js_deobfuscator.output.formatter import OutputFormatter


def setup_logging(verbose: bool = False) -> None:
    """Configure the logging system."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[logging.StreamHandler(sys.stderr)]
    )


def parse_arguments() -> argparse.Namespace:
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(
        description='Deobfuscate JavaScript code for analysis and security research',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
    python deobfuscate.py obfuscated.js
    python deobfuscate.py obfuscated.js -o clean.js
    python deobfuscate.py input.html -o output.js --format pretty
    python deobfuscate.py malicious.js --decoder substitution,advanced
    python deobfuscate.py - < obfuscated.js  # Read from stdin
    python deobfuscate.py file1.js file2.js -o output_dir/

Supported decoders:
    - substitution: Simple character/word substitution
    - simple: Hex and URL encoding
    - xor: XOR-based encryption
    - advanced: Complex multi-stage obfuscation
        """
    )

    parser.add_argument(
        'input_files',
        nargs='+',
        help='Input file(s) containing obfuscated JavaScript/HTML (use - for stdin)'
    )

    parser.add_argument(
        '-o', '--output',
        help='Output file or directory (default: stdout)'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Enable verbose output with detailed logs'
    )

    parser.add_argument(
        '-b', '--beautify',
        action='store_true',
        help='Beautify output (alias for --format pretty)'
    )

    parser.add_argument(
        '--format',
        choices=['raw', 'pretty', 'minified'],
        default='pretty',
        help='Output format (default: pretty)'
    )

    parser.add_argument(
        '--decoder',
        help='Specific decoder(s) to use (comma-separated)'
    )

    parser.add_argument(
        '--timeout',
        type=int,
        default=30,
        help='Timeout in seconds for decoding (default: 30)'
    )

    parser.add_argument(
        '--report',
        action='store_true',
        help='Generate a detailed decoding report'
    )

    parser.add_argument(
        '-r', '--rename',
        action='store_true',
        help='Attempt to rename obfuscated variables (experimental)'
    )

    parser.add_argument(
        '--no-strings',
        action='store_true',
        help='Skip string deobfuscation'
    )

    parser.add_argument(
        '--no-arrays',
        action='store_true',
        help='Skip array deobfuscation'
    )

    parser.add_argument(
        '-f', '--output-format',
        choices=['js', 'json'],
        default='js',
        help='Output file format (default: js)'
    )

    parser.add_argument(
        '--version',
        action='version',
        version='JavaScript Deobfuscator 1.0.0'
    )

    return parser.parse_args()


def process_file(
    content: str,
    engine: DecoderEngine,
    formatter: OutputFormatter,
    format_type: str,
    logger: logging.Logger
) -> tuple:
    """
    Process a single file's content.

    Returns:
        Tuple of (success, decoded_content, result)
    """
    # Extract JavaScript from HTML if needed
    parser = HTMLJSParser()
    js_content = parser.extract_javascript(content)

    if not js_content:
        # Treat as raw JavaScript
        js_content = content

    if not js_content.strip():
        logger.warning("No JavaScript content found")
        return False, '', None

    logger.info(f"Extracted {len(js_content)} characters of JavaScript")

    # Decode
    logger.info("Starting deobfuscation...")
    result = engine.decode_content(js_content)

    if result.success:
        logger.info("Deobfuscation successful")
        formatted = formatter.format(result.decoded_content, format_type)
        return True, formatted, result
    else:
        logger.error(f"Deobfuscation failed: {result.error}")
        return False, '', result


def main() -> int:
    """Main entry point."""
    args = parse_arguments()

    # Set up logging
    setup_logging(args.verbose)
    logger = logging.getLogger('deobfuscate')

    # Handle beautify flag
    format_type = args.format
    if args.beautify:
        format_type = 'pretty'

    # Initialize engine and formatter
    engine = DecoderEngine(timeout=args.timeout)
    formatter = OutputFormatter()

    # Set specific decoders if requested
    if args.decoder:
        decoder_names = [d.strip() for d in args.decoder.split(',')]
        engine.set_decoders(decoder_names)

    # Process each input file
    results = []
    for input_file in args.input_files:
        try:
            # Read input
            if input_file == '-':
                logger.info("Reading from stdin...")
                content = sys.stdin.read()
                filename = 'stdin'
            else:
                if not os.path.exists(input_file):
                    logger.error(f"File not found: {input_file}")
                    continue

                logger.info(f"Processing: {input_file}")
                with open(input_file, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                filename = input_file

            # Process
            success, decoded, result = process_file(
                content, engine, formatter, format_type, logger
            )

            if success:
                results.append((filename, decoded, result))

        except KeyboardInterrupt:
            logger.info("Interrupted by user")
            return 130
        except Exception as e:
            logger.error(f"Error processing {input_file}: {e}")
            if args.verbose:
                import traceback
                traceback.print_exc()

    # Output results
    if not results:
        logger.error("No files were successfully deobfuscated")
        return 1

    for filename, decoded, result in results:
        # Determine output path
        if args.output:
            if len(args.input_files) > 1:
                # Multiple files - output is a directory
                os.makedirs(args.output, exist_ok=True)
                base = os.path.basename(filename)
                if base == 'stdin':
                    base = 'stdin_decoded.js'
                else:
                    base = base.replace('.html', '.js')
                    if not base.endswith('.js'):
                        base += '.decoded.js'
                output_path = os.path.join(args.output, base)
            else:
                output_path = args.output

            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(decoded)
            logger.info(f"Output written to: {output_path}")

            # Generate report if requested
            if args.report and result:
                report_path = os.path.splitext(output_path)[0] + '_report.txt'
                with open(report_path, 'w', encoding='utf-8') as f:
                    f.write(result.generate_report())
                logger.info(f"Report written to: {report_path}")
        else:
            # Output to stdout
            print(decoded)

            # Print report to stderr if requested
            if args.report and result:
                print("\n--- Deobfuscation Report ---", file=sys.stderr)
                print(result.generate_report(), file=sys.stderr)

    return 0


if __name__ == '__main__':
    sys.exit(main())
