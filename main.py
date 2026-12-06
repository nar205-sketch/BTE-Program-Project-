"""main.py - runs a full demo of the Maintenance Request Tracker."""

from datetime import date, timedelta
from models import Building
from report import build_dataframe, print_report


def build_sample_data():
    """Create two buildings with tenants and 18 sample requests."""
    maple = Building("Maple Hall")
    oak = Building("Oak Apartments")

    for name, unit in [("Ava", "101"), ("Ben", "102"), ("Cara", "201"), ("Dev", "202")]:
        maple.add_tenant(name, unit)
    for name, unit in [("Eli", "A1"), ("Fay", "A2"), ("Gus", "B1"), ("Hana", "B2")]:
        oak.add_tenant(name, unit)

    start = date(2026, 10, 1)

    # (building, tenant, issue, priority, description, day offset, days to fix or None, in progress?)
    samples = [
        (maple, "Ava",  "plumbing",     "high",   "Leaky kitchen faucet",   0,  2,    False),
        (maple, "Ava",  "heating",      "urgent", "No heat in bedroom",     3,  1,    False),
        (maple, "Ben",  "electrical",   "medium", "Outlet not working",     5,  4,    False),
        (maple, "Ben",  "pest control", "low",    "Ants in the kitchen",    8,  7,    False),
        (maple, "Cara", "plumbing",     "urgent", "Toilet overflowing",     10, 1,    False),
        (maple, "Cara", "appliance",    "low",    "Dishwasher is noisy",    12, 9,    False),
        (maple, "Dev",  "internet",     "medium", "Wifi keeps dropping",    15, 3,    False),
        (maple, "Dev",  "heating",      "high",   "Radiator won't turn on", 20, None, True),
        (maple, "Dev",  "plumbing",     "medium", "Slow bathroom drain",    24, None, False),
        (oak,   "Eli",  "electrical",   "high",   "Flickering lights",      2,  3,    False),
        (oak,   "Eli",  "appliance",    "medium", "Fridge not cooling",     6,  5,    False),
        (oak,   "Fay",  "plumbing",     "low",    "Dripping shower head",   9,  6,    False),
        (oak,   "Fay",  "pest control", "medium", "Mice in the pantry",     14, 8,    False),
        (oak,   "Gus",  "heating",      "urgent", "Heater making a smell",  18, 2,    False),
        (oak,   "Gus",  "internet",     "low",    "Ethernet port dead",     21, None, True),
        (oak,   "Hana", "plumbing",     "high",   "Burst pipe under sink",  22, 1,    False),
        (oak,   "Hana", "electrical",   "medium", "Doorbell broken",        25, None, False),
        (oak,   "Hana", "appliance",    "low",    "Oven door loose",        27, 10,   False),
    ]

    for building, tenant, issue, priority, desc, offset, fix_days, in_progress in samples:
        opened = start + timedelta(days=offset)
        request = building.submit_request(tenant, issue, priority, desc, opened)
        if fix_days is not None:
            request.resolve(opened + timedelta(days=fix_days))
        elif in_progress:
            request.start_work()

    return maple, oak


def demo_error_handling(building):
    """Show that bad input is caught instead of crashing the program."""
    print("\n--- ERROR HANDLING DEMO ---")
    attempts = [
        ("Invalid priority",  lambda: building.submit_request("Ava", "plumbing", "super urgent", "x")),
        ("Unknown tenant",    lambda: building.submit_request("Zed", "plumbing", "low", "x")),
        ("Duplicate tenant",  lambda: building.add_tenant("Ava", "999")),
        ("Missing request",   lambda: building.resolve_request(9999)),
        ("Resolve twice",     lambda: building.resolve_request(1)),
        ("Too many open",     lambda: [building.submit_request("Dev", "plumbing", "low", f"extra {i}")
                                       for i in range(3)]),
    ]
    for label, action in attempts:
        try:
            action()
            print(f"{label}: no error (unexpected)")
        except ValueError as error:
            print(f"{label}: caught -> {error}")


def main():
    maple, oak = build_sample_data()
    buildings = [maple, oak]

    print("Unique issue types in Maple Hall:", sorted(maple.issue_types))

    print("\nOpen requests in Maple Hall (most urgent first):")
    for request in maple.open_requests():
        print("  ", request)

    demo_error_handling(maple)

    print()
    df = build_dataframe(buildings)
    print_report(df)


if __name__ == "__main__":
    main()
