
from pathlib import Path
import math
import osmnx as ox
import networkx as nx


# ==========================================
# 1. ROAD NETWORK CACHE SETTINGS
# ==========================================

CACHE_DIR = Path("data")
CACHE_DIR.mkdir(exist_ok=True)

GRAPH_FILE = CACHE_DIR / "kurnool_drive.graphml"


# ==========================================
# 2. DOWNLOAD OR LOAD KURNOOL ROAD NETWORK
# ==========================================

def get_road_graph(
    place="Kurnool, Andhra Pradesh, India",
    force_download=False
):

    # Load previously downloaded road network
    if GRAPH_FILE.exists() and not force_download:

        print("Loading cached Kurnool road network...")

        return ox.load_graphml(GRAPH_FILE)

    # Download road network from OpenStreetMap
    print("Downloading Kurnool road network...")

    graph = ox.graph_from_place(
        place,
        network_type="drive",
        simplify=True
    )

    # Add estimated road speeds
    graph = ox.add_edge_speeds(graph)

    # Calculate travel times
    graph = ox.add_edge_travel_times(graph)

    # Save road network for offline use
    ox.save_graphml(
        graph,
        GRAPH_FILE
    )

    print("Kurnool road network downloaded and cached!")

    return graph


# ==========================================
# 3. HAVERSINE DISTANCE CALCULATION
# ==========================================

def haversine_km(point1, point2):

    lat1, lon1 = point1
    lat2, lon2 = point2

    radius = 6371.0

    p1 = math.radians(lat1)
    p2 = math.radians(lat2)

    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)

    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(p1)
        * math.cos(p2)
        * math.sin(dlon / 2) ** 2
    )

    distance = 2 * radius * math.asin(
        math.sqrt(a)
    )

    return distance


# ==========================================
# 4. BUILD DISTANCE AND TIME MATRICES
# ==========================================

def build_matrices(
    graph,
    locations,
    fallback_speed_kmh=22
):

    # Find nearest road-network node for each location
    nodes = []

    for point in locations:

        node = ox.distance.nearest_nodes(
            graph,
            X=float(point["lon"]),
            Y=float(point["lat"])
        )

        nodes.append(node)

    number_of_locations = len(nodes)

    # Create empty matrices
    distance_matrix = [
        [0] * number_of_locations
        for _ in range(number_of_locations)
    ]

    time_matrix = [
        [0] * number_of_locations
        for _ in range(number_of_locations)
    ]

    # Calculate distances between every pair
    for i in range(number_of_locations):

        for j in range(number_of_locations):

            if i == j:
                continue

            try:

                # Shortest road distance in metres
                distance = nx.shortest_path_length(
                    graph,
                    nodes[i],
                    nodes[j],
                    weight="length"
                )

                # Shortest travel time in seconds
                travel_time = nx.shortest_path_length(
                    graph,
                    nodes[i],
                    nodes[j],
                    weight="travel_time"
                )

                distance_matrix[i][j] = int(distance)

                time_matrix[i][j] = int(travel_time)

            except (
                nx.NetworkXNoPath,
                nx.NodeNotFound
            ):

                # Fallback estimate if road path is unavailable
                km = haversine_km(
                    (
                        locations[i]["lat"],
                        locations[i]["lon"]
                    ),
                    (
                        locations[j]["lat"],
                        locations[j]["lon"]
                    )
                )

                estimated_km = km * 1.35

                distance_matrix[i][j] = int(
                    estimated_km * 1000
                )

                time_matrix[i][j] = int(
                    (estimated_km / fallback_speed_kmh) * 3600
                )

    return distance_matrix, time_matrix, nodes


# ==========================================
# 5. GET ACTUAL ROAD PATH COORDINATES
# ==========================================

def get_path_coordinates(
    graph,
    start_node,
    end_node
):

    try:

        # Find shortest path using travel time
        path = nx.shortest_path(
            graph,
            start_node,
            end_node,
            weight="travel_time"
        )

        coordinates = []

        # Extract road coordinates
        for u, v in zip(
            path[:-1],
            path[1:]
        ):

            edge_data = graph.get_edge_data(
                u,
                v
            )

            if not edge_data:
                continue

            # Select edge with minimum travel time
            best_edge = min(
                edge_data.values(),
                key=lambda edge: edge.get(
                    "travel_time",
                    10**12
                )
            )

            geometry = best_edge.get("geometry")

            if geometry is not None:

                coordinates.extend(
                    [
                        (lat, lon)
                        for lon, lat in geometry.coords
                    ]
                )

            else:

                coordinates.extend([
                    (
                        graph.nodes[u]["y"],
                        graph.nodes[u]["x"]
                    ),
                    (
                        graph.nodes[v]["y"],
                        graph.nodes[v]["x"]
                    )
                ])

        # Return coordinates
        if not coordinates:

            coordinates = [
                (
                    graph.nodes[start_node]["y"],
                    graph.nodes[start_node]["x"]
                ),
                (
                    graph.nodes[end_node]["y"],
                    graph.nodes[end_node]["x"]
                )
            ]

        return coordinates

    except Exception as error:

        print("Road path error:", error)

        return [
            (
                graph.nodes[start_node]["y"],
                graph.nodes[start_node]["x"]
            ),
            (
                graph.nodes[end_node]["y"],
                graph.nodes[end_node]["x"]
            )
        ]
