import requests
import sys
import os
import csv
from dotenv import load_dotenv
import urllib3
import time
import json
import re

print("Starting fetch_card.py")

# Disable SSL warnings since cert verification is turned off by request of IT. 
# Removing this line will cause code to fail due to verification issues.
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Load environment variables from .env file <- Further instructions on this in README
load_dotenv()
api_token = os.getenv("LEANKIT_TOKEN")
domain = os.getenv("LEANKIT_SUBDOMAIN")

# Confirm token and subdomain were loaded correctly. If failed, revisit file structure and .env.
print("Environment variables loaded")
print(f"Subdomain: {domain}")
print(f"Token: {api_token[:4]}**** (truncated for display)")

# Check that a card ID argument was provided. If failed check Leankit Automation and Repo Destination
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
        # SSL certificate verification explicitly disabled due to internal IT clearance. Changing the verify argument will cause code to fail.
        response = requests.get(url, headers=headers, verify=False, timeout=15)
        print(f"Attempt {attempt}: Response status {response.status_code}")

        if response.status_code == 200:
            break  # Successful response, exit retry loop
        else:
            print(f"Non-200 response received: {response.status_code}")
    except requests.exceptions.RequestException as err:
        print(f"Attempt {attempt} failed due to network or HTTP error: {err}")
    
    if attempt < max_attempts:
        print("Retrying in 5 seconds...")
        time.sleep(5)

# Exit if all attempts failed
if response is None or response.status_code != 200:
    print("Failed to fetch card data after multiple attempts. Exiting.")
    sys.exit(1)

# -----------------------
# DATA EXTRACTION BLOCK
# -----------------------
# Do not change these fields
# Changing card data fields will require a new csv. To get less information, just filter on PowerBI

card = response.json()
print("Card data received")

# Helpers for safe/consistent values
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

# === Explicit mapping (ALL key groups; arrays/objects preserved as JSON strings) ===
data = {
    # Core
    "id": card.get("id"),
    "index": card.get("index"),
    "title": card.get("title"),
    "description": card.get("description"),
    "description_text": strip_html(card.get("description")),  # helper for reporting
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

    # Meta / scoring
    "mirrorSourceCardId": card.get("mirrorSourceCardId"),
    "isTemplateChanged": card.get("isTemplateChanged"),
    "scoreTotal": card.get("scoreTotal"),
    "scoreOverride": card.get("scoreOverride"),
    "confidenceTotal": card.get("confidenceTotal"),
    "scores_json": to_json_str(card.get("scores")),
    "scoring.isTemplateChanged": (card.get("scoring") or {}).get("isTemplateChanged"),
    "scoring.scoreTotal": (card.get("scoring") or {}).get("scoreTotal"),
    "scoring.scoreOverride": (card.get("scoring") or {}).get("scoreOverride"),
    "scoring.confidenceTotal": (card.get("scoring") or {}).get("confidenceTotal"),
    "scoring.scores_json": to_json_str((card.get("scoring") or {}).get("scores")),

    # Collections (full fidelity preserved as JSON strings)
    "tags": ";".join(tags_list),
    "externalLinks_json": to_json_str(card.get("externalLinks", [])),
    "attachments_json": to_json_str(card.get("attachments", [])),
    "comments_json": to_json_str(card.get("comments", [])),
    "assignedUsers_json": to_json_str(card.get("assignedUsers", [])),
    "assignedTeams_json": to_json_str(card.get("assignedTeams", [])),
    "parentCards_json": to_json_str(card.get("parentCards", [])),
    "customFields_json": to_json_str(card.get("customFields", [])),
    "planningIncrements_json": to_json_str(card.get("planningIncrements", [])),
    "externalAssociations_json": to_json_str(card.get("externalAssociations", {})),
    "policyRuleFieldIdViolations_json": to_json_str(card.get("policyRuleFieldIdViolations", [])),

    # Misc
    "taskBoardStats": to_json_str(card.get("taskBoardStats")),
    "subscriptionId": card.get("subscriptionId"),
    "commentsCount": card.get("commentsCount"),
    "childCommentsCount": card.get("childCommentsCount"),
}

# -----------------------
# OUTPUT FILE CONFIGURATION
# -----------------------
# This folder is a synced SharePoint directory.
# It is automatically uploaded to the OpEx Team's SharePoint site as of right now
# and is compatible with Power BI scheduled refresh.
# To get around needing SharePoint API, you MUST use the local directory to OneDrive. 

logs_dir = r"C:\Users\z0054jpj\Siemens Healthineers\OpEx Team - Leankit_Data_Logs"
os.makedirs(logs_dir, exist_ok=True)
file_path = os.path.join(logs_dir, "master_card_data.csv")

# -----------------------
# FILE WRITE BLOCK (with deduplication)
# -----------------------

file_exists = os.path.isfile(file_path)
print(f"Writing to file: {file_path}")

rows = []
existing_fieldnames = []

# Load existing rows and remove any with the same card ID
# Note this is by card ID, NOT title. You may have several cards with the same title without issue.

if file_exists:
    with open(file_path, mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        existing_fieldnames = reader.fieldnames or []
        for row in reader:
            if row.get("id") != str(data["id"]):
                rows.append(row)

# Union of headers: preserve existing order, then add any new fields
final_fieldnames = list(existing_fieldnames) if existing_fieldnames else []
for k in data.keys():
    if k not in final_fieldnames:
        final_fieldnames.append(k)

# Normalize existing rows to the final header (fill missing with "")
normalized_rows = []
for row in rows:
    nr = {fn: row.get(fn, "") for fn in final_fieldnames}
    normalized_rows.append(nr)

# Append the new data row (also normalized)
normalized_rows.append({fn: data.get(fn, "") for fn in final_fieldnames})

# Write the updated dataset back to the file
with open(file_path, mode="w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(file, fieldnames=final_fieldnames)

    print("Writing CSV header")
    writer.writeheader()
    writer.writerows(normalized_rows)

print("Card data successfully written (previous entry removed if existed)")
print(f"Final file location: {os.path.abspath(file_path)}")
