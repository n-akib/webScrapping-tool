import argparse
import asyncio
import logging
import sys
from .config import ScraperConfig
from .scraper import GoogleMapsScraper
from .exporter import export_to_excel, export_to_csv, export_to_json

def setup_logging(verbose: bool = False) -> None:
    """Set up log formatting and logging levels."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        handlers=[logging.StreamHandler(sys.stdout)]
    )

async def main_async() -> None:
    parser = argparse.ArgumentParser(
        description="Google Maps Scraper - Extract business details into structured documents."
    )
    parser.add_argument("--query", type=str, help="Search query (e.g. 'coffee shop Dhaka')")
    parser.add_argument("--limit", type=int, help="Max listings to extract details for")
    parser.add_argument("--headless", action="store_true", help="Run browser in headless mode")
    parser.add_argument("--no-headless", action="store_false", dest="headless", help="Run browser in windowed (headed) mode")
    parser.add_argument("--timeout", type=int, help="Playwright navigation timeout in ms")
    parser.add_argument("--output", type=str, help="Output filename (e.g. leads.xlsx, leads.csv, leads.json)")
    parser.add_argument("-v", "--verbose", action="store_true", help="Enable verbose/debug logs")
    
    # Set default headed behavior based on CLI parser fallback (default: headed if not specified)
    parser.set_defaults(headless=None)

    args = parser.parse_args()
    
    # Initialize basic logging
    setup_logging(args.verbose)

    # Resolve configuration hierarchy (CLI args override env vars)
    config = ScraperConfig()
    if args.query:
        config.search_query = args.query
    if args.limit is not None:
        config.max_results = args.limit
    if args.headless is not None:
        config.headless = args.headless
    if args.timeout is not None:
        config.timeout = args.timeout
    if args.output:
        config.output_file = args.output

    try:
        config.validate()
    except ValueError as e:
        logging.error(f"Configuration Error: {e}")
        sys.exit(1)

    logging.info(f"Initialized Config: Query='{config.search_query}', Max Results={config.max_results}, Headless={config.headless}, Output='{config.output_file}'")

    scraper = GoogleMapsScraper(config)
    leads = await scraper.run()

    if not leads:
        logging.warning("No leads were scraped. Output file will not be generated.")
        return

    # Determine format from extension
    filename = config.output_file.lower()
    if filename.endswith(".csv"):
        export_to_csv(leads, config.output_file)
    elif filename.endswith(".json"):
        export_to_json(leads, config.output_file)
    else:
        # Default to Excel
        export_to_excel(leads, config.output_file)

def main() -> None:
    try:
        asyncio.run(main_async())
    except KeyboardInterrupt:
        logging.info("Scraper stopped by user (Ctrl+C).")
        sys.exit(0)

if __name__ == "__main__":
    main()
