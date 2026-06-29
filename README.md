# Google Maps Scraper

A modular, production-grade Google Maps scraper built with Python, Playwright, and `openpyxl`. Extracts business detail listings from search queries directly into structured formats including Excel, CSV, and JSON.

## Features

- **CLI-driven Interface:** Override search parameters, execution limit, headless/headed browser mode, and formats directly from the command line.
- **Robust Selectors:** Structured CSS fallback chain to dynamically match Maps markup variations.
- **Config Management:** Hierarchical configuration system backing CLI arguments with `.env` settings and defaults.
- **Multiple Output Formats:** Seamless export options to `.xlsx` (Excel), `.csv`, and `.json`.
- **Modular Layout:** Clean separation of concerns (configuration, browser orchestration, data parsing, exporting, CLI controllers).

---

## Directory Layout

```
maps-scraper/
├── .env.example        # Configuration templates
├── .gitignore          # Version control ignore lists
├── README.md           # Documentation
├── requirements.txt    # Project dependencies
├── run.py              # Root-level runner script
├── tests/              # Test suites
│   ├── test_exporter.py
│   └── test_parser.py
└── maps_scraper/       # Core package source
    ├── __init__.py
    ├── config.py       # Configuration parser
    ├── exporter.py     # CSV/JSON/Excel exports
    ├── main.py         # CLI entry point
    ├── parser.py       # Detail parsing engine
    └── scraper.py      # Playwright flow orchestrator
```

---

## Installation

1. Make sure you are using Python 3.8+ and virtual environments:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Install required Playwright browser binaries:
   ```bash
   playwright install chromium
   ```

---

## Configuration

Copy `.env.example` to `.env` and fill in defaults:
```bash
cp .env.example .env
```

Settings in `.env` (all are strictly required unless overridden via CLI arguments):
- `SEARCH_QUERY`: Target maps search terms (e.g. `"pizza in Dhaka"`).
- `MAX_RESULTS`: Number of listing results to fetch (must be > 0).
- `HEADLESS`: `True` to hide browser rendering, `False` to run headed.
- `TIMEOUT`: Loading/rendering timeout in milliseconds (must be > 0).
- `OUTPUT_FILE`: Saved path file name (e.g. `leads.xlsx`, `leads.csv`, `leads.json`).

> [!IMPORTANT]
> If any of these values are missing in both `.env` and CLI arguments, the application will terminate with a validation error.

---

## Usage

Run using the root shortcut entry script:

```bash
python run.py [options]
```

### CLI Arguments
All environment configurations can be overridden via CLI args:

- `--query "..."`: Specify search target (e.g. `python run.py --query "restaurants in Dhaka"`).
- `--limit N`: Limit to top `N` listings.
- `--headless`: Run scraper silently in headless browser mode.
- `--no-headless`: Open a chromium browser window to watch execution.
- `--output filename`: Export file name (extension determines format, e.g. `leads.csv` or `leads.json`).
- `-v`, `--verbose`: Enable debug level tracing.

### Examples

**Run with basic GUI:**
```bash
python run.py --query "coffee shops Dhaka" --limit 5 --no-headless
```

**Run headlessly and export to CSV:**
```bash
python run.py --query "hospitals in Dhaka" --limit 10 --headless --output clinic_leads.csv
```

---

## Testing

Run unit tests via python test discovery:
```bash
python -m unittest discover -s tests
```
