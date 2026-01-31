# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

MTBL Plotly is a data visualization application for fantasy baseball data. It connects to a Hasura DDN GraphQL API to fetch player statistics, valuations, and projections, then renders interactive dashboards using Plotly.

## Development Environment

This project uses:
- Python 3.13+ (required)
- `uv` for package management (modern Python package installer and resolver)
- Plotly for interactive visualizations
- Pandas for data manipulation
- GraphQL API hosted at Hasura DDN

## Common Commands

### Setup
```bash
# Install dependencies
uv sync

# Run a dashboard
uv run python main.py <dashboard_name>

# Example: Run the player valuations dashboard
uv run python main.py valuations

# List available dashboards
uv run python main.py
```

### Package Management
```bash
# Add a new dependency
uv add <package-name>

# Add a development dependency
uv add --dev <package-name>

# Update dependencies
uv lock --upgrade
```

### Development Tools
```bash
# Run type checking with mypy
uv run mypy .

# Run type checking on a specific file
uv run mypy dashboards/player_valuations.py
```

## Architecture

### Directory Structure

```
.
├── main.py                 # Entry point - CLI for selecting dashboards
├── dashboards/             # Dashboard modules (one per visualization)
│   ├── __init__.py
│   └── player_valuations.py  # Player valuations dashboard
├── utils/                  # Shared utilities
│   ├── __init__.py
│   ├── graphql_client.py   # GraphQL client singleton
│   └── queries.py          # GraphQL query definitions
└── css/                    # Reserved for future Dash CSS stylesheets
```

### Key Patterns

1. **Dashboard Modules**: Each dashboard is a self-contained module in `dashboards/` with:
   - `fetch_data()` - Fetches data from GraphQL API
   - `_create_*_tab()` - Private functions that create traces for each tab
   - `create_dashboard()` - Builds the Plotly figure with tabs using updatemenus
   - `show()` - Public entry point that orchestrates fetch + display

2. **Tabbed Dashboards**: Use Plotly's `updatemenus` for tab-like navigation
   - Each tab is a group of traces with visibility toggling
   - Tabs update both traces and layout (title, axis labels)
   - Keep tab-specific logic in `_create_*_tab()` helper functions

3. **GraphQL Client**: Singleton pattern in `utils/graphql_client.py`
   - Use `get_client()` to get the shared instance
   - All queries are defined in `utils/queries.py`

4. **Main Entry Point**: `main.py` acts as a router
   - Register new dashboards in the `DASHBOARDS` dict
   - Format: `{"dashboard-name": module}`

### GraphQL API Notes

- Endpoint: `https://oriented-mosquito-4344.ddn.hasura.app/graphql`
- Uses Hasura DDN (not traditional Hasura)
- Key type differences:
  - Use `Int32` instead of `Int` for seasonId, playerId, etc.
  - No `orderBy` argument on root queries - sort in Python instead
  - Use `where` clause for filtering (e.g., `{seasonId: {_eq: 2025}}`)

### Available Data

**Players Table**:
- Basic info: name, primaryPosition, proTeam, headshot
- IDs: idEspn (primary), idFangraphs, idXmlbam
- Relations: playerValuations, playerStatsBattings, playerStatsPitchings, playerProjections

**PlayerValuations Table**:
- totalDollars: Dollar valuation in fantasy auction
- totalZ: Z-score across all stat categories
- tier: ROSTERED | AVAILABLE (roster status)
- primaryPosition: Position for this valuation (players can have multiple)

**PlayerStatsBatting Table**:
- Traditional: hr, rbi, avg, obp, slg, sb, r, h, ab, bb, so
- Advanced: xAvg, xObp, xSlg, hardHitRate, barrelRate, exitVelo, launchAngle

**PlayerStatsPitching Table**:
- Traditional: era, whip, k, w, sv, ip, h, bb, er
- Advanced: xAvg, xObp, spinRate, velo, swingMissPct

## Adding New Dashboards

1. Create a new module in `dashboards/` (e.g., `player_stats.py`)
2. Implement the key functions:
   - `fetch_data(...)` - Query GraphQL API and return DataFrame
   - `_create_*_tab(df)` - Private helper functions for each tab (returns list of traces)
   - `create_dashboard(df)` - Build Plotly figure with tabs using updatemenus
   - `show(...)` - Public entry point that calls fetch + create + display
3. Add GraphQL queries to `utils/queries.py` if needed
4. Register in `main.py` DASHBOARDS dict
5. Run with `uv run python main.py <your-dashboard-name>`

### Tab Structure Pattern

Each tab should:
- Have a `_create_*_tab()` function that returns a list of traces
- Set `visible=True` for the first tab, `visible=False` for others
- Be added to the updatemenus buttons list with appropriate visibility arrays
- Update both traces (visible) and layout (title, axis labels) when switched
