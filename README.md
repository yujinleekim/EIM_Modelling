# EIM Energy Hub Modelling

Optimization model for a multi-energy system developed for the **Energy Innovation & Management (EIM)** course at ETH Zurich.

This repository contains a Python-based energy hub model that determines the optimal design and operation of a multi-energy system over a representative year.

---

## Repository Structure


EIM_MODELLING
│
├── data/
│ ├── demands.csv
│ ├── solar.csv
│ └── wind.csv
│
├── documentation/
│
├── model/
│ └── EnergyHub.py
│
├── results/
│
├── .gitignore
└── README.md


---

## Model Description

The energy hub model optimizes the design and operation of a multi-energy system including:

- Gas boiler  
- CHP engine  
- Ground-source heat pump (GSHP)  
- PV panels  
- Wind turbine  
- Battery storage  
- Thermal storage  

The model determines:
- Optimal technology selection
- Optimal capacity sizing
- Optimal hourly operation
- Minimum cost or minimum CO₂ emissions

---

## Requirements

Install Python dependencies:

```bash
pip install numpy pandas matplotlib cvxpy

Optional (recommended solver):

pip install mosek
Input Data

All input data is stored in the data/ folder:

File	Description
demands.csv	Electricity and heat demand time series
solar.csv	Solar radiation data
wind.csv	Wind speed data

All data should contain 8760 hourly values representing one year.

Running the Model
python model/EnergyHub.py
Outputs

Model outputs are stored in:

results/

These may include:

Optimal capacities
Energy flows
System cost
CO₂ emissions
Optimization Horizon
8760 hourly time steps (1 representative year)
Objective Functions

The model can optimize for:

Minimum total system cost
Minimum CO₂ emissions
Authors

Energy Innovation & Management
ETH Zurich
March 2026

Notes
Ensure input data has consistent time resolution
CSV format is required for input files
Units must match model assumptions
License

Academic use only