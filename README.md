[PS07_Premium_System_Architecture (1).pdf](https://github.com/user-attachments/files/36038356/PS07_Premium_System_Architecture.1.pdf)
# PS-07: Last-Mile Delivery Route Optimisation
### Domain: Retail & Supply Chain Management (SCM)

## 1. Business Context

A quick-commerce company in Kurnool delivers hundreds of orders every day using a small fleet of vehicles. Poor route planning leads to late deliveries, increased travel distances and high fuel costs.

This project focuses on planning efficient daily delivery routes while respecting vehicle capacity and customer delivery time windows.

## 2. Problem Statement

To develop an intelligent Last-Mile Delivery Route Optimisation system that efficiently plans delivery routes for multiple vehicles by considering vehicle capacity, delivery time windows and real road distances.

The system aims to minimise delivery distance, reduce fuel costs and improve on-time delivery performance.

## 3. Project Objectives

- Optimise daily delivery routes for multiple vehicles.
- Reduce unnecessary travel distance and fuel consumption.
- Ensure deliveries are completed within specified time windows.
- Respect vehicle load and capacity constraints.
- Re-optimise routes when urgent orders are added during the day.
- Improve overall delivery efficiency.

## 4. Functional Requirements

### 4.1 Vehicle Routing with Capacity and Time Windows (CVRPTW)
- Generate optimised routes for multiple delivery vehicles.
- Consider vehicle capacity constraints.
- Respect customer delivery time windows.

### 4.2 Real Road Route Visualisation
- Display routes for each vehicle on a map.
- Use real road distances instead of straight-line distances.
- Visualise delivery stops and vehicle routes.

### 4.3 Mid-Day Route Re-optimisation
- Allow urgent orders to be added during ongoing deliveries.
- Recalculate delivery routes when new urgent orders arrive.
- Update the delivery sequence based on current conditions.

### 4.4 ETA and Driver Manifest
- Calculate Estimated Time of Arrival (ETA) for every delivery stop.
- Generate driver manifests.
- Support PDF and CSV export formats.

## 5. Non-Functional Requirements

### 5.1 Performance
- Solve routing problems involving 100 delivery stops in under 60 seconds on CPU.

### 5.2 Offline Capability
- Work offline using a cached road network.

### 5.3 Configurability
- Support configurable fleet size.
- Allow configuration of vehicle shift times.
- Support configurable vehicle and operational costs.

## 6. Advanced Features (Stretch Goals)

### 6.1 Travel Time Prediction
- Predict travel times based on the hour of the day.

### 6.2 Cost vs On-Time Delivery Analysis
- Compare delivery costs across different fleet sizes.
- Analyse the trade-off between operational costs and on-time delivery performance.
- Help identify an efficient fleet size.

## 7. Success Metrics

The system will be evaluated using the following metrics:

| Metric | Target / Evaluation |
|---|---|
| Distance Saved | At least 15% compared with Nearest-Neighbour |
| On-Time Delivery | Measure on-time delivery percentage in simulation |
| Solve Time | Measure time required to solve routing problems |

## 8. Datasets

The project uses benchmark and simulated datasets:

1. **Solomon VRPTW Benchmark Instances:** For evaluating vehicle routing with time window constraints.
2. **Simulated Kurnool Orders:** Simulated delivery orders representing local quick-commerce operations.
3. **OpenStreetMap Road Data:** Real road network data for calculating road-based delivery distances.

## 9. Technology Stack

The project uses the following suggested open-source technologies:

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Google OR-Tools | Vehicle routing optimisation |
| OSMnx | Road network data extraction |
| NetworkX | Road network analysis |
| Folium | Interactive route maps |
| Pandas | Data processing and analysis |
| Streamlit | Web application interface |

## 10. Expected Outcome

The expected outcome is an efficient Last-Mile Delivery Route Optimisation system for quick-commerce operations in Kurnool.

The system aims to:
- Generate optimised vehicle delivery routes.
- Reduce delivery distances by at least 15% compared with the Nearest-Neighbour approach.
- Improve on-time delivery performance.
- Support urgent order re-optimisation.
- Provide real-road route maps, ETAs and driver manifests.
- Improve fleet utilisation and reduce operational costs.

## 11. Project Domain

**Retail & Supply Chain Management (SCM)**

**Project ID:** PS-07

**Project Name:** Last-Mile Delivery Route Optimisation

**Project Repository:** AIHack26-PS07-COGNIXA

---

*Note: Success metrics are evaluation targets. Actual performance must be measured and reported after implementation and simulation.*
