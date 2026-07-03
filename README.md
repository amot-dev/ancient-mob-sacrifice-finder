# Ancient Mob Sacrifice Finder

An engine for calculating gear combinations to encounter Ancient Mobs in Minecraft: Dungeons.

## Setup

1. **Prerequisites**
   - Python
   - `data.xlsx` (must be in the root directory)

2. **Installation**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   python -m pip install -r requirements.txt
   ```

## Running the Server

### Development
Launch the server with live-reloading:
```bash
uvicorn main:app --reload
```
Once running, open `http://127.0.0.1:8000` in your browser to use the interactive dashboard.

### Production
For production use, run with Gunicorn workers:
```bash
gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

## Configuration & Caching Modes

This application features a dual-engine architecture designed to scale from a lightweight local desktop tool to a high-performance backend service. You can control its behavior using the following environment variables:

| Variable | Default | Description |
| - | - | - |
| `CACHE_FULL_MOB` | `false` | When `true`, the server routes queries through a global master cache, filtering pre-calculated results for zero-latency API responses. When `false`, it uses lazy evaluation, computing and caching only the exact queries requested. |
| `PREWARM_CACHE` | `false` | *Requires `CACHE_FULL_MOB=true`*. When `true`, pegs the CPU at 100% during server startup to pre-calculate every possible valid build across all mobs. Takes roughly 10 minutes and uses 16GB of RAM. |

## Data Structure (`data.xlsx`)
The system requires specific sheet names. Ensure these exist in your `data.xlsx`:

- **Required Sheets:** `Melee Data`, `Ranged Data`, `Armour Data`, `Artifact Data`, `Ancient Mob Data`.
- **Column Format:**
  - **Column A:** Item or Mob Name.
  - **Columns B-J:** Numeric rune values (1 for present, 0 for absent).
- **Note:** The script will automatically handle "✓" symbols by converting them to 1.

## About `data.xlsx`
Please note that `data.xlsx` is tracked in this repository. Ensure any updates to item stats or mob requirements are reflected in this file to maintain accurate build calculations.
