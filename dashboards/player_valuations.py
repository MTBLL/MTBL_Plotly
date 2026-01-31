"""
Player valuations dashboard.
"""

import pandas as pd
import plotly.graph_objects as go

from utils.graphql_client import get_client
from utils.queries import GET_PLAYER_VALUATIONS


def fetch_data(limit: int = 100, season_id: int = 2025) -> pd.DataFrame:
    """
    Fetch player valuations from GraphQL API.

    Args:
        limit: Maximum number of players to fetch
        season_id: Season to filter by

    Returns:
        DataFrame with player valuation data
    """
    client = get_client()
    data = client.query(
        GET_PLAYER_VALUATIONS,
        variables={"limit": limit, "seasonId": season_id}
    )

    rows = []
    for player in data["players"]:
        for valuation in player["playerValuations"]:
            rows.append({
                "name": player["name"],
                "position": valuation["primaryPosition"],
                "team": player["proTeam"],
                "totalDollars": float(valuation["totalDollars"]) if valuation["totalDollars"] else 0,
                "totalZ": float(valuation["totalZ"]) if valuation["totalZ"] else 0,
                "tier": valuation["tier"],
                "seasonId": valuation["seasonId"],
            })

    return pd.DataFrame(rows)


def _create_hitters_tab(df_season: pd.DataFrame) -> list[go.Scatter]:
    """Create traces for the Hitters tab (all positions combined)."""
    traces: list[go.Scatter] = []

    # Filter to hitter positions
    hitter_positions = ['C', '1B', '2B', '3B', 'SS', 'OF', 'UTIL']
    df_hitters = df_season[df_season["position"].isin(hitter_positions)]

    if df_hitters.empty:
        return traces

    # Main scatter: Z-Score vs Dollar Value for all hitters
    traces.append(
        go.Scatter(
            x=df_hitters["totalZ"],
            y=df_hitters["totalDollars"],
            mode="markers",
            name="All Hitters",
            marker=dict(
                size=10,
                color=df_hitters["totalDollars"],
                colorscale="Blues",
                showscale=True,
                colorbar=dict(title="$ Value")
            ),
            text=df_hitters.apply(lambda row: f"{row['name']} ({row['position']})", axis=1),
            hovertemplate="<b>%{text}</b><br>Z-Score: %{x:.2f}<br>Value: $%{y:.2f}<extra></extra>",
            visible=True
        )
    )

    return traces


def _create_hitters_by_position_tabs(df_season: pd.DataFrame) -> tuple:
    """Create traces for each hitter position."""
    hitter_positions = ['C', '1B', '2B', '3B', 'SS', 'OF']
    all_traces = []
    position_data = {}

    for position in hitter_positions:
        df_pos = df_season[df_season["position"] == position]
        if df_pos.empty:
            continue

        position_data[position] = df_pos

        # Scatter plot for this position
        trace = go.Scatter(
            x=df_pos["totalZ"],
            y=df_pos["totalDollars"],
            mode="markers",
            name=f"{position} Players",
            marker=dict(
                size=12,
                color=df_pos["totalDollars"],
                colorscale="Reds",
                showscale=True,
                colorbar=dict(title="$ Value")
            ),
            text=df_pos["name"],
            hovertemplate="<b>%{text}</b><br>Z-Score: %{x:.2f}<br>Value: $%{y:.2f}<extra></extra>",
            visible=False
        )
        all_traces.append(trace)

    return all_traces, position_data


def _create_starting_pitchers_tab(df_season: pd.DataFrame) -> list[go.Scatter]:
    """Create traces for Starting Pitchers tab."""
    traces: list[go.Scatter] = []

    df_sp = df_season[df_season["position"] == "SP"]

    if df_sp.empty:
        return traces

    # Scatter: Z-Score vs Dollar Value for SPs
    traces.append(
        go.Scatter(
            x=df_sp["totalZ"],
            y=df_sp["totalDollars"],
            mode="markers",
            name="Starting Pitchers",
            marker=dict(
                size=10,
                color=df_sp["totalDollars"],
                colorscale="Greens",
                showscale=True,
                colorbar=dict(title="$ Value")
            ),
            text=df_sp["name"],
            hovertemplate="<b>%{text}</b><br>Z-Score: %{x:.2f}<br>Value: $%{y:.2f}<extra></extra>",
            visible=False
        )
    )

    return traces


def _create_relief_pitchers_tab(df_season: pd.DataFrame) -> list[go.Scatter]:
    """Create traces for Relief Pitchers tab."""
    traces: list[go.Scatter] = []

    df_rp = df_season[df_season["position"] == "RP"]

    if df_rp.empty:
        return traces

    # Scatter: Z-Score vs Dollar Value for RPs
    traces.append(
        go.Scatter(
            x=df_rp["totalZ"],
            y=df_rp["totalDollars"],
            mode="markers",
            name="Relief Pitchers",
            marker=dict(
                size=10,
                color=df_rp["totalDollars"],
                colorscale="Oranges",
                showscale=True,
                colorbar=dict(title="$ Value")
            ),
            text=df_rp["name"],
            hovertemplate="<b>%{text}</b><br>Z-Score: %{x:.2f}<br>Value: $%{y:.2f}<extra></extra>",
            visible=False
        )
    )

    return traces


def create_dashboard(df: pd.DataFrame, season_id: int = 2025) -> go.Figure:
    """
    Create player valuations dashboard with tabs.

    Args:
        df: DataFrame with player valuation data
        season_id: Season to display

    Returns:
        Plotly Figure object with tabs
    """
    # Filter to specified season
    df_season = df[df["seasonId"] == season_id].copy()

    if df_season.empty:
        raise ValueError(f"No data available for season {season_id}")

    # Create figure
    fig = go.Figure()

    # Add all traces from each tab
    hitters_traces = _create_hitters_tab(df_season)
    position_traces, position_data = _create_hitters_by_position_tabs(df_season)
    sp_traces = _create_starting_pitchers_tab(df_season)
    rp_traces = _create_relief_pitchers_tab(df_season)

    all_traces = hitters_traces + position_traces + sp_traces + rp_traces
    for trace in all_traces:
        fig.add_trace(trace)

    # Calculate visibility arrays for each tab
    n_hitters = len(hitters_traces)
    n_positions = len(position_traces)
    n_sp = len(sp_traces)
    n_rp = len(rp_traces)

    total_traces = n_hitters + n_positions + n_sp + n_rp

    # Build buttons list
    buttons = []

    # Hitters - All button
    buttons.append(
        dict(
            args=[
                {"visible": [True] * n_hitters + [False] * (total_traces - n_hitters)},
                {
                    "title": f"<b>Hitters - All Positions</b><br><sup>{season_id} Season</sup>",
                    "xaxis": {"title": "Z-Score"},
                    "yaxis": {"title": "Dollar Value ($)"}
                }
            ],
            label="Hitters (All)",
            method="update"
        )
    )

    # Hitters - By Position
    offset = n_hitters
    for i, position in enumerate(['C', '1B', '2B', '3B', 'SS', 'OF']):
        if position not in position_data:
            continue

        visible = [False] * total_traces
        visible[offset + i] = True

        buttons.append(
            dict(
                args=[
                    {"visible": visible},
                    {
                        "title": f"<b>{position} Players</b><br><sup>{season_id} Season</sup>",
                        "xaxis": {"title": "Z-Score"},
                        "yaxis": {"title": "Dollar Value ($)"}
                    }
                ],
                label=position,
                method="update"
            )
        )

    # Starting Pitchers
    buttons.append(
        dict(
            args=[
                {"visible": [False] * (n_hitters + n_positions) + [True] * n_sp + [False] * n_rp},
                {
                    "title": f"<b>Starting Pitchers</b><br><sup>{season_id} Season</sup>",
                    "xaxis": {"title": "Z-Score"},
                    "yaxis": {"title": "Dollar Value ($)"}
                }
            ],
            label="SP",
            method="update"
        )
    )

    # Relief Pitchers
    buttons.append(
        dict(
            args=[
                {"visible": [False] * (n_hitters + n_positions + n_sp) + [True] * n_rp},
                {
                    "title": f"<b>Relief Pitchers</b><br><sup>{season_id} Season</sup>",
                    "xaxis": {"title": "Z-Score"},
                    "yaxis": {"title": "Dollar Value ($)"}
                }
            ],
            label="RP",
            method="update"
        )
    )

    # Create updatemenus for tabs
    fig.update_layout(
        updatemenus=[
            dict(
                type="buttons",
                direction="left",
                buttons=buttons,
                pad={"r": 10, "t": 10},
                showactive=True,
                x=0.0,
                xanchor="left",
                y=1.15,
                yanchor="top"
            ),
        ]
    )

    # Set initial layout
    fig.update_layout(
        title=f"<b>Hitters - All Positions</b><br><sup>{season_id} Season</sup>",
        title_font_size=20,
        height=700,
        hovermode="closest",
        xaxis={"title": "Z-Score"},
        yaxis={"title": "Dollar Value ($)"}
    )

    return fig


def show(limit: int = 100, season_id: int = 2025):
    """
    Fetch data and display the player valuations dashboard.

    Args:
        limit: Maximum number of players to fetch
        season_id: Season to display
    """
    print("Fetching player valuations...")
    df = fetch_data(limit=limit, season_id=season_id)

    print(f"Fetched {len(df)} player-valuation records")
    print(f"Positions: {sorted(df['position'].unique())}")

    print("\nCreating dashboard...")
    fig = create_dashboard(df, season_id=season_id)

    print("Opening dashboard in browser...")
    fig.show()

    print("\n✓ Dashboard created successfully!")
