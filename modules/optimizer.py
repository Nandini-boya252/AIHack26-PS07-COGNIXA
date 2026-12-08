
import time
from ortools.constraint_solver import pywrapcp
from ortools.constraint_solver import routing_enums_pb2


def solve_cvrptw(
    distance_matrix,
    time_matrix,
    orders,
    fleet,
    shift_start=480,
    shift_end=1200
):

    start_time = time.perf_counter()

    order_count = len(orders)
    vehicle_count = len(fleet)

    manager = pywrapcp.RoutingIndexManager(
        order_count + 1,
        vehicle_count,
        0
    )

    routing = pywrapcp.RoutingModel(manager)

    # Distance calculation
    def distance_callback(from_index, to_index):
        a = manager.IndexToNode(from_index)
        b = manager.IndexToNode(to_index)
        return int(distance_matrix[a][b])

    distance_index = routing.RegisterTransitCallback(
        distance_callback
    )

    routing.SetArcCostEvaluatorOfAllVehicles(
        distance_index
    )

    # Travel time calculation
    def time_callback(from_index, to_index):
        a = manager.IndexToNode(from_index)
        b = manager.IndexToNode(to_index)
        return int(time_matrix[a][b] / 60)

    time_index = routing.RegisterTransitCallback(
        time_callback
    )

    routing.AddDimension(
        time_index,
        24 * 60,
        shift_end - shift_start,
        True,
        "Time"
    )

    time_dimension = routing.GetDimensionOrDie("Time")

    # Capacity constraints
    demands = [0] + orders["demand"].astype(int).tolist()

    def demand_callback(index):
        node = manager.IndexToNode(index)
        return demands[node]

    demand_index = routing.RegisterUnaryTransitCallback(
        demand_callback
    )

    capacities = fleet["capacity"].astype(int).tolist()

    routing.AddDimensionWithVehicleCapacity(
        demand_index,
        0,
        capacities,
        True,
        "Capacity"
    )

    # Customer delivery time windows
    for i, order in orders.reset_index(drop=True).iterrows():

        index = manager.NodeToIndex(i + 1)

        earliest = max(
            0, int(order["earliest"]) - shift_start
        )

        latest = min(
            shift_end - shift_start,
            int(order["latest"]) - shift_start
        )

        if earliest > latest:
            return {
                "success": False,
                "message": "Invalid delivery time window."
            }

        time_dimension.CumulVar(index).SetRange(
            earliest, latest
        )

    # Solver settings
    parameters = pywrapcp.DefaultRoutingSearchParameters()

    parameters.first_solution_strategy = (
        routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
    )

    parameters.local_search_metaheuristic = (
        routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
    )

    parameters.time_limit.FromSeconds(10)

    solution = routing.SolveWithParameters(parameters)

    if solution is None:
        return {
            "success": False,
            "message": "No feasible route found. Check vehicle capacity and time windows."
        }

    routes = []
    total_distance = 0

    # Extract routes
    for vehicle in range(vehicle_count):

        index = routing.Start(vehicle)
        stops = []

        while not routing.IsEnd(index):

            node = manager.IndexToNode(index)

            next_index = solution.Value(
                routing.NextVar(index)
            )

            next_node = manager.IndexToNode(next_index)

            if node != 0:

                order = orders.iloc[node - 1]

                arrival = (
                    shift_start
                    + solution.Value(
                        time_dimension.CumulVar(index)
                    )
                )

                stops.append({
                    "order_id": order["order_id"],
                    "customer": order["customer"],
                    "lat": order["lat"],
                    "lon": order["lon"],
                    "demand": order["demand"],
                    "arrival": arrival
                })

            total_distance += distance_matrix[node][next_node]

            index = next_index

        if stops:
            routes.append({
                "vehicle": fleet.iloc[vehicle]["vehicle_id"],
                "stops": stops
            })

    return {
        "success": True,
        "routes": routes,
        "distance_km": round(total_distance / 1000, 2),
        "solve_time": round(
            time.perf_counter() - start_time, 3
        )
    }
