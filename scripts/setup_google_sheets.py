"""
setup_google_sheet.py
─────────────────────
Run this ONCE to create the "Email Log" sheet with correct headers
inside your Google Spreadsheet.

Requirements:
    pip install google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client

Usage:
    python scripts/setup_google_sheet.py

The script reads GOOGLE_SHEETS_ID from your .env file.
"""

import os
import sys

# ── Try to load .env ──────────────────────────────────────────────────────────
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # If python-dotenv not installed, env vars must be set manually

# ── Google Sheets API ─────────────────────────────────────────────────────────
try:
    from google.oauth2 import service_account
    from googleapiclient.discovery import build
except ImportError:
    print("❌  Missing dependencies. Run:")
    print("    pip install google-auth google-auth-httplib2 google-api-python-client")
    sys.exit(1)


SPREADSHEET_ID = os.getenv("GOOGLE_SHEETS_ID")
SHEET_NAME     = "Email Log"
HEADERS = [
    "Timestamp",
    "Sender",
    "Subject",
    "Category",
    "Priority Score",
    "Summary",
    "Received At",
    "Message ID",
]

# Color coding for the header row (blue background, white text)
HEADER_FORMAT = {
    "backgroundColor": {"red": 0.26, "green": 0.52, "blue": 0.96},
    "textFormat":      {"bold": True, "foregroundColor": {"red": 1, "green": 1, "blue": 1}},
    "horizontalAlignment": "CENTER",
}


def get_service():
    """
    Builds a Sheets service using a service account JSON key.
    Set GOOGLE_SERVICE_ACCOUNT_JSON env var to the path of your key file,
    OR place it at credentials/service_account.json
    """
    key_path = (
        os.getenv("GOOGLE_SERVICE_ACCOUNT_JSON")
        or os.path.join(os.path.dirname(__file__), "..", "credentials", "service_account.json")
    )

    if not os.path.exists(key_path):
        print(f"❌  Service account key not found at: {key_path}")
        print("    Download it from Google Cloud Console → Service Accounts → Keys.")
        print("    See README.md → Step 5 for instructions.")
        sys.exit(1)

    creds = service_account.Credentials.from_service_account_file(
        key_path,
        scopes=["https://www.googleapis.com/auth/spreadsheets"],
    )
    return build("sheets", "v4", credentials=creds)


def sheet_exists(service, name):
    meta = service.spreadsheets().get(spreadsheetId=SPREADSHEET_ID).execute()
    return any(s["properties"]["title"] == name for s in meta["sheets"])


def create_sheet(service):
    body = {"requests": [{"addSheet": {"properties": {"title": SHEET_NAME}}}]}
    service.spreadsheets().batchUpdate(spreadsheetId=SPREADSHEET_ID, body=body).execute()
    print(f"✅  Sheet '{SHEET_NAME}' created.")


def write_headers(service):
    range_ = f"{SHEET_NAME}!A1"
    body   = {"values": [HEADERS]}
    service.spreadsheets().values().update(
        spreadsheetId=SPREADSHEET_ID,
        range=range_,
        valueInputOption="RAW",
        body=body,
    ).execute()
    print(f"✅  Headers written: {HEADERS}")


def format_headers(service):
    # Get sheet ID
    meta = service.spreadsheets().get(spreadsheetId=SPREADSHEET_ID).execute()
    sheet_id = next(
        s["properties"]["sheetId"]
        for s in meta["sheets"]
        if s["properties"]["title"] == SHEET_NAME
    )

    requests = [
        # Format header row
        {
            "repeatCell": {
                "range": {
                    "sheetId": sheet_id,
                    "startRowIndex": 0,
                    "endRowIndex": 1,
                    "startColumnIndex": 0,
                    "endColumnIndex": len(HEADERS),
                },
                "cell":   {"userEnteredFormat": HEADER_FORMAT},
                "fields": "userEnteredFormat(backgroundColor,textFormat,horizontalAlignment)",
            }
        },
        # Freeze header row
        {
            "updateSheetProperties": {
                "properties": {
                    "sheetId": sheet_id,
                    "gridProperties": {"frozenRowCount": 1},
                },
                "fields": "gridProperties.frozenRowCount",
            }
        },
        # Auto-resize columns
        {
            "autoResizeDimensions": {
                "dimensions": {
                    "sheetId":    sheet_id,
                    "dimension":  "COLUMNS",
                    "startIndex": 0,
                    "endIndex":   len(HEADERS),
                }
            }
        },
    ]

    service.spreadsheets().batchUpdate(
        spreadsheetId=SPREADSHEET_ID,
        body={"requests": requests},
    ).execute()
    print("✅  Headers formatted (blue background, frozen row, auto-sized).")


def main():
    if not SPREADSHEET_ID:
        print("❌  GOOGLE_SHEETS_ID not set. Check your .env file.")
        sys.exit(1)

    print(f"📊  Setting up Google Sheet: {SPREADSHEET_ID}")
    service = get_service()

    if sheet_exists(service, SHEET_NAME):
        print(f"ℹ️   Sheet '{SHEET_NAME}' already exists — skipping creation.")
    else:
        create_sheet(service)

    write_headers(service)
    format_headers(service)

    print("\n🎉  Google Sheet is ready! You can now run the n8n pipeline.")
    print(f"    https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit")


if __name__ == "__main__":
    main()