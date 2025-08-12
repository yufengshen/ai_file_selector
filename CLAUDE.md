# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Set up API key
export GEMINI_API_KEY="your-gemini-key-here"

# Scan directory for files
python3 main.py scan [directory]

# Query files with natural language
python3 main.py query "find this week's meeting notes"

# Test connection
python3 main.py test
```

## Architecture Overview

This is an AI-powered file selector that uses Google Gemini API to intelligently select files based on natural language queries. Key components:

- **CLI Interface** (`ai_selector/cli.py`): Typer-based commands for scan/query/test
- **File Processing** (`ai_selector/preprocessor.py`): Extracts text from PDF/DOCX/MD/TXT with Chinese support
- **Storage** (`ai_selector/storage.py`): JSON-based incremental storage with file hashing
- **AI Selection** (`ai_selector/gemini_selector.py`): Gemini API integration for file selection
- **Models** (`ai_selector/models.py`): Pydantic models for data structures

## Core Workflows

### File Processing Pipeline
1. Scan directory → extract text → generate summaries → store metadata
2. Incremental updates using file hashes and mtime
3. Supports PDF (pdfplumber/PyPDF2), DOCX, MD, TXT, PY, JS, TS files

### AI Selection Flow
1. Load all file summaries from JSON storage
2. Send user query + file summaries to Gemini API
3. Return selected files with reasoning in Chinese

## Configuration

- **Storage**: `~/.ai_selector/file_summaries.json`
- **Model**: `gemini-2.0-flash-exp` (default)
- **API**: Google Gemini (requires GEMINI_API_KEY)
- **File Limit**: 10MB max file size

## Common Commands

```bash
# Development workflow
python3 main.py scan --full           # Full rescan
python3 main.py query "本周工作"        # Query in Chinese
python3 main.py status                # Show storage stats
python3 main.py cleanup               # Remove deleted files from storage
python3 main.py test                  # Test Gemini connection
```