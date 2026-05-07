# ============================================================
#  GMAIL ORGANIZER — Move Emails by Subject Keyword
# ============================================================
#
#  WHAT THIS DOES:
#   Connects to your Gmail account, searches for emails whose
#   subject line contains a keyword you choose, and moves them
#   into a Gmail label (folder) automatically. If the label
#   doesn't exist yet, it creates it for you.
#
#  SETUP (do these steps once before running):
#
#   STEP 1 — Install the required library:
#     pip install google-auth-oauthlib google-auth-httplib2 google-api-python-client
#
#   STEP 2 — Enable the Gmail API and get your credentials file:
#     1. Go to https://console.cloud.google.com/
#     2. Create a new project (or use an existing one)
#     3. Go to "APIs & Services" > "Library"
#     4. Search for "Gmail API" and click Enable
#     5. Go to "APIs & Services" > "Credentials"
#     6. Click "Create Credentials" > "OAuth client ID"
#     7. Choose "Desktop app" as the application type
#     8. Download the file and rename it to: credentials.json
#     9. Place credentials.json in the SAME folder as this script
#
#   STEP 3 — Run the script:
#     python gmail_organizer.py
#
#     The first time you run it, a browser window will open
#     asking you to log in to Google and grant permission.
#     After that it saves a token.json file so you stay logged in.
#
# ============================================================

import os
import json
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# ── SETTINGS — change these to whatever you need ────────────

KEYWORD        = "Invoice"          # subject line keyword to search for (case-insensitive)
LABEL_NAME     = "Invoices"         # Gmail label (folder) to move matching emails into
MAX_EMAILS     = 50                 # maximum number of emails to process in one run
MARK_AS_READ   = False              # set to True if you also want to mark moved emails as read

# ── FILE PATHS ───────────────────────────────────────────────

CREDENTIALS_FILE = "credentials.json"   # downloaded from Google Cloud Console
TOKEN_FILE       = "token.json"         # auto-created after first login — do not delete

# Gmail API permission scope — "modify" lets us read, label, and move emails
SCOPES = ["https://www.googleapis.com/auth/gmail.modify"]


# ── FUNCTION 1 ───────────────────────────────────────────────
# Handles login and returns an authenticated Gmail service object.
# On first run it opens a browser window for you to log in.
# After that it uses the saved token.json to stay logged in.

def get_gmail_service():
    creds = None

    # load saved login token if it exists
    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    # if no valid token, ask the user to log in
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CREDENTIALS_FILE):
                print(f"\n  ERROR: '{CREDENTIALS_FILE}' not found.")
                print("  Please follow the setup steps at the top of this file.\n")
                return None
            flow = InstalledAppFlow.from_client_secrets_file(CREDENTIALS_FILE, SCOPES)
            creds = flow.run_local_server(port=0)

        # save the token so we don't need to log in again next time
        with open(TOKEN_FILE, "w") as token:
            token.write(creds.to_json())

    return build("gmail", "v1", credentials=creds)


# ── FUNCTION 2 ───────────────────────────────────────────────
# Looks for an existing Gmail label by name.
# Returns the label's ID if found, or None if it doesn't exist.

def find_label(service, name):
    results = service.users().labels().list(userId="me").execute()
    labels = results.get("labels", [])

    for label in labels:
        if label["name"].lower() == name.lower():
            return label["id"]

    return None   # label not found


# ── FUNCTION 3 ───────────────────────────────────────────────
# Creates a new Gmail label and returns its ID.

def create_label(service, name):
    label_body = {
        "name": name,
        "labelListVisibility": "labelShow",       # show in sidebar
        "messageListVisibility": "show"           # show in message list
    }
    new_label = service.users().labels().create(userId="me", body=label_body).execute()
    print(f"  Created new label: '{name}'")
    return new_label["id"]


# ── FUNCTION 4 ───────────────────────────────────────────────
# Searches Gmail for emails whose subject contains the keyword.
# Returns a list of message objects (each has an "id" field).

def search_emails(service, keyword, max_results):
    # Gmail search query — same syntax as the Gmail search bar
    query = f"subject:{keyword}"

    results = service.users().messages().list(
        userId="me",
        q=query,
        maxResults=max_results
    ).execute()

    messages = results.get("messages", [])
    return messages


# ── FUNCTION 5 ───────────────────────────────────────────────
# Gets the subject line of a single email by its ID.
# Used so we can print a helpful summary while the script runs.

def get_subject(service, message_id):
    msg = service.users().messages().get(
        userId="me",
        id=message_id,
        format="metadata",
        metadataHeaders=["Subject"]
    ).execute()

    headers = msg.get("payload", {}).get("headers", [])
    for header in headers:
        if header["name"] == "Subject":
            return header["value"]

    return "(no subject)"


# ── FUNCTION 6 ───────────────────────────────────────────────
# Moves a single email into the target label.
# "Moving" in Gmail = adding the target label + removing INBOX label.
# Optionally marks the email as read too.

def move_email(service, message_id, target_label_id, mark_as_read):
    labels_to_add    = [target_label_id]
    labels_to_remove = ["INBOX"]

    if mark_as_read:
        labels_to_remove.append("UNREAD")

    service.users().messages().modify(
        userId="me",
        id=message_id,
        body={
            "addLabelIds": labels_to_add,
            "removeLabelIds": labels_to_remove
        }
    ).execute()


# ── MAIN FUNCTION ─────────────────────────────────────────────
# Ties everything together and runs the full organizer.

def main():
    print("\n" + "=" * 50)
    print("  GMAIL ORGANIZER")
    print("=" * 50)
    print(f"  Keyword : '{KEYWORD}'")
    print(f"  Label   : '{LABEL_NAME}'")
    print(f"  Limit   : {MAX_EMAILS} emails")
    print("=" * 50 + "\n")

    # step 1 — log in to Gmail
    print("Connecting to Gmail...")
    service = get_gmail_service()
    if service is None:
        return   # stop if login failed

    print("  Connected successfully.\n")

    # step 2 — find or create the target label
    print(f"Looking for label '{LABEL_NAME}'...")
    label_id = find_label(service, LABEL_NAME)

    if label_id:
        print(f"  Found existing label: '{LABEL_NAME}'\n")
    else:
        print(f"  Label not found — creating it now...")
        label_id = create_label(service, LABEL_NAME)
        print()

    # step 3 — search for matching emails
    print(f"Searching for emails with '{KEYWORD}' in the subject...")
    messages = search_emails(service, KEYWORD, MAX_EMAILS)

    if not messages:
        print(f"  No emails found with '{KEYWORD}' in the subject. Nothing to do!\n")
        return

    print(f"  Found {len(messages)} email(s) to move.\n")

    # step 4 — move each email
    moved    = 0
    skipped  = 0

    for msg in messages:
        message_id = msg["id"]

        try:
            subject = get_subject(service, message_id)
            move_email(service, message_id, label_id, MARK_AS_READ)
            print(f"  Moved: {subject[:60]}{'...' if len(subject) > 60 else ''}")
            moved += 1

        except HttpError as e:
            print(f"  Skipped (error): {e}")
            skipped += 1

    # step 5 — print summary
    print("\n" + "=" * 50)
    print(f"  Done!  Moved: {moved}  |  Skipped: {skipped}")
    print("=" * 50 + "\n")


# run the script
if __name__ == "__main__":
    main()
