# Trip Planner

A **free** holiday planning tool — no AI API keys, no paid travel APIs. It searches the web for flights, hotels, and things to do, builds direct links to Google Flights, Skyscanner, Booking.com, and more, and plans routes to remote places (Greenland, Svalbard, etc.) using open data.

## Features

- **Web search** (DuckDuckGo) for flights, hotels, and attractions
- **One-click booking links** — Google Flights, Skyscanner, Kayak, Booking.com, Hotels.com, Rome2Rio
- **Remote routing** — multi-leg plans for Greenland, Svalbard, Faroe Islands, Patagonia, etc.
- **Open data** — OpenStreetMap transport hubs, Wikipedia attractions
- **Free transport info** — rail passes, JR Pass, Interrail eligibility

## Quick start

Website: triplanner.neocities.org

Code to run website as a server:

No sudo. No API keys.

```bash
cd Trip-planner
bash start.sh
```

Or:

```bash
bash scripts/run.sh
```

The script creates a local `.venv`, installs dependencies, picks a free port (starts at **8765**), and prints URLs for your network (e.g. `http://192.168.1.x:8765`) and this machine (`http://127.0.0.1:8765`).

To use a specific port:

```bash
PORT=9000 bash start.sh
```

### Example prompts

- *Plan a 10-day trip to Greenland in July from London*
- *How do I get to Ilulissat Icefjord?*
- *Find cheap flights and hotels in Lisbon for 5 nights in September, budget €800*
- *Free transport from Tokyo to Kyoto with JR Pass*

## How it works

```
Your message → parse destination/dates → parallel searches
    ├── DuckDuckGo (flights, hotels, things to do)
    ├── Booking site deep links
    ├── OpenStreetMap (airports, ferries, stations)
    └── Curated remote routing knowledge
→ formatted report with clickable links
```

No LLM. No Amadeus. Everything runs on free web search and public data.

## Configuration

| Variable | Default | Description |
|----------|---------|-------------|
| `DEFAULT_ORIGIN` | `London` | Home city for "from" when not specified |

## Development

```bash
source .venv/bin/activate
pip install -r requirements.txt
export PYTHONPATH=.
uvicorn src.api.main:app --reload
```

## License

MIT
