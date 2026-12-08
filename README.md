# PS-07: Last-Mile Delivery Route Optimisation

## Project Overview
A quick-commerce company in Kurnool delivers hundreds of orders daily using a small fleet of vehicles. Poor route planning causes delivery delays and increased fuel costs.

This project aims to optimise daily delivery routes while considering vehicle capacity and delivery time windows.

## Problem Statement
To develop an efficient last-mile delivery route optimisation system that reduces travel distance, fuel consumption and delivery delays.

## Proposed Solution
Implement Vehicle Routing Problem with Capacity and Time Windows (CVRPTW) to generate optimised delivery routes for multiple vehicles.

## Key Features
- Vehicle routing with capacity and time window constraints.
- Real-road-distance route visualisation for each vehicle.
- Re-optimisation when urgent orders are added during the day.
- Estimated Time of Arrival (ETA) for every delivery stop.
- Driver manifest generation in PDF/CSV format.

## Functional Requirements
1. Vehicle Routing with Capacity and Time Windows (CVRPTW).
2. Map view of routes per vehicle using real road distances.
3. Re-optimisation for urgent mid-day orders.
4. ETA calculation for every stop.
5. Driver manifest export in PDF/CSV format.

## Non-Functional Requirements
- Solve 100 delivery stops in under 60 seconds on CPU.
- Support offline operation using a cached road network.
- Configurable fleet size, shift times and vehicle costs.

## Advanced Features
- Predict travel time based on the hour of the day.
- Compare delivery costs and on-time performance for different fleet sizes.

## Technologies Used
- Python
- Google OR-Tools
- OSMnx
- NetworkX
- Folium
- Pandas
- Streamlit

## Dataset
- Solomon VRPTW benchmark instances.
- Simulated Kurnool delivery orders.
- OpenStreetMap road network data.

## Success Metrics
- Target at least 15% distance reduction compared with the Nearest Neighbour approach.
- Improve on-time delivery percentage.
- Solve 100 stops in under 60 seconds on CPU.

*Note: These are project target metrics and need to be validated through simulation.*

## Expected Outcome
An efficient last-mile delivery route optimisation system that helps reduce delivery distance, fuel costs and late deliveries while improving fleet utilisation.
