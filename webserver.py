#!/usr/bin/env python3
"""
JavaScript Deobfuscator - Web Interface
A simple Flask-based web server for the deobfuscator.

Usage:
    python webserver.py
    # Access at http://localhost:8000
"""

import os
import sys
from pathlib import Path

# Add the module path
sys.path.insert(0, str(Path(__file__).parent))

from flask import Flask, render_template, request, jsonify
from js_deobfuscator.core.parser import HTMLJSParser
from js_deobfuscator.core.decoder import DecoderEngine
from js_deobfuscator.output.formatter import OutputFormatter

app = Flask(__name__, template_folder='templates', static_folder='static')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max

# HTML template embedded for simplicity
INDEX_HTML = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>JavaScript Deobfuscator</title>
    <style>
        * {
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Oxygen, Ubuntu, sans-serif;
            background: #1a1a2e;
            color: #eee;
            min-height: 100vh;
            padding: 20px;
        }
        .container {
            max-width: 1400px;
            margin: 0 auto;
        }
        header {
            text-align: center;
            padding: 20px 0 30px;
        }
        h1 {
            color: #00d4ff;
            font-size: 2.5rem;
            margin-bottom: 10px;
        }
        .subtitle {
            color: #888;
            font-size: 1.1rem;
        }
        .main-content {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
        }
        @media (max-width: 900px) {
            .main-content {
                grid-template-columns: 1fr;
            }
        }
        .panel {
            background: #16213e;
            border-radius: 12px;
            padding: 20px;
            border: 1px solid #0f3460;
        }
        .panel-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }
        .panel-title {
            color: #00d4ff;
            font-size: 1.2rem;
        }
        textarea {
            width: 100%;
            height: 400px;
            background: #0f0f23;
            border: 1px solid #0f3460;
            border-radius: 8px;
            color: #00ff88;
            font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
            font-size: 13px;
            padding: 15px;
            resize: vertical;
        }
        textarea:focus {
            outline: none;
            border-color: #00d4ff;
        }
        .controls {
            display: flex;
            gap: 15px;
            margin: 20px 0;
            flex-wrap: wrap;
            align-items: center;
        }
        .control-group {
            display: flex;
            align-items: center;
            gap: 8px;
        }
        label {
            color: #888;
            font-size: 0.9rem;
        }
        select {
            background: #0f0f23;
            border: 1px solid #0f3460;
            border-radius: 6px;
            color: #eee;
            padding: 8px 12px;
            font-size: 0.9rem;
        }
        select:focus {
            outline: none;
            border-color: #00d4ff;
        }
        .btn {
            background: linear-gradient(135deg, #00d4ff, #0099cc);
            border: none;
            border-radius: 8px;
            color: #fff;
            cursor: pointer;
            font-size: 1rem;
            font-weight: 600;
            padding: 12px 30px;
            transition: transform 0.2s, box-shadow 0.2s;
        }
        .btn:hover {
            transform: translateY(-2px);
            box-shadow: 0 5px 20px rgba(0, 212, 255, 0.3);
        }
        .btn:disabled {
            background: #444;
            cursor: not-allowed;
            transform: none;
            box-shadow: none;
        }
        .btn-secondary {
            background: #0f3460;
        }
        .btn-secondary:hover {
            background: #1a4a7a;
        }
        .status {
            padding: 15px;
            border-radius: 8px;
            margin: 15px 0;
            display: none;
        }
        .status.success {
            background: rgba(0, 255, 136, 0.1);
            border: 1px solid #00ff88;
            color: #00ff88;
            display: block;
        }
        .status.error {
            background: rgba(255, 68, 68, 0.1);
            border: 1px solid #ff4444;
            color: #ff4444;
            display: block;
        }
        .status.loading {
            background: rgba(0, 212, 255, 0.1);
            border: 1px solid #00d4ff;
            color: #00d4ff;
            display: block;
        }
        .stats {
            display: flex;
            gap: 20px;
            margin-top: 15px;
            flex-wrap: wrap;
        }
        .stat {
            background: #0f0f23;
            padding: 10px 15px;
            border-radius: 6px;
            font-size: 0.85rem;
        }
        .stat-label {
            color: #888;
        }
        .stat-value {
            color: #00d4ff;
            font-weight: 600;
        }
        .report {
            background: #0f0f23;
            border-radius: 8px;
            padding: 15px;
            margin-top: 15px;
            font-family: monospace;
            font-size: 12px;
            white-space: pre-wrap;
            max-height: 200px;
            overflow-y: auto;
            display: none;
        }
        .report.visible {
            display: block;
        }
        footer {
            text-align: center;
            padding: 30px 0;
            color: #666;
            font-size: 0.9rem;
        }
        footer a {
            color: #00d4ff;
            text-decoration: none;
        }
        .spinner {
            display: inline-block;
            width: 16px;
            height: 16px;
            border: 2px solid #fff;
            border-top-color: transparent;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin-right: 8px;
        }
        @keyframes spin {
            to { transform: rotate(360deg); }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>JavaScript Deobfuscator</h1>
            <p class="subtitle">Decode and analyze obfuscated JavaScript code</p>
        </header>

        <div class="main-content">
            <div class="panel">
                <div class="panel-header">
                    <span class="panel-title">Input (Obfuscated Code)</span>
                    <button class="btn btn-secondary" onclick="clearInput()">Clear</button>
                </div>
                <textarea id="input" placeholder="Paste obfuscated JavaScript or HTML here..."></textarea>
            </div>

            <div class="panel">
                <div class="panel-header">
                    <span class="panel-title">Output (Decoded Code)</span>
                    <button class="btn btn-secondary" onclick="copyOutput()">Copy</button>
                </div>
                <textarea id="output" placeholder="Decoded output will appear here..." readonly></textarea>
            </div>
        </div>

        <div class="controls">
            <div class="control-group">
                <label for="format">Format:</label>
                <select id="format">
                    <option value="pretty">Pretty</option>
                    <option value="raw">Raw</option>
                    <option value="minified">Minified</option>
                </select>
            </div>
            <div class="control-group">
                <label for="decoder">Decoder:</label>
                <select id="decoder">
                    <option value="auto">Auto-detect</option>
                    <option value="substitution">Substitution</option>
                    <option value="advanced">Advanced</option>
                    <option value="xor">XOR</option>
                    <option value="simple">Simple</option>
                </select>
            </div>
            <div class="control-group">
                <label for="timeout">Timeout:</label>
                <select id="timeout">
                    <option value="30">30s</option>
                    <option value="60">60s</option>
                    <option value="120">120s</option>
                </select>
            </div>
            <button class="btn" id="deobfuscateBtn" onclick="deobfuscate()">Deobfuscate</button>
        </div>

        <div id="status" class="status"></div>

        <div class="stats" id="stats" style="display: none;">
            <div class="stat">
                <span class="stat-label">Decoder: </span>
                <span class="stat-value" id="statDecoder">-</span>
            </div>
            <div class="stat">
                <span class="stat-label">Confidence: </span>
                <span class="stat-value" id="statConfidence">-</span>
            </div>
            <div class="stat">
                <span class="stat-label">Input Size: </span>
                <span class="stat-value" id="statInput">-</span>
            </div>
            <div class="stat">
                <span class="stat-label">Output Size: </span>
                <span class="stat-value" id="statOutput">-</span>
            </div>
        </div>

        <div id="report" class="report"></div>

        <footer>
            <p>JavaScript Deobfuscator &copy; 2024-2026 GuatX |
               <a href="https://github.com/xGuatx" target="_blank">GitHub</a>
            </p>
        </footer>
    </div>

    <script>
        async function deobfuscate() {
            const input = document.getElementById('input').value;
            const format = document.getElementById('format').value;
            const decoder = document.getElementById('decoder').value;
            const timeout = document.getElementById('timeout').value;
            const btn = document.getElementById('deobfuscateBtn');
            const status = document.getElementById('status');
            const output = document.getElementById('output');
            const stats = document.getElementById('stats');
            const report = document.getElementById('report');

            if (!input.trim()) {
                showStatus('error', 'Please enter some code to deobfuscate');
                return;
            }

            btn.disabled = true;
            btn.innerHTML = '<span class="spinner"></span>Processing...';
            showStatus('loading', 'Analyzing and decoding...');
            stats.style.display = 'none';
            report.classList.remove('visible');

            try {
                const response = await fetch('/api/deobfuscate', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        content: input,
                        format: format,
                        decoder: decoder === 'auto' ? null : decoder,
                        timeout: parseInt(timeout)
                    })
                });

                const data = await response.json();

                if (data.success) {
                    output.value = data.decoded;
                    showStatus('success', 'Deobfuscation successful!');

                    // Update stats
                    document.getElementById('statDecoder').textContent = data.decoder || 'Unknown';
                    document.getElementById('statConfidence').textContent =
                        data.confidence ? (data.confidence * 100).toFixed(0) + '%' : '-';
                    document.getElementById('statInput').textContent = formatSize(input.length);
                    document.getElementById('statOutput').textContent = formatSize(data.decoded.length);
                    stats.style.display = 'flex';

                    if (data.report) {
                        report.textContent = data.report;
                        report.classList.add('visible');
                    }
                } else {
                    showStatus('error', 'Deobfuscation failed: ' + (data.error || 'Unknown error'));
                }
            } catch (err) {
                showStatus('error', 'Request failed: ' + err.message);
            }

            btn.disabled = false;
            btn.innerHTML = 'Deobfuscate';
        }

        function showStatus(type, message) {
            const status = document.getElementById('status');
            status.className = 'status ' + type;
            status.textContent = message;
        }

        function formatSize(bytes) {
            if (bytes < 1024) return bytes + ' B';
            if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB';
            return (bytes / (1024 * 1024)).toFixed(1) + ' MB';
        }

        function clearInput() {
            document.getElementById('input').value = '';
            document.getElementById('output').value = '';
            document.getElementById('status').className = 'status';
            document.getElementById('stats').style.display = 'none';
            document.getElementById('report').classList.remove('visible');
        }

        function copyOutput() {
            const output = document.getElementById('output');
            output.select();
            document.execCommand('copy');
            showStatus('success', 'Copied to clipboard!');
            setTimeout(() => {
                document.getElementById('status').className = 'status';
            }, 2000);
        }

        // Allow Ctrl+Enter to deobfuscate
        document.getElementById('input').addEventListener('keydown', function(e) {
            if (e.ctrlKey && e.key === 'Enter') {
                deobfuscate();
            }
        });
    </script>
</body>
</html>
'''


@app.route('/')
def index():
    """Serve the main page."""
    return INDEX_HTML


@app.route('/api/deobfuscate', methods=['POST'])
def api_deobfuscate():
    """API endpoint for deobfuscation."""
    try:
        data = request.get_json()

        if not data or 'content' not in data:
            return jsonify({
                'success': False,
                'error': 'No content provided'
            }), 400

        content = data['content']
        format_type = data.get('format', 'pretty')
        decoder_name = data.get('decoder')
        timeout = data.get('timeout', 30)

        # Parse HTML/JS content
        parser = HTMLJSParser()
        js_content = parser.extract_javascript(content)

        if not js_content:
            # If no JS found in HTML, treat input as raw JS
            js_content = content

        # Initialize decoder engine
        engine = DecoderEngine(timeout=timeout)

        if decoder_name:
            engine.set_decoders([decoder_name])

        # Decode content
        result = engine.decode_content(js_content)

        if result.success:
            # Format output
            formatter = OutputFormatter()
            formatted = formatter.format(result.decoded_content, format_type)

            return jsonify({
                'success': True,
                'decoded': formatted,
                'decoder': result.metadata.get('decoder_used', 'Unknown'),
                'confidence': result.metadata.get('confidence', 0),
                'report': result.generate_report()
            })
        else:
            return jsonify({
                'success': False,
                'error': result.error or 'Decoding failed'
            })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """API endpoint for content analysis without decoding."""
    try:
        data = request.get_json()

        if not data or 'content' not in data:
            return jsonify({
                'success': False,
                'error': 'No content provided'
            }), 400

        content = data['content']

        # Parse content
        parser = HTMLJSParser()
        js_content = parser.extract_javascript(content) or content

        # Analyze
        engine = DecoderEngine()
        analysis = engine.analyze_content(js_content)

        return jsonify({
            'success': True,
            'analysis': analysis
        })

    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


def main():
    """Run the web server."""
    import argparse

    arg_parser = argparse.ArgumentParser(description='JavaScript Deobfuscator Web Server')
    arg_parser.add_argument('--host', default='127.0.0.1', help='Host to bind to (default: 127.0.0.1)')
    arg_parser.add_argument('--port', type=int, default=8000, help='Port to listen on (default: 8000)')
    arg_parser.add_argument('--debug', action='store_true', help='Enable debug mode')

    args = arg_parser.parse_args()

    print(f"\n  JavaScript Deobfuscator Web Interface")
    print(f"  =====================================")
    print(f"  Server: http://{args.host}:{args.port}")
    print(f"  Press Ctrl+C to stop\n")

    app.run(host=args.host, port=args.port, debug=args.debug)


if __name__ == '__main__':
    main()
