import os
from dataclasses import dataclass
from dotenv import load_dotenv

# Load local environment file if exists
load_dotenv()

@dataclass
class ScraperConfig:
    search_query: str = ""
    max_results: int = 0
    headless: bool = False
    timeout: int = 0
    output_file: str = ""

    def __post_init__(self):
        # Pull values directly from environment without fallback values
        self.search_query = os.getenv("SEARCH_QUERY", "")
        
        max_results_env = os.getenv("MAX_RESULTS")
        if max_results_env is not None:
            try:
                self.max_results = int(max_results_env)
            except ValueError:
                self.max_results = 0

        headless_env = os.getenv("HEADLESS")
        if headless_env is not None:
            self.headless = headless_env.lower() in ("true", "1", "yes")

        timeout_env = os.getenv("TIMEOUT")
        if timeout_env is not None:
            try:
                self.timeout = int(timeout_env)
            except ValueError:
                self.timeout = 0

        self.output_file = os.getenv("OUTPUT_FILE", "")

    def validate(self) -> None:
        """Ensure all required environment settings are loaded and valid."""
        missing = []
        if not self.search_query.strip():
            missing.append("SEARCH_QUERY")
        if self.max_results <= 0:
            missing.append("MAX_RESULTS (must be greater than 0)")
        if self.timeout <= 0:
            missing.append("TIMEOUT (must be greater than 0)")
        if not self.output_file.strip():
            missing.append("OUTPUT_FILE")

        if missing:
            raise ValueError(
                f"Missing or invalid configurations: {', '.join(missing)}. "
                "Please configure them in your .env file or override them via CLI options."
            )
