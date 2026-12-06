"""report.py - Pandas analysis of all maintenance requests."""

import pandas as pd


def build_dataframe(buildings):
    """Combine every request from every building into one DataFrame."""
    rows = []
    for building in buildings:
        for request in building.requests.values():
            rows.append(request.to_dict())
    return pd.DataFrame(rows)


def print_report(df):
    """Print the summary metrics."""
    print("=" * 50)
    print("MAINTENANCE REPORT")
    print("=" * 50)

    print("\nRequests by status:")
    print(df["status"].value_counts())

    print("\nRequests per building:")
    print(df.groupby("building")["request_id"].count())

    print("\nAverage days to fix, by issue type (resolved only):")
    resolved = df[df["status"] == "resolved"]
    print(resolved.groupby("issue_type")["days_to_fix"].mean().round(1))

    print("\nRequests by priority and status:")
    print(pd.crosstab(df["priority"], df["status"]))

    print("\nSlowest fix:")
    slowest = resolved.loc[resolved["days_to_fix"].idxmax()]
    print(f"Request #{slowest['request_id']} ({slowest['issue_type']}) "
          f"took {slowest['days_to_fix']} days")

    print("\nTenants with the most requests:")
    print(df["tenant"].value_counts().head(3))
