# Agent Instructions

## Package Manager
- Use **pip with a local venv**:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Commit Attribution
AI commits MUST include:
```text
Co-Authored-By: (the agent model's name and attribution byline)
```

## File-Scoped Commands
| Task | Command |
|------|---------|
| Syntax check | `python -m py_compile path/to/file.py` |
| Import check | `python -c "import core.typer; import gui.app"` |
| Run app | `python main.py` |

## Project Structure
- `main.py` launches the Tkinter app.
- `gui/` owns tabs and window behavior.
- `core/` owns typing and config logic.
- `utils/` owns hotkeys, tray support, and snippets.
- Treat `auto_typer_improved.py` as the older monolithic version; prefer modular files for changes.

## Key Conventions
- Keep persistent user data paths centralized in `config.py`.
- Config writes to `~/.autotyper_pro_config`; snippets write to `~/.autotyper_snippets`.
- For tests or scripts, pass explicit file paths into `ConfigManager` and `SnippetManager` instead of touching home files.
- `keyboard`, `pystray`, and `pillow` are optional runtime features; keep the app usable when they are unavailable.
- Avoid adding project-wide tooling unless the change also adds the config and a file-scoped command here.
