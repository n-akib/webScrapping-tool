import os
import unittest
import tempfile
import json
import csv
from openpyxl import load_workbook
from maps_scraper.exporter import export_to_excel, export_to_csv, export_to_json

class TestExporter(unittest.TestCase):
    def setUp(self):
        self.sample_data = [
            {"Name": "Test Shop", "Rating": "4.5", "Address": "Road 1", "Phone": "123", "Website": "http://test.com"},
            {"Name": "Cafe X", "Rating": "5.0", "Address": "Road 2", "Phone": "456", "Website": "http://cafex.com"}
        ]
        self.temp_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_export_to_excel(self):
        filepath = os.path.join(self.temp_dir.name, "leads.xlsx")
        export_to_excel(self.sample_data, filepath)
        
        self.assertTrue(os.path.exists(filepath))
        wb = load_workbook(filepath)
        ws = wb.active
        
        # Verify headers
        headers = [cell.value for cell in ws[1]]
        self.assertEqual(headers, ["Name", "Rating", "Address", "Phone", "Website"])

        # Verify data
        self.assertEqual(ws.cell(row=2, column=1).value, "Test Shop")
        self.assertEqual(ws.cell(row=3, column=1).value, "Cafe X")

    def test_export_to_csv(self):
        filepath = os.path.join(self.temp_dir.name, "leads.csv")
        export_to_csv(self.sample_data, filepath)
        
        self.assertTrue(os.path.exists(filepath))
        with open(filepath, mode="r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            rows = list(reader)
            self.assertEqual(len(rows), 2)
            self.assertEqual(rows[0]["Name"], "Test Shop")

    def test_export_to_json(self):
        filepath = os.path.join(self.temp_dir.name, "leads.json")
        export_to_json(self.sample_data, filepath)
        
        self.assertTrue(os.path.exists(filepath))
        with open(filepath, mode="r", encoding="utf-8") as f:
            data = json.load(f)
            self.assertEqual(len(data), 2)
            self.assertEqual(data[0]["Name"], "Test Shop")

if __name__ == "__main__":
    unittest.main()
