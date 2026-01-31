"""
MTBL Plotly - Fantasy Baseball Data Visualization

Main entry point for the application.
"""

import sys
from dashboards import player_valuations


DASHBOARDS = {
    "valuations": player_valuations,
}


def list_dashboards():
    """List available dashboards."""
    print("\nAvailable dashboards:")
    for name in DASHBOARDS.keys():
        print(f"  - {name}")
    print()


def main():
    """Main entry point for the application."""
    if len(sys.argv) < 2:
        print("MTBL Plotly - Fantasy Baseball Data Visualization")
        print("\nUsage: python main.py <dashboard_name>")
        list_dashboards()
        sys.exit(1)

    dashboard_name = sys.argv[1]

    if dashboard_name not in DASHBOARDS:
        print(f"Error: Unknown dashboard '{dashboard_name}'")
        list_dashboards()
        sys.exit(1)

    # Run the selected dashboard
    dashboard = DASHBOARDS[dashboard_name]
    dashboard.show()


if __name__ == "__main__":
    main()
