# Obsidian to Google Drive exporter

A Python script that exports markdown files from my Obsidian vault to Google Drive. It could be used for any markdown files or folder system, not just Obsidian. The program preserves folder structure, converts `.md` notes into Google Docs, and avoids duplicating existing files.

## Features

- **Preserves folder structure:** Recreates vault structure inside Drive.
- **Google Docs conversion:** Upload notes as editable Google Docs or optionally keep as `.md` files.
- **Skips duplicates:** Checks the Drive folder before uploading so re-runs skip pre-existing notes.
- **Updates existing files:** Can update files that were modified in Obsidian and sync to GDrive.
- **Handles special characters:** Folder/file names like `Katie's Notes` won't crash the run.
- **Ignores internal vault folders:** Skips `.obsidian`, `.trash`, and `.git`.
- **Least-privilege OAuth 2.0:** Uses `drive.file` scope, limiting access to files and folders created by the script.

## Prerequisites

- **Python 3**
- **Google account** and access to [Google Cloud Console](https://console.cloud.google.com/)
- Python libraries:

```bash
pip install google-api-python-client google-auth-oauthlib
```

## Google Cloud OAuth Setup

1. Create a new project in [Google Cloud Console](https://console.cloud.google.com/)
2. Open **APIs & Services → Library**, search for **Google Drive API**, and click **Enable**.
3. Open **Google Auth Platform → Data Access** and set non-sensitive scope to `https://www.googleapis.com/auth/drive.file`.
5. Open **Google Auth Platform → Clients** *(older menus: **APIs & Services → Credentials**)*, click **+ Create client**, and select **Desktop app** to create OAuth credientials.
6. Download the JSON file, and place it with the script.

## Configuration

Update the configuration:

```python
VAULT_PATH = r"/path/to/your/obsidian/vault"  # Windows example: r"C:\Users\You\Documents\MyVault"
DRIVE_ROOT_FOLDER = "Obsidian Export"
CONVERT_TO_GDOCS = True  # Set to False to keep raw .md files
SKIP_DIRS = {".obsidian", ".trash", ".git"}
SCOPES = ["[https://www.googleapis.com/auth/drive.file](https://www.googleapis.com/auth/drive.file)"]
```

## Usage

### Run from the Terminal

Run the script from inside the folder containing `credentials.json`:

```bash
python your_script_name.py
```

On the first run, a browser window opens to authenticate your Google account and caches the session in `token.json` for future runs.

### Run Desktop Shortcut

Save the following as `export.bat` in the project folder:

```bat
@echo off
cd /d "%~dp0"

set "SCRIPT=your_script_name.py"
set "LOG=%~dp0last_sync.log"
set "PYTHONIOENCODING=utf-8"

python "%SCRIPT%" > "%LOG%" 2>&1
set "EXITCODE=%ERRORLEVEL%"

if not "%EXITCODE%"=="0" (
    powershell -NoProfile -Command "$msg = 'Sync failed (exit code ' + $env:EXITCODE + '). Check last_sync.log for details.'; (New-Object -ComObject WScript.Shell).Popup($msg, 0, 'Obsidian Export Failed', 16) | Out-Null"
    notepad "%LOG%"
    exit /b %EXITCODE%
)

powershell -NoProfile -Command "$log = Get-Content -LiteralPath $env:LOG -Encoding UTF8 -ErrorAction SilentlyContinue; $u = @($log | Select-String '^Uploaded:').Count; $s = @($log | Select-String '^Skipped').Count; $msg = 'Uploaded: ' + $u + ' | Skipped: ' + $s; (New-Object -ComObject WScript.Shell).Popup($msg, 6, 'Obsidian Export Complete', 64) | Out-Null"
```

Right-click `export.bat` → **Send to → Desktop (create shortcut)**. Keep the original `.bat` inside project folder so `%~dp0` resolves to the directory. Optional, but open the shortcut's **Properties** to set **Run: Minimized** and pick a custom icon, which I've included in images.

Each run logs detailed output to `last_sync.log` and shows a popup with `Uploaded: X | Skipped: Y` (or opens the log in Notepad if an error occurs).
