# Python Gmail Organizer

A Python script that connects to your Gmail account, finds emails whose
subject line contains a keyword you choose, and moves them into a Gmail label
(folder) automatically. If the label doesn't exist, the script creates it for you.

Useful for cleaning up recurring clutter — invoices, receipts, newsletters,
shipping notifications, anything with a predictable subject line.

## Features

- Search by any keyword in the subject line (case-insensitive)
- Auto-creates the destination label if it doesn't already exist
- Optionally marks moved emails as read
- Configurable batch size — process a few emails or hundreds in one run
- Prints a clear summary of what was moved and what was skipped

## Requirements

- Python 3.8 or newer
- A Google account
- The following Python packages:
  ```
  pip install google-auth-oauthlib google-auth-httplib2 google-api-python-client
  ```

## Setup

### 1. Get your Google API credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project (or use an existing one)
3. Navigate to **APIs & Services → Library**, search for **Gmail API**, and click **Enable**
4. Go to **APIs & Services → OAuth consent screen** and configure it:
   - User type: **External**
   - Fill in app name, support email, and developer email
   - Under **Test users**, add the Gmail address you want the script to organize
5. Go to **APIs & Services → Credentials**
6. Click **Create Credentials → OAuth client ID**
7. Choose **Desktop app** as the application type
8. Download the resulting JSON file and rename it to `credentials.json`
9. Place `credentials.json` in the same folder as `gmail_organizer.py`

### 2. Run the script

```bash
python gmail_organizer.py
```

The first time you run it, a browser window will open asking you to log in
to Google and grant permission. After login, a `token.json` file is saved
locally so you stay signed in for future runs.

> You may see a "Google hasn't verified this app" warning. This is expected
> for personal scripts. Click **Advanced → Go to (unsafe)** to continue.

## Configuration

Open `gmail_organizer.py` and edit the settings at the top of the file:

| Setting | Description | Default |
|---|---|---|
| `KEYWORD` | Subject line keyword to search for | `"Invoice"` |
| `LABEL_NAME` | Gmail label to move matching emails into | `"Invoices"` |
| `MAX_EMAILS` | Maximum emails to process per run | `50` |
| `MARK_AS_READ` | Whether to mark moved emails as read | `False` |

## Security

**Never commit `credentials.json` or `token.json` to version control.**
They grant access to your Gmail account. The included `.gitignore` excludes
them automatically.

If either file is ever leaked, revoke the credentials immediately at
[Google Cloud Console → Credentials](https://console.cloud.google.com/apis/credentials).

## How it works

The script uses the Gmail API's `gmail.modify` scope. "Moving" an email in
Gmail is really applying a label and removing the `INBOX` label — that's all
this script does. No emails are deleted at any point.

## License

MIT — feel free to use, modify, and share.
