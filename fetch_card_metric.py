import requests
import sys
import os
import csv
from dotenv import load_dotenv
import urllib3
import time
import json
import re
from datetime import datetime

print("Starting fetch_card_metrics.py")

# Disable SSL warnings since cert verification is turned off by request of IT.
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Load environment variables
load_dotenv()
api_token = os.getenv("LEANKIT_TOKEN")
domain = os.getenv("LEANKIT_SUBDOMAIN")

print("Environment variables loaded")
print(f"Subdomain: {domain}")
print(f"Token: {api_token[:4]}**** (truncated for display)")

if len(sys.argv) < 2:
    print("Missing card ID argument")
    sys.exit(1)

card_id = sys.argv[1]
url = f"https://{domain}.leankit.com/io/card/{card_id}"

headers = {
    'Authorization': f'Bearer {api_token}',
    'Content-Type': 'application/json'
}

print(f"Requesting card data for: {card_id}")

# -----------------------
# API REQUEST BLOCK with RETRY
# -----------------------

max_attempts = 3
response = None

for attempt in range(1, max_attempts + 1):
    try:
        response = requests.get(url, headers=headers, verify=False, timeout=15)
        print(f"Attempt {attempt}: Response status {response.status_code}")

        if response.status_code == 200:
            break
        else:
            print(f"Non-200 response received: {response.status_code}")
    except requests.exceptions.RequestException as err:
        print(f"Attempt {attempt} failed due to network or HTTP error: {err}")
    
    if attempt < max_attempts:
        print("Retrying in 5 seconds...")
        time.sleep(5)

if response is None or response.status_code != 200:
    print("Failed to fetch card data after multiple attempts. Exiting.")
    sys.exit(1)

# -----------------------
# DATA EXTRACTION BLOCK
# -----------------------

card = response.json()
print("Card data received")

def strip_html(text):
    if not isinstance(text, str):
        return text
    return re.sub(r"<[^>]*>", "", text)

def to_json_str(val):
    try:
        return json.dumps(val, ensure_ascii=False)
    except Exception:
        return ""

tags_list = card.get("tags", []) or []

data = {
    # Core
    "id": card.get("id"),
    "index": card.get("index"),
    "title": card.get("title"),
    "description_text": strip_html(card.get("description")),
    "color": card.get("color"),
    "iconPath": card.get("iconPath"),
    "version": card.get("version"),
    "priority": card.get("priority"),
    "size": card.get("size"),

    # Dates
    "createdOn": card.get("createdOn"),
    "updatedOn": card.get("updatedOn"),
    "movedOn": card.get("movedOn"),
    "plannedStart": card.get("plannedStart"),
    "plannedFinish": card.get("plannedFinish"),
    "actualStart": card.get("actualStart"),
    "actualFinish": card.get("actualFinish"),
    "archivedOn": card.get("archivedOn"),

    # Status / blocking
    "blockedStatus.isBlocked": (card.get("blockedStatus") or {}).get("isBlocked"),
    "blockedStatus.reason": (card.get("blockedStatus") or {}).get("reason"),
    "blockedStatus.date": (card.get("blockedStatus") or {}).get("date"),

    # People
    "createdBy": (card.get("createdBy") or {}).get("fullName"),
    "updatedBy": (card.get("updatedBy") or {}).get("fullName"),
    "createdBy.id": (card.get("createdBy") or {}).get("id"),
    "createdBy.emailAddress": (card.get("createdBy") or {}).get("emailAddress"),
    "createdBy.avatar": (card.get("createdBy") or {}).get("avatar"),
    "updatedBy.id": (card.get("updatedBy") or {}).get("id"),
    "updatedBy.emailAddress": (card.get("updatedBy") or {}).get("emailAddress"),
    "updatedBy.avatar": (card.get("updatedBy") or {}).get("avatar"),
    "movedBy.id": (card.get("movedBy") or {}).get("id"),
    "movedBy.emailAddress": (card.get("movedBy") or {}).get("emailAddress"),
    "movedBy.fullName": (card.get("movedBy") or {}).get("fullName"),
    "movedBy.avatar": (card.get("movedBy") or {}).get("avatar"),

    # Board
    "board.id": (card.get("board") or {}).get("id"),
    "board.title": (card.get("board") or {}).get("title"),
    "board.version": (card.get("board") or {}).get("version"),
    "board.isArchived": (card.get("board") or {}).get("isArchived"),

    # Lane
    "lane.id": (card.get("lane") or {}).get("id"),
    "lane.title": (card.get("lane") or {}).get("title"),
    "lane.description": (card.get("lane") or {}).get("description"),
    "lane.cardLimit": (card.get("lane") or {}).get("cardLimit"),
    "lane.index": (card.get("lane") or {}).get("index"),
    "lane.laneClassType": (card.get("lane") or {}).get("laneClassType"),
    "lane.laneType": (card.get("lane") or {}).get("laneType"),
    "lane.orientation": (card.get("lane") or {}).get("orientation"),
    "lane.cardStatus": (card.get("lane") or {}).get("cardStatus"),
    "lane.taskBoard": to_json_str((card.get("lane") or {}).get("taskBoard")),

    # Type
    "type.id": (card.get("type") or {}).get("id"),
    "type.title": (card.get("type") or {}).get("title"),
    "type.cardColor": (card.get("type") or {}).get("cardColor"),

    # Custom Icon / Labels
    "customIcon.id": (card.get("customIcon") or {}).get("id"),
    "customIcon.title": (card.get("customIcon") or {}).get("title"),
    "customIcon.cardColor": (card.get("customIcon") or {}).get("cardColor"),
    "customIcon.iconColor": (card.get("customIcon") or {}).get("iconColor"),
    "customIcon.iconName": (card.get("customIcon") or {}).get("iconName"),
    "customIcon.iconPath": (card.get("customIcon") or {}).get("iconPath"),
    "customIcon.policy": (card.get("customIcon") or {}).get("policy"),
    "customIconLabel": card.get("customIconLabel"),

    # Custom ID
    "customId.value": (card.get("customId") or {}).get("value"),
    "customId.prefix": (card.get("customId") or {}).get("prefix"),
    "customId.url": (card.get("customId") or {}).get("url"),

    # Extraction metadata
    "extractedOn": datetime.utcnow().isoformat()
}

# -----------------------
# OUTPUT FILE CONFIGURATION
# -----------------------

logs_dir = r"C:\Users\z0054jpj\Siemens Healthineers\OpEx Team - Leankit_Data_Logs"
os.makedirs(logs_dir, exist_ok=True)
file_path = os.path.join(logs_dir, "metrics_card_data.csv")

# -----------------------
# FILE WRITE BLOCK (append only)
# -----------------------

file_exists = os.path.isfile(file_path)
print(f"Appending to file: {file_path}")

with open(file_path, mode="a", newline="", encoding="utf-8") as file:
    writer = None

    if not file_exists:
        # Create file with header
        writer = csv.DictWriter(file, fieldnames=list(data.keys()))
        writer.writeheader()
    else:
        # Append mode: ensure header consistency
        writer = csv.DictWriter(file, fieldnames=list(data.keys()))

    writer.writerow(data)

print("Card snapshot successfully appended")
print(f"Final file location: {os.path.abspath(file_path)}")
