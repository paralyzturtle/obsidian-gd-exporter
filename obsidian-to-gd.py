import os
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

# File Paths
VAULT_PATH = r"C:\Users\Katie\OneDrive\Desktop\Obsidian Test Folder"
DRIVE_ROOT_FOLDER = "Obsidian Expor"
CONVERT_TO_GDOCS = True
SKIP_DIRS = {".obsidian", ".trash", ".git"}
SCOPES = ["https://www.googleapis.com/auth/drive.file"]


def authenticate():
    """Handles OAuth2 login and caches token.json for future runs."""
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())
    return build("drive", "v3", credentials=creds)

def escape_drive_query(value):
    """Escapes backslashes and apostrophes for Google Drive query strings."""
    return value.replace("\\", "\\\\").replace("'", "\\'")

def get_or_create_folder(service, name, parent_id=None):
    """Finds an existing folder by name or creates it."""
    escaped_name = escape_drive_query(name)
    query = (
        f"name='{escaped_name}' "
        f"and mimeType='application/vnd.google-apps.folder' "
        f"and trashed=false"
    )
    if parent_id:
        query += f" and '{parent_id}' in parents"

    results = service.files().list(q=query, fields="files(id, name)", pageSize=1).execute()
    files = results.get("files", [])
    if files:
        return files[0]["id"]

    metadata = {
        "name": name,
        "mimeType": "application/vnd.google-apps.folder",
    }
    if parent_id:
        metadata["parents"] = [parent_id]

    folder = service.files().create(body=metadata, fields="id").execute()
    return folder["id"]

def upload_markdown(service, file_path, parent_id):
    """Uploads a markdown file if it doesn't already exist, optionally converting to a Google Doc."""
    file_name = file_path.stem if CONVERT_TO_GDOCS else file_path.name
    escaped_name = escape_drive_query(file_name)

    query = f"name='{escaped_name}' and '{parent_id}' in parents and trashed=false"
    if CONVERT_TO_GDOCS:
        query += " and mimeType='application/vnd.google-apps.document'"
    else:
        query += " and mimeType!='application/vnd.google-apps.folder'"

    existing = service.files().list(q=query, fields="files(id)", pageSize=1).execute()
    if existing.get("files"):
        print(f"Skipped (already exists): {file_path.name}")
        return

    metadata = {"name": file_name, "parents": [parent_id]}
    if CONVERT_TO_GDOCS:
        metadata["mimeType"] = "application/vnd.google-apps.document"

    media = MediaFileUpload(str(file_path), mimetype="text/markdown", resumable=True)
    service.files().create(body=metadata, media_body=media, fields="id").execute()
    print(f"Uploaded: {file_path.name}")


def export_vault():
    service = authenticate()
    root_id = get_or_create_folder(service, DRIVE_ROOT_FOLDER)
    folder_cache = {Path(VAULT_PATH): root_id}

    for current_root, dirs, files in os.walk(VAULT_PATH):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        current_path = Path(current_root)
        parent_id = folder_cache[current_path]

        for d in dirs:
            sub_path = current_path / d
            folder_cache[sub_path] = get_or_create_folder(service, d, parent_id)

        for f in files:
            if f.endswith(".md"):
                upload_markdown(service, current_path / f, parent_id)


if __name__ == "__main__":
    export_vault()