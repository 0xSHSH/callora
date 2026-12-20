---
name: setup
description: Install and set up callora so Claude can place phone calls from the user's own Android phone. Use when the user wants to set up phone calling, when `callora` is not installed, or when `callora status` / `check` reports problems with the AI voice, adb, or the phone connection.
---

# Set up callora

The full instructions ship inside the tool, so they always match the installed version.

1. Run `callora --version`. If it fails, install the tool with the first that applies:
   - `uv tool install .`
   - `pipx install .`
   - neither exists: install `uv` first (macOS/Linux: `brew install uv` or
     `curl -LsSf https://astral.sh/uv/install.sh | sh`; Windows: `winget install --id=astral-sh.uv -e`), then the first line.
   Say what you are about to install before running a download-and-run installer. If the command is still
   not found afterwards, run `uv tool update-shell` (or `pipx ensurepath`) and use the full path.
2. Run `callora guide setup` and follow what it prints. Never ask for an API key in the chat.
