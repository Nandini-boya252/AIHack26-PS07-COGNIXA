
import streamlit as st
import pandas as pd
import plotly.express as px
import folium
from streamlit_folium import st_folium
from datetime import datetime

from modules.data import (
    sample_orders,
    sample_fleet,
    validate_orders,
    DEPOT
)

from modules.road_network import (
    get_road_graph,
    build_matrices,
    get_path_coordinates
)

from modules.optimizer import solve_cvrptw

from modules.analytics import (
    predict_travel_time,
    fleet_comparison
)

from modules.reports import (
    create_manifest,
    create_pdf
)


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="ROUTEIQ | PS-07",
    page_icon="🚚",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# PREMIUM OBSIDIAN GLASSMORPHISM DESIGN
# =========================================================

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
    --obsidian: #111318;
    --deep: #171A21;
    --gold: #C6A56B;
    --gold-light: #E7D2A6;
    --ice: #B8C8D9;
    --copper: #A66C5B;
    --white: #F5F2EC;
    --muted: #9299A5;
    --border: rgba(198,165,107,0.25);
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background:
        radial-gradient(
            circle at 10% 5%,
            rgba(198,165,107,0.13),
            transparent 30%
        ),
        radial-gradient(
            circle at 90% 15%,
            rgba(184,200,217,0.10),
            transparent 30%
        ),
        linear-gradient(
            135deg,
            #0C0E12,
            #171A21 55%,
            #101319
        );
    color: var(--white);
}

.block-container {
    padding-top: 2rem;
    max-width: 1500px;
}

section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #191C24,
        #101217
    );
    border-right: 1px solid var(--border);
}

section[data-testid="stSidebar"] * {
    color: var(--white);
}

h1, h2, h3 {
    font-family: 'Manrope', sans-serif !important;
    color: var(--white) !important;
    font-weight: 800 !important;
}

h1 {
    background: linear-gradient(
        100deg,
        #F5F2EC,
        #E7D2A6,
        #B8C8D9
    );
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}

p, label, span {
    color: var(--white);
}

.metric-card {
    background: linear-gradient(
        145deg,
        rgba(43,46,55,0.90),
        rgba(24,27,34,0.95)
    );
    border: 1px solid var(--border);
    border-radius: 18px;
    padding: 22px;
    min-height: 125px;
    box-shadow: 0 12px 35px rgba(0,0,0,0.24);
    backdrop-filter: blur(18px);
    transition: 0.3s;
}

.metric-card:hover {
    transform: translateY(-4px);
    border-color: var(--gold);
    box-shadow: 0 12px 35px rgba(198,165,107,0.13);
}

.metric-label {
    color: var(--muted);
    font-size: 12px;
    letter-spacing: 1.3px;
    text-transform: uppercase;
    font-weight: 700;
}

.metric-value {
    color: var(--gold-light);
    font-size: 29px;
    font-family: 'Manrope', sans-serif;
    font-weight: 800;
    margin-top: 10px;
}

.metric-sub {
    color: var(--ice);
    font-size: 12px;
    margin-top: 5px;
}

.stButton > button,
.stDownloadButton > button {
    background: linear-gradient(
        110deg,
        #A9854F,
        #E7D2A6,
        #A9854F
    );
    color: #171717 !important;
    border: none;
    border-radius: 10px;
    font-weight: 800;
    padding: 10px 20px;
    transition: 0.25s;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 22px rgba(198,165,107,0.25);
}

.stTextInput input,
.stNumberInput input,
.stDateInput input,
.stTimeInput input {
    background: #20242D !important;
    color: white !important;
    border: 1px solid var(--border) !important;
    border-radius: 10px !important;
}

.stTextArea textarea {
    background: #20242D !important;
    color: white !important;
}

.stAlert {
    background: rgba(198,165,107,0.09);
    border: 1px solid var(--border);
    border-radius: 12px;
}

hr {
    border-color: var(--border);
}

footer {
    visibility: hidden;
}

#MainMenu {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# SESSION STATE
# =========================================================

if "orders" not in st.session_state:
    st.session_state.orders = sample_orders()

if "fleet" not in st.session_state:
    st.session_state.fleet = sample_fleet()

if "result" not in st.session_state:
    st.session_state.result = None

if "graph" not in st.session_state:
    st.session_state.graph = None

if "nodes" not in st.session_state:
    st.session_state.nodes = None

if "distance_matrix" not in st.session_state:
    st.session_state.distance_matrix = None

if "time_matrix" not in st.session_state:
    st.session_state.time_matrix = None


# =========================================================
# HELPER FUNCTIONS
# =========================================================

def metric_card(label, value, subtitle=""):

    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-sub">{subtitle}</div>
    </div>
    """, unsafe_allow_html=True)


def format_minutes(minutes):

    minutes = int(minutes)

    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def get_locations():

    locations = [{
        "lat": DEPOT["lat"],
        "lon": DEPOT["lon"]
    }]

    for _, order in st.session_state.orders.iterrows():

        locations.append({
            "lat": float(order["lat"]),
            "lon": float(order["lon"])
        })

    return locations


def reset_optimisation():

    st.session_state.result = None
    st.session_state.nodes = None
    st.session_state.distance_matrix = None
    st.session_state.time_matrix = None


def create_base_map():

    return folium.Map(
        location=[DEPOT["lat"], DEPOT["lon"]],
        zoom_start=13,
        tiles="OpenStreetMap",
        control_scale=True
    )


# =========================================================
# SIDEBAR
# =========================================================

with st.sidebar:

    st.markdown("""
    <div style="padding:10px 0 20px 0;">

        <div style="
            font-size:12px;
            letter-spacing:3px;
            color:#C6A56B;
            font-weight:800;">
            NEXUS SYSTEMS
        </div>

        <div style="
            font-size:27px;
            font-weight:800;
            color:#F5F2EC;
            margin-top:5px;">
            ROUTE<span style="color:#C6A56B;">IQ</span>
        </div>

        <div style="
            color:#9299A5;
            font-size:11px;
            letter-spacing:1px;">
            LAST-MILE INTELLIGENCE
        </div>

    </div>
    """, unsafe_allow_html=True)

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Orders",
            "Fleet Management",
            "Route Optimisation",
            "Route Map",
            "Urgent Orders",
            "Driver Manifest",
            "Analytics"
        ]
    )

    st.divider()

    st.markdown("### SYSTEM STATUS")

    st.success("Application Online")

    if st.session_state.graph is not None:
        st.success("Road Network Loaded")
    else:
        st.info("Road Network Not Loaded")

    st.markdown("""
    <div style="
        margin-top:35px;
        color:#9299A5;
        font-size:11px;
        line-height:1.8;">
        PS-07 | LAST-MILE DELIVERY<br>
        CPU-BASED OPTIMISATION<br>
        OPEN-SOURCE TECHNOLOGY
    </div>
    """, unsafe_allow_html=True)


# =========================================================
# PAGE 1: DASHBOARD
# =========================================================

if page == "Dashboard":

    st.title("Last-Mile Command Center")

    st.caption(
        "Intelligent delivery operations | Kurnool, Andhra Pradesh"
    )

    orders = st.session_state.orders
    fleet = st.session_state.fleet
    result = st.session_state.result

    total_distance = (
        result["distance_km"]
        if result and result["success"]
        else 0
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        metric_card(
            "TOTAL ORDERS",
            len(orders),
            "Active delivery requests"
        )

    with col2:
        metric_card(
            "FLEET SIZE",
            len(fleet),
            "Available vehicles"
        )

    with col3:
        metric_card(
            "TOTAL DEMAND",
            int(orders["demand"].sum()),
            "Delivery units"
        )

    with col4:
        metric_card(
            "ROUTE DISTANCE",
            f"{total_distance} km",
            "Latest optimised distance"
        )

    st.write("")

    left, right = st.columns([1.5, 1])

    with left:

        st.markdown("### Delivery Overview")

        chart_data = pd.DataFrame({
            "Category": [
                "Orders",
                "Vehicles",
                "Demand"
            ],
            "Count": [
                len(orders),
                len(fleet),
                int(orders["demand"].sum())
            ]
        })

        fig = px.bar(
            chart_data,
            x="Category",
            y="Count",
            color="Category",
            color_discrete_sequence=[
                "#C6A56B",
                "#B8C8D9",
                "#A66C5B"
            ]
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            showlegend=False
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        st.markdown("### Operational Summary")

        if result and result["success"]:

            st.success("Optimised routes available")

            st.metric(
                "Distance",
                f'{result["distance_km"]} km'
            )

            st.metric(
                "Solver Time",
                f'{result["solve_time"]} seconds'
            )

            st.metric(
                "Vehicles Used",
                len(result["routes"])
            )

        else:

            st.info(
                "Run route optimisation to generate "
                "your operational summary."
            )

    st.markdown("### Recent Delivery Orders")

    st.dataframe(
        orders.head(10),
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# PAGE 2: ORDERS
# =========================================================

elif page == "Orders":

    st.title("Order Management")

    st.caption("Manage customer orders and delivery requirements.")

    tab1, tab2, tab3 = st.tabs([
        "All Orders",
        "Add Order",
        "Upload CSV"
    ])

    with tab1:

        st.dataframe(
            st.session_state.orders,
            use_container_width=True,
            hide_index=True
        )

        if st.button("Restore Sample Orders"):

            st.session_state.orders = sample_orders()

            reset_optimisation()

            st.success("Sample orders restored.")

            st.rerun()

    with tab2:

        with st.form("add_order_form"):

            st.markdown("### Add Delivery Order")

            col1, col2 = st.columns(2)

            with col1:

                order_id = st.text_input("Order ID")

                customer = st.text_input("Customer Name")

                latitude = st.number_input(
                    "Latitude",
                    value=15.8300,
                    format="%.6f"
                )

                longitude = st.number_input(
                    "Longitude",
                    value=78.0400,
                    format="%.6f"
                )

            with col2:

                demand = st.number_input(
                    "Demand",
                    min_value=1,
                    max_value=100,
                    value=1
                )

                earliest = st.number_input(
                    "Earliest Time (minutes)",
                    min_value=0,
                    max_value=1439,
                    value=540
                )

                latest = st.number_input(
                    "Latest Time (minutes)",
                    min_value=0,
                    max_value=1439,
                    value=720
                )

            submitted = st.form_submit_button("Add Order")

            if submitted:

                if not order_id.strip() or not customer.strip():

                    st.error("Enter Order ID and customer name.")

                elif not (
                    15.0 <= latitude <= 16.5
                    and 77.0 <= longitude <= 79.0
                ):

                    st.error("Enter valid coordinates near Kurnool.")

                elif earliest > latest:

                    st.error("Invalid delivery time window.")

                elif order_id in st.session_state.orders["order_id"].values:

                    st.error("Order ID already exists.")

                else:

                    new_order = pd.DataFrame([{
                        "order_id": order_id,
                        "customer": customer,
                        "lat": latitude,
                        "lon": longitude,
                        "demand": demand,
                        "earliest": earliest,
                        "latest": latest
                    }])

                    st.session_state.orders = pd.concat(
                        [
                            st.session_state.orders,
                            new_order
                        ],
                        ignore_index=True
                    )

                    reset_optimisation()

                    st.success("Order added successfully.")

                    st.rerun()

    with tab3:

        st.markdown("### Upload Order Dataset")

        st.info(
            "Required columns: order_id, customer, lat, lon, "
            "demand, earliest, latest"
        )

        uploaded = st.file_uploader(
            "Upload CSV file",
            type=["csv"]
        )

        if uploaded is not None:

            try:

                data = pd.read_csv(uploaded)

                st.dataframe(
                    data.head(),
                    use_container_width=True
                )

                if st.button("Import Orders"):

                    valid, message = validate_orders(data)

                    if valid:

                        st.session_state.orders = data

                        reset_optimisation()

                        st.success(message)

                        st.rerun()

                    else:

                        st.error(message)

            except Exception as error:

                st.error(f"CSV error: {error}")


# =========================================================
# PAGE 3: FLEET MANAGEMENT
# =========================================================

elif page == "Fleet Management":

    st.title("Fleet Management")

    fleet = st.session_state.fleet

    col1, col2, col3 = st.columns(3)

    with col1:

        metric_card(
            "TOTAL VEHICLES",
            len(fleet),
            "Configured fleet"
        )

    with col2:

        metric_card(
            "TOTAL CAPACITY",
            int(fleet["capacity"].sum()),
            "Combined unit capacity"
        )

    with col3:

        metric_card(
            "TOTAL DEMAND",
            int(st.session_state.orders["demand"].sum()),
            "Current delivery demand"
        )

    st.markdown("### Current Fleet")

    st.dataframe(
        fleet,
        use_container_width=True,
        hide_index=True
    )

    with st.form("fleet_form"):

        col1, col2 = st.columns(2)

        with col1:

            vehicle_count = st.number_input(
                "Number of Vehicles",
                min_value=1,
                max_value=30,
                value=len(fleet)
            )

        with col2:

            capacity = st.number_input(
                "Capacity per Vehicle",
                min_value=1,
                max_value=100,
                value=int(fleet["capacity"].iloc[0])
            )

        if st.form_submit_button("Update Fleet"):

            st.session_state.fleet = sample_fleet(
                int(vehicle_count),
                int(capacity)
            )

            reset_optimisation()

            st.success("Fleet updated.")

            st.rerun()


# =========================================================
# PAGE 4: ROUTE OPTIMISATION
# =========================================================

elif page == "Route Optimisation":

    st.title("Intelligent Route Optimisation")

    st.caption(
        "Vehicle routing with delivery time windows "
        "and vehicle capacity constraints."
    )

    orders = st.session_state.orders
    fleet = st.session_state.fleet

    col1, col2, col3 = st.columns(3)

    with col1:

        metric_card(
            "ORDERS",
            len(orders),
            "Delivery destinations"
        )

    with col2:

        metric_card(
            "VEHICLES",
            len(fleet),
            "Available vehicles"
        )

    with col3:

        metric_card(
            "TOTAL CAPACITY",
            int(fleet["capacity"].sum()),
            "Available units"
        )

    st.markdown("### Shift Configuration")

    col1, col2 = st.columns(2)

    with col1:

        shift_start = st.time_input(
            "Shift Start",
            value=datetime.strptime(
                "08:00",
                "%H:%M"
            ).time()
        )

    with col2:

        shift_end = st.time_input(
            "Shift End",
            value=datetime.strptime(
                "20:00",
                "%H:%M"
            ).time()
        )

    start_minutes = shift_start.hour * 60 + shift_start.minute

    end_minutes = shift_end.hour * 60 + shift_end.minute

    if st.button(
        "GENERATE OPTIMISED ROUTES",
        use_container_width=True
    ):

        if len(orders) == 0:

            st.error("No orders available.")

        elif len(fleet) == 0:

            st.error("No vehicles configured.")

        elif start_minutes >= end_minutes:

            st.error("Shift end must be after shift start.")

        elif int(orders["demand"].sum()) > int(fleet["capacity"].sum()):

            st.error(
                "Total demand exceeds available fleet capacity."
            )

        else:

            with st.spinner(
                "Loading road network and optimising routes..."
            ):

                try:

                    valid, message = validate_orders(orders)

                    if not valid:

                        st.error(message)

                    else:

                        if st.session_state.graph is None:

                            st.session_state.graph = get_road_graph()

                        locations = get_locations()

                        distance_matrix, time_matrix, nodes = build_matrices(
                            st.session_state.graph,
                            locations
                        )

                        st.session_state.distance_matrix = distance_matrix

                        st.session_state.time_matrix = time_matrix

                        st.session_state.nodes = nodes

                        result = solve_cvrptw(
                            distance_matrix,
                            time_matrix,
                            orders,
                            fleet,
                            shift_start=start_minutes,
                            shift_end=end_minutes
                        )

                        st.session_state.result = result

                        if result["success"]:

                            st.success(
                                "Optimisation completed successfully!"
                            )

                        else:

                            st.error(result["message"])

                except Exception as error:

                    st.error(f"Optimisation error: {error}")

    result = st.session_state.result

    if result:

        if result["success"]:

            st.markdown("### Optimisation Results")

            col1, col2, col3 = st.columns(3)

            with col1:

                metric_card(
                    "TOTAL DISTANCE",
                    f'{result["distance_km"]} km',
                    "Optimised road distance"
                )

            with col2:

                metric_card(
                    "SOLVE TIME",
                    f'{result["solve_time"]} sec',
                    "Solver execution time"
                )

            with col3:

                metric_card(
                    "VEHICLES USED",
                    len(result["routes"]),
                    "Assigned vehicles"
                )

            for route in result["routes"]:

                with st.expander(
                    f'{route["vehicle"]} - {len(route["stops"])} stops',
                    expanded=True
                ):

                    for index, stop in enumerate(route["stops"], 1):

                        st.write(
                            f'**Stop {index}:** '
                            f'{stop["order_id"]} | '
                            f'{stop["customer"]} | '
                            f'ETA {format_minutes(stop["arrival"])} | '
                            f'Demand {stop["demand"]}'
                        )

        else:

            st.error(result["message"])


# =========================================================
# PAGE 5: FREE ROUTE MAP
# =========================================================

elif page == "Route Map":

    st.title("Delivery Route Visualisation")

    st.caption(
        "Free interactive map using Folium and OpenStreetMap. "
        "No Google Maps API key or Mapbox token required."
    )

    orders = st.session_state.orders

    result = st.session_state.result

    # Create free OpenStreetMap
    road_map = folium.Map(
        location=[
            DEPOT["lat"],
            DEPOT["lon"]
        ],
        zoom_start=13,
        tiles="OpenStreetMap",
        control_scale=True
    )

    # Depot marker
    folium.Marker(
        location=[
            DEPOT["lat"],
            DEPOT["lon"]
        ],
        popup="Kurnool Main Depot",
        tooltip="Main Delivery Depot",
        icon=folium.Icon(
            color="orange",
            icon="home"
        )
    ).add_to(road_map)

    # Customer markers
    for _, order in orders.iterrows():

        folium.Marker(
            location=[
                float(order["lat"]),
                float(order["lon"])
            ],
            popup=(
                f"<b>Order:</b> {order['order_id']}<br>"
                f"<b>Customer:</b> {order['customer']}<br>"
                f"<b>Demand:</b> {order['demand']}"
            ),
            tooltip=str(order["order_id"]),
            icon=folium.Icon(
                color="blue",
                icon="shopping-cart"
            )
        ).add_to(road_map)

    # Route colours
    route_colors = [
        "#C6A56B",
        "#B8C8D9",
        "#A66C5B",
        "#E7D2A6",
        "#78899B",
        "#D4A373"
    ]

    # Draw actual road routes
    if result and result["success"]:

        if (
            st.session_state.graph is not None
            and st.session_state.nodes is not None
        ):

            for route_index, route in enumerate(result["routes"]):

                color = route_colors[
                    route_index % len(route_colors)
                ]

                previous_node = st.session_state.nodes[0]

                for stop in route["stops"]:

                    matching_orders = orders[
                        orders["order_id"] == stop["order_id"]
                    ]

                    if matching_orders.empty:
                        continue

                    order_index = matching_orders.index[0]

                    current_node = st.session_state.nodes[
                        order_index + 1
                    ]

                    try:

                        path = get_path_coordinates(
                            st.session_state.graph,
                            previous_node,
                            current_node
                        )

                        folium.PolyLine(
                            path,
                            color=color,
                            weight=6,
                            opacity=0.9,
                            tooltip=route["vehicle"]
                        ).add_to(road_map)

                    except Exception as error:

                        st.warning(
                            f"Unable to draw a route segment: {error}"
                        )

                    previous_node = current_node

                # Return route to depot
                depot_node = st.session_state.nodes[0]

                try:

                    return_path = get_path_coordinates(
                        st.session_state.graph,
                        previous_node,
                        depot_node
                    )

                    folium.PolyLine(
                        return_path,
                        color=color,
                        weight=4,
                        opacity=0.7,
                        dash_array="8, 8"
                    ).add_to(road_map)

                except Exception as error:

                    st.warning(
                        f"Unable to draw return route: {error}"
                    )

        else:

            st.warning(
                "Route data exists, but road-network information "
                "is unavailable. Customer markers are still shown."
            )

    else:

        st.info(
            "Customer markers are displayed. "
            "Run Route Optimisation to generate vehicle routes."
        )

    # Display map
    st_folium(
        road_map,
        width=None,
        height=650,
        returned_objects=[]
    )

    st.markdown("### Map Information")

    col1, col2, col3 = st.columns(3)

    with col1:

        metric_card(
            "CUSTOMER LOCATIONS",
            len(orders),
            "Delivery destinations"
        )

    with col2:

        metric_card(
            "DEPOT",
            "Kurnool",
            "Distribution centre"
        )

    with col3:

        metric_card(
            "ROUTE STATUS",
            "Optimised" if result and result["success"] else "Pending",
            "Current route solution"
        )

    st.markdown("### Route Legend")

    for index, route in enumerate(
        result["routes"] if result and result["success"] else []
    ):

        color = route_colors[index % len(route_colors)]

        st.markdown(
            f'<span style="color:{color};">●</span> '
            f'**{route["vehicle"]}** — '
            f'{len(route["stops"])} stops',
            unsafe_allow_html=True
        )


# =========================================================
# PAGE 6: URGENT ORDERS
# =========================================================

elif page == "Urgent Orders":

    st.title("Dynamic Order Insertion")

    st.caption(
        "Insert urgent orders during delivery operations "
        "and recalculate vehicle routes."
    )

    with st.form("urgent_order_form"):

        st.markdown("### Emergency Delivery")

        col1, col2 = st.columns(2)

        with col1:

            urgent_id = st.text_input(
                "Urgent Order ID",
                value="URGENT001"
            )

            urgent_customer = st.text_input(
                "Customer Name",
                value="Emergency Customer"
            )

            urgent_lat = st.number_input(
                "Latitude",
                value=15.8320,
                format="%.6f"
            )

        with col2:

            urgent_lon = st.number_input(
                "Longitude",
                value=78.0420,
                format="%.6f"
            )

            urgent_demand = st.number_input(
                "Demand",
                min_value=1,
                max_value=100,
                value=1
            )

            urgent_latest = st.number_input(
                "Latest Delivery Time",
                min_value=0,
                max_value=1439,
                value=720
            )

        submitted = st.form_submit_button(
            "INSERT URGENT ORDER"
        )

        if submitted:

            if not urgent_id.strip() or not urgent_customer.strip():

                st.error("Enter an order ID and customer name.")

            elif not (
                15.0 <= urgent_lat <= 16.5
                and 77.0 <= urgent_lon <= 79.0
            ):

                st.error("Enter valid coordinates near Kurnool.")

            elif urgent_id in st.session_state.orders["order_id"].values:

                st.error("This order ID already exists.")

            else:

                new_order = pd.DataFrame([{
                    "order_id": urgent_id,
                    "customer": urgent_customer,
                    "lat": urgent_lat,
                    "lon": urgent_lon,
                    "demand": urgent_demand,
                    "earliest": 540,
                    "latest": urgent_latest
                }])

                st.session_state.orders = pd.concat(
                    [
                        st.session_state.orders,
                        new_order
                    ],
                    ignore_index=True
                )

                reset_optimisation()

                st.success(
                    "Urgent order added. Re-optimise to update routes."
                )

                st.rerun()

    st.markdown("### Current Delivery Orders")

    st.dataframe(
        st.session_state.orders,
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# PAGE 7: DRIVER MANIFEST
# =========================================================

elif page == "Driver Manifest":

    st.title("Driver Delivery Manifest")

    st.caption(
        "Download delivery schedules for assigned vehicles."
    )

    result = st.session_state.result

    if result and result["success"]:

        manifest = create_manifest(result["routes"])

        st.markdown("### Delivery Schedule")

        st.dataframe(
            manifest,
            use_container_width=True,
            hide_index=True
        )

        csv_data = manifest.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            "DOWNLOAD CSV MANIFEST",
            data=csv_data,
            file_name="PS07_Driver_Manifest.csv",
            mime="text/csv",
            use_container_width=True
        )

        try:

            pdf_data = create_pdf(manifest)

            st.download_button(
                "DOWNLOAD PDF MANIFEST",
                data=pdf_data,
                file_name="PS07_Driver_Manifest.pdf",
                mime="application/pdf",
                use_container_width=True
            )

        except Exception as error:

            st.error(f"PDF generation error: {error}")

    else:

        st.warning(
            "Generate optimised routes before downloading manifests."
        )


# =========================================================
# PAGE 8: ANALYTICS
# =========================================================

elif page == "Analytics":

    st.title("Advanced Delivery Analytics")

    st.caption(
        "Travel-time prediction, fleet comparison "
        "and order demand analysis."
    )

    orders = st.session_state.orders

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("### Traffic-Aware Travel Time")

        base_time = st.number_input(
            "Base Travel Time (minutes)",
            min_value=1,
            max_value=300,
            value=20
        )

        hour = st.slider(
            "Select Hour",
            min_value=0,
            max_value=23,
            value=18
        )

        predicted_time = predict_travel_time(
            base_time,
            hour
        )

        metric_card(
            "PREDICTED TRAVEL TIME",
            f"{predicted_time} min",
            f"Estimated traffic at {hour:02d}:00"
        )

        if predicted_time > base_time:

            st.warning("Higher traffic conditions predicted.")

        else:

            st.success("Faster travel conditions predicted.")

    with col2:

        st.markdown("### Fleet Capacity Analysis")

        maximum_vehicles = st.slider(
            "Vehicles to Compare",
            min_value=1,
            max_value=10,
            value=5
        )

        comparison = fleet_comparison(
            orders,
            maximum_vehicles
        )

        st.dataframe(
            comparison,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    st.markdown("### Fleet Capacity Visualisation")

    fig = px.bar(
        comparison,
        x="Vehicles",
        y="Available capacity",
        color="Available capacity",
        color_continuous_scale=[
            "#55402B",
            "#A9854F",
            "#C6A56B",
            "#E7D2A6"
        ],
        title="Available Capacity by Fleet Size"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        coloraxis_showscale=False
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown("### Order Demand Distribution")

    demand_data = orders.groupby(
        "demand"
    ).size().reset_index(name="Number of Orders")

    demand_data["demand"] = demand_data["demand"].astype(str)

    pie = px.pie(
        demand_data,
        names="demand",
        values="Number of Orders",
        hole=0.55,
        color_discrete_sequence=[
            "#C6A56B",
            "#B8C8D9",
            "#A66C5B",
            "#E7D2A6",
            "#78899B"
        ]
    )

    pie.update_layout(
        template="plotly_dark",
        paper_bgcolor="rgba(0,0,0,0)",
        title="Orders by Demand"
    )

    st.plotly_chart(
        pie,
        use_container_width=True
    )


# =========================================================
# FOOTER
# =========================================================

st.divider()

st.markdown("""
<div style="
    text-align:center;
    color:#9299A5;
    font-size:12px;
    padding:12px;">

    <span style="
        color:#C6A56B;
        font-weight:800;">
        ROUTEIQ
    </span>

    &nbsp; | &nbsp;

    PS-07 LAST-MILE DELIVERY ROUTE OPTIMISATION

    &nbsp; | &nbsp;

    OPEN-SOURCE TECHNOLOGY

</div>
""", unsafe_allow_html=True)
