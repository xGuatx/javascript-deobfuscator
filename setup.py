#!/usr/bin/env python3
"""Setup script for JavaScript Deobfuscator."""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

setup(
    name="js-deobfuscator",
    version="1.0.0",
    author="GuatX",
    author_email="contact@guatx.dev",
    description="A modular JavaScript deobfuscator for security research and malware analysis",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/xGuatx/javascript-deobfuscator",
    packages=find_packages(exclude=["tests", "tests.*"]),
    py_modules=["deobfuscate", "extract_iocs"],
    python_requires=">=3.7",
    install_requires=[
        "beautifulsoup4>=4.9.0",
        "flask>=2.0.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=4.0.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "js-deobfuscate=deobfuscate:main",
            "extract-iocs=extract_iocs:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: Information Technology",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Security",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    keywords="javascript deobfuscator security malware analysis",
    license="MIT",
)
