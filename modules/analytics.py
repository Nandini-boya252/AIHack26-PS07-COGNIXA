
import numpy as np
import pandas as pd


def predict_travel_time(base_minutes, hour):

    if 8 <= hour < 10 or 17 <= hour < 20:
        factor = 1.25
    elif 12 <= hour < 14:
        factor = 1.12
    elif hour >= 22 or hour < 6:
        factor = 0.90
    else:
        factor = 1.0

    return int(np.ceil(base_minutes * factor))


def fleet_comparison(orders, maximum_vehicles=5):

    results = []

    for vehicles in range(1, maximum_vehicles + 1):

        total_capacity = vehicles * 6
        total_demand = int(orders["demand"].sum())

        served = min(total_capacity, total_demand)

        results.append({
            "Vehicles": vehicles,
            "Available capacity": total_capacity,
            "Total demand": total_demand,
            "Estimated served units": served
        })

    return pd.DataFrame(results)
