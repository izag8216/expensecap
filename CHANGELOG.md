# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/), and this project adheres to [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-04-18

### Added

- `init` command to create SQLite database
- `log` command to add expense entries
- `report` command with year, month, and custom date range filters
- `categories` command for category summaries with percentages
- `export` command for CSV and JSON file output
- `edit` command to modify existing entries
- `delete` command with confirmation prompt
- Rich terminal table formatting
- 64 tests with 94% coverage
- CI pipeline (Python 3.10, 3.11, 3.12)
