#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
CodeVault-CLI Setup Script
轻量级智能代码片段管理引擎安装脚本
"""

from setuptools import setup, find_packages
from pathlib import Path

# 读取README文件
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding='utf-8') if readme_path.exists() else ""

# 读取requirements
def read_requirements():
    req_path = Path(__file__).parent / "requirements.txt"
    if req_path.exists():
        return [line.strip() for line in req_path.read_text().split('\n')
                if line.strip() and not line.startswith('#')]
    return []

setup(
    name="codevault-cli",
    version="1.0.0",
    author="CodeVault Team",
    author_email="",
    description="🚀 CodeVault-CLI - 轻量级智能代码片段管理引擎",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/codevault-cli",
    py_modules=["codevault"],
    install_requires=read_requirements(),
    extras_require={
        'full': ['pygments>=2.15.0', 'pyperclip>=1.8.2'],
    },
    entry_points={
        'console_scripts': [
            'codevault=codevault:main',
            'cv=codevault:main',
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Topic :: Software Development :: Libraries :: Python Modules",
        "Topic :: Utilities",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    keywords="code snippet manager cli developer productivity tool",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/codevault-cli/issues",
        "Source": "https://github.com/yourusername/codevault-cli",
    },
)
