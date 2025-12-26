# VS Code - Show Hidden Folders (.ok, .projects)

## Problem:
`.ok` and `.projects` folders are hidden in VS Code explorer because they start with `.` (dot).

## Solution 1: Quick Toggle (Recommended)

### In VS Code:
1. Open Command Palette: `Ctrl+Shift+P` (or `Cmd+Shift+P` on Mac)
2. Type: `Files: Toggle Excluded Files`
3. Press Enter

**OR**

Click the `•••` (three dots) in Explorer → Check "Show Excluded Files"

---

## Solution 2: Update Settings Permanently

### Method A: Via Settings UI
1. `File` → `Preferences` → `Settings` (or `Ctrl+,`)
2. Search for: `files.exclude`
3. Look for patterns like:
   - `**/.ok`
   - `**/.projects`
4. Delete or disable those patterns

### Method B: Edit settings.json
1. Open Command Palette: `Ctrl+Shift+P`
2. Type: `Preferences: Open User Settings (JSON)`
3. Add/modify:

```json
{
    "files.exclude": {
        "**/.git": true,
        "**/.svn": true,
        "**/.hg": true,
        "**/CVS": true,
        "**/.DS_Store": true,
        "**/Thumbs.db": true,
        // Remove or set to false to show:
        "**/.ok": false,
        "**/.projects": false
    }
}
```

---

## Solution 3: Workspace Settings (Per Remote)

For this specific SSH connection:

1. `File` → `Preferences` → `Settings`
2. Switch to `Remote [SSH: hsm.sammu.uz]` tab
3. Search: `files.exclude`
4. Uncheck or remove `.ok` and `.projects` patterns

**OR** create `.vscode/settings.json` on server:

```bash
ssh hsm.sammu.uz
cd ~/web/hsm.sammu.uz/public_html
mkdir -p .vscode
cat > .vscode/settings.json << 'EOF'
{
    "files.exclude": {
        "**/.ok": false,
        "**/.projects": false
    }
}
EOF
```

---

## Quick Fix Command (Run Now):

```bash
# Create VS Code workspace settings on server
ssh hsm.sammu.uz << 'EOF'
cd ~/web/hsm.sammu.uz/public_html
mkdir -p .vscode
cat > .vscode/settings.json << 'SETTINGS'
{
    "files.exclude": {
        "**/.git": true,
        "**/.ok": false,
        "**/.projects": false
    }
}
SETTINGS
echo "✅ VS Code settings created"
cat .vscode/settings.json
EOF
```

Then in VS Code: **Reload Window** (`Ctrl+Shift+P` → `Developer: Reload Window`)

---

## Verify Folders Exist:

```bash
ssh hsm.sammu.uz
cd ~/web/hsm.sammu.uz/public_html
ls -la | grep "^\."
# Should show:
# drwxr-xr-x .ok
# drwxr-xr-x .projects
```

---

## After Fix, You Should See:

```
public_html/
├── .ok/
│   └── bots/
│   └── ...
├── .projects/
│   └── birthday-bot/  ← YOUR BOT HERE!
│   └── portfolio/
├── backend/
├── frontend/
└── ...
```

**Try the quick toggle first!** (`Ctrl+Shift+P` → `Files: Toggle Excluded Files`)
