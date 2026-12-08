
import pandas as pd

DEPOT = {
    "name": "Kurnool Depot",
    "lat": 15.8281,
    "lon": 78.0373
}

def sample_orders():
    data = [
        ["ORD001", "Customer 1", 15.8300, 78.0400, 1, 540, 660],
        ["ORD002", "Customer 2", 15.8350, 78.0450, 2, 540, 720],
        ["ORD003", "Customer 3", 15.8200, 78.0300, 1, 600, 780],
        ["ORD004", "Customer 4", 15.8400, 78.0250, 1, 540, 660],
        ["ORD005", "Customer 5", 15.8150, 78.0420, 2, 660, 840],
        ["ORD006", "Customer 6", 15.8250, 78.0550, 1, 600, 780],
        ["ORD007", "Customer 7", 15.8450, 78.0500, 1, 720, 900],
        ["ORD008", "Customer 8", 15.8100, 78.0200, 1, 540, 720],
        ["ORD009", "Customer 9", 15.8350, 78.0150, 2, 660, 840],
        ["ORD010", "Customer 10", 15.8180, 78.0350, 1, 720, 960]
    ]

    return pd.DataFrame(data, columns=[
        "order_id", "customer", "lat", "lon",
        "demand", "earliest", "latest"
    ])


def sample_fleet(count=3, capacity=6):
    return pd.DataFrame([
        {
            "vehicle_id": f"Vehicle {i+1}",
            "capacity": capacity
        }
        for i in range(count)
    ])


def validate_orders(df):
    required = [
        "order_id", "customer", "lat", "lon",
        "demand", "earliest", "latest"
    ]

    for column in required:
        if column not in df.columns:
            return False, f"Missing column: {column}"

    if df["order_id"].duplicated().any():
        return False, "Duplicate order IDs found."

    if (df["demand"] <= 0).any():
        return False, "Demand must be positive."

    if (df["earliest"] > df["latest"]).any():
        return False, "Invalid delivery time window."

    return True, "Orders are valid."
