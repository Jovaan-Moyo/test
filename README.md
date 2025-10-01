# LeanKit Card Fetcher Automation

## Overview

This repository automates the extraction of LeanKit card data for archival and Power BI reporting.  
It consists of:

- **`fetch_card.py`** – Python script to pull card data from LeanKit API and write to a CSV log (deduplicated).  
- **GitHub Actions workflow (`fetch_leankit_card.yml`)** – Automates running the script when a card moves into a target lane or when manually triggered.  
- **Local/SharePoint sync integration** – Ensures the CSV is stored in a folder synced with SharePoint for Power BI scheduled refresh without requiring SharePoint API calls.

---

## How It Works

1. **LeanKit Automation Trigger:**  
   - A LeanKit card enters a specified lane and triggers a `repository_dispatch` event to this repo with the card ID.  
   - Alternatively, you can manually trigger this workflow in GitHub Actions and specify the `card_id` input.

2. **GitHub Action runs:**  
   - Uses a **self-hosted Windows runner** (with access to OneDrive-synced SharePoint folder).  
   - Resolves the card ID from the payload or manual input.  
   - Calls the Python script `fetch_card.py` with the card ID.

3. **Python script fetches card data:**  
   - Pulls card information using LeanKit API (Bearer token auth).  
   - Writes data to `card_data.csv` in the local synced folder.  
   - Deduplicates entries (removes old data for that card ID before writing).  
   - Power BI reads this file directly via SharePoint sync.

---

## Requirements

### 3.1 Python
- Python 3.x installed.
- Required libraries:
  ```bash
  pip install requests python-dotenv
  ```

### 3.2 Environment Variables
Create a `.env` file in the repository root with:
```
LEANKIT_SUBDOMAIN=your-leankit-subdomain
LEANKIT_TOKEN=your-leankit-api-token
```
*(Token must have board read permissions.)*

---

## Folder Structure

Expected repository and sync structure:

```
project-root/
│
├── fetch_card.py
├── fetch_leankit_card.yml
├── .env                  # API credentials (not committed to repo)
├── README.md
└── SharePoint Sync Folder/
    └── card_data.csv     # Output log file used by Power BI
```

The script is hardcoded to write to:
```
C:\Users\<USERNAME>\Siemens Healthineers\OpEx Team - Leankit_Data_Logs
```
This folder **must** be:
- The locally synced OneDrive folder tied to your OpEx Team’s SharePoint site.
- Accessible by the self-hosted GitHub runner.

*(If SharePoint API credentials are available in future, you can remove this dependency and write directly to SharePoint.)*

---

## Usage

### 5.1 Manual Trigger
From GitHub Actions UI:
1. Navigate to the workflow **Fetch LeanKit Card**.
2. Click **Run workflow** → enter `card_id` → run.
3. The job will fetch card data and write/update `card_data.csv`.

### 5.2 Automatic Trigger
- Configure LeanKit Board Automation:
  - "When a card enters lane `<Target Lane>` → Trigger GitHub Action"  
  - Pass card ID in `client_payload.card.id`.

### 5.3 Local Test (outside GitHub)
```bash
python fetch_card.py <CARD_ID>
```
*(Requires `.env` and valid local folder path.)*

---

## 6️⃣ Reusing in Other Settings

1. Update `.env` with:
   ```
   LEANKIT_SUBDOMAIN=<NewSubdomain>
   LEANKIT_TOKEN=<NewToken>
   ```
2. Update `logs_dir` path in `fetch_card.py` to point to:
   - Another SharePoint-synced folder, **OR**
   - A local path (if using SharePoint API upload later, this will change).
3. Ensure self-hosted runner has:
   - Python 3.x installed.
   - Access to the target output directory.
   - Proper permissions for repo and local folder.
4. (Optional) If using SharePoint API:
   - Replace the file write block with an API PUT request.
   - GitHub runner no longer needs local OneDrive folder access.

---

## Known Limitations

- **SSL verification disabled**: Due to internal IT restrictions. Do not enable unless cert trust chain is fixed.
- **Hardcoded logs_dir**: Must be changed manually for other environments.
- **No SharePoint API push**: Requires manual OneDrive sync on the runner.
- **No recovery on partial file writes**: Rare, but power loss during write may corrupt CSV.

---

## Future Enhancements

- Add SharePoint API integration to remove reliance on local runners.
- Configurable output folder via `.env` instead of hardcoded path.
- Extend retry and backoff logic for more robust network handling.

