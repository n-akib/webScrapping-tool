import csv
import json
import logging
from typing import List, Dict, Any
from openpyxl import Workbook

logger = logging.getLogger(__name__)

def export_to_excel(data: List[Dict[str, Any]], filepath: str) -> None:
    """Export a list of dicts to an Excel spreadsheet."""
    if not data:
        logger.warning("No data to export.")
        return

    wb = Workbook()
    ws = wb.active
    ws.title = "Leads"

    # Get headers from the first dictionary keys
    headers = list(data[0].keys())
    ws.append(headers)

    for item in data:
        ws.append([item.get(h, "") for h in headers])

    wb.save(filepath)
    logger.info(f"Saved {len(data)} leads to Excel: {filepath}")

def export_to_csv(data: List[Dict[str, Any]], filepath: str) -> None:
    """Export a list of dicts to a CSV file."""
    if not data:
        logger.warning("No data to export.")
        return

    headers = list(data[0].keys())
    with open(filepath, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(data)
    logger.info(f"Saved {len(data)} leads to CSV: {filepath}")

def export_to_json(data: List[Dict[str, Any]], filepath: str) -> None:
    """Export a list of dicts to a JSON file."""
    with open(filepath, mode="w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)
    logger.info(f"Saved {len(data)} leads to JSON: {filepath}")
