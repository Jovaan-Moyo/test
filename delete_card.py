import csv
import sys
import os

print("Starting delete_card.py")

if len(sys.argv) < 2:
    print("Missing card ID argument")
    sys.exit(1)

card_id = sys.argv[1]

logs_dir = r"C:\Users\z0054jpj\Siemens Healthineers\OpEx Team - Leankit_Data_Logs"
file_path = os.path.join(logs_dir, "card_data.csv")

if not os.path.isfile(file_path):
    print("CSV file does not exist. Nothing to delete.")
    sys.exit(0)

rows = []
deleted = False

# Read and filter out the deleted card
with open(file_path, mode="r", newline="", encoding="utf-8") as file:
    reader = csv.DictReader(file)
    for row in reader:
        if row["id"] != card_id:
            rows.append(row)
        else:
            deleted = True

# Rewrite without the deleted card
with open(file_path, mode="w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=reader.fieldnames)
    writer.writeheader()
    writer.writerows(rows)

if deleted:
    print(f"Card {card_id} removed from CSV.")
else:
    print(f"Card {card_id} not found in CSV. Nothing removed.")
