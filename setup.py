#!/usr/bin/env python3
"""
Setup script for AI-Powered Database CLI
"""

from setuptools import setup, find_packages
import os

# Read the README file
def read_readme():
    with open("README.md", "r", encoding="utf-8") as fh:
        return fh.read()

# Read requirements
def read_requirements():
    with open("requirements.txt", "r", encoding="utf-8") as fh:
        return [line.strip() for line in fh if line.strip() and not line.startswith("#")]

setup(
    name="ai-db-cli",
    version="1.0.0",
    author="AI CLI Team",
    author_email="team@ai-db-cli.com",
    description="An intelligent command-line interface for database operations powered by Google AI",
    long_description=read_readme(),
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/ai-powered-cli-for-db",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: System Administrators",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Database",
        "Topic :: Scientific/Engineering :: Artificial Intelligence",
        "Topic :: Software Development :: Libraries :: Python Modules",
    ],
    python_requires=">=3.8",
    install_requires=read_requirements(),
    entry_points={
        "console_scripts": [
            "ai-db-cli=main:cli",
        ],
    },
    include_package_data=True,
    zip_safe=False,
    keywords="database, cli, ai, google, sql, natural language",
    project_urls={
        "Bug Reports": "https://github.com/your-username/ai-powered-cli-for-db/issues",
        "Source": "https://github.com/your-username/ai-powered-cli-for-db",
        "Documentation": "https://github.com/your-username/ai-powered-cli-for-db/blob/main/README.md",
    },
) 