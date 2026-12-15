#AETHER

Windows-first educational starter for the longer AETHER project. This repository currently contains a read-only inventory preview, versioned profile contracts, a local SQLite profile store, and non-secret configuration loading. It is a foundation, not the finished AI command center: the desktop UI, local/cloud model adapters, voice, and presentation polish are later milestones. No computer-changing actions are implemented.

## Requirements

- Windows 10/11 x64 for the target app
- Python 3.12 (the supported baseline; see `.python-version`)
- Git

## Create the Python environment (Windows PowerShell)

Install Python 3.12 first, then from this repository directory:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

If PowerShell blocks environment activation, use the environment's interpreter directly:

```powershell
.venv\Scripts\python.exe -m pip install -e ".[dev]"
.venv\Scripts\python.exe -m aether
```

The editable install makes source changes available immediately. `pyproject.toml` is the source of truth for package metadata and dependencies. Keep generated environments out of Git. Dependency ranges are bounded; create and review a lock file before distributing builds.

## Run

```powershell
python -m aether
```

Or use the installed command:

```powershell
aether
```

The current entry point prints a read-only system inventory preview. It does not send data over the network. Profile persistence is available through the storage module; wiring it into the desktop app is a later implementation step.

## Configuration and secrets

User preferences live outside the repository in `config.toml`:

- Windows: `%LOCALAPPDATA%\Aether\config.toml`
- macOS development: `~/Library/Application Support/Aether/config.toml`
- Linux development: `$XDG_CONFIG_HOME/aether/config.toml` or `~/.config/aether/config.toml`

Start from `config.example.toml`. The supported `[aether]` keys are `provider` (`none`, `local`, or `cloud`), `model`, and `log_level` (`DEBUG`, `INFO`, `WARNING`, or `ERROR`). Defaults are safe and offline: `provider = "none"`. Environment variables `AETHER_PROVIDER`, `AETHER_MODEL`, and `AETHER_LOG_LEVEL` override the file. Configuration is loaded with `aether.config.load_settings()`.

**Never put passwords, API keys, tokens, personal machine data, or chat content in TOML, source files, or Git.** No provider credentials are needed by this scaffold. When provider integration is built, use the operating system credential store for persistent secrets; use environment variables only for temporary local development. Do not commit `.env` files. Profile sharing consent must be a separate, visible per-session action and must not be inferred from provider configuration.

## Repository map

```text
pyproject.toml       packaging, dependencies, console entry point, lint settings
.python-version      development Python baseline
config.example.toml  safe example preferences; no secrets
src/aether/          installable application package
  config.py          settings paths, defaults, environment overrides
  contracts.py       versioned system-profile data contracts
  inventory.py       allowlisted read-only machine inventory
  storage.py         local SQLite profile persistence
```

## Local data and privacy

The profile database defaults to `%LOCALAPPDATA%\Aether\aether.sqlite3` on Windows. Inventory collects only a limited hardware/OS profile and does not enumerate running processes or upload information. Do not put secrets in the database. The final app needs user-facing review and deletion controls before broader release.

## Project documents

- [Technical specification](../aether-technical-spec.md)
- [Presentation roadmap](../aether-presentation-roadmap.md)
- [First foundation sprint](../aether-two-week-sprint.md)

