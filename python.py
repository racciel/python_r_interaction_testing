import os
import requests
import sys
from io import StringIO
import csv
import dotenv

dotenv.load_dotenv()

def getGoogleSheet(spreadsheet_id):
    url = f'https://docs.google.com/spreadsheets/d/{spreadsheet_id}/export?format=csv'
    response = requests.get(url)

    if response.status_code != 200:
        print(f'Error downloading Google Sheet {spreadsheet_id}: {response.status_code}')
        sys.exit(1)

    raw_csv = response.content.decode('utf-8')
    input_csv = StringIO(raw_csv)
    reader = csv.DictReader(input_csv)

    rows = list(reader)
    fieldnames = reader.fieldnames

    return fieldnames, rows

spreadsheet_ids = os.getenv("SPREADSHEET_ID").split(",")

outDir = 'data/'
os.makedirs(outDir, exist_ok=True)

all_rows = []
final_fieldnames = None

for sheet_id in spreadsheet_ids:
    sheet_id = sheet_id.strip()
    fieldnames, rows = getGoogleSheet(sheet_id)

    if final_fieldnames is None:
        final_fieldnames = fieldnames

    all_rows.extend(rows)

filtered_rows = []

for row in all_rows:

    category = row.get("product_category", "").strip().lower()

    if category == "electronics":
        continue

    row.pop("internal_margin_flag", None)

    filtered_rows.append(row)

final_fieldnames = [col for col in final_fieldnames if col != "internal_margin_flag"]

combined_filepath = os.path.join(outDir, "combined_sales_2024.csv")

with open(combined_filepath, 'w', encoding='utf-8', newline='') as output_file:
    writer = csv.DictWriter(output_file, fieldnames=final_fieldnames)
    writer.writeheader()
    writer.writerows(filtered_rows)

print(f"Filtered combined dataset saved to: {combined_filepath}")
