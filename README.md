# District Heating MES Optimization — Holcim Siggenthal

Optimal design of a multi-energy system (MES) for a Swiss district heating network around Holcim's Siggenthal cement plant in Würenlingen. Built on the base Energy Hub model for the *Energy Innovation & Management* course (ETH Zurich, Spring 2026).

## Case Study

A district heating network serving an urban neighborhood near the Siggenthal cement plant (~5 GWh/year heating demand). The system leverages **waste heat from cement production** as a primary heat source, coupled with renewable electricity (PV, wind) and heat pumps — with optional Carbon Capture and Storage (CCS) to address hard-to-abate cement plant emissions.

**Sector coupling:** Industry (cement waste heat) × Heating × Electricity

## Technologies Modeled

| Technology | Role |
|---|---|
| Waste heat recovery | Primary heat source from Holcim Siggenthal |
| Ground-source heat pump (GSHP) | Heat generation from grid/renewable electricity |
| Natural gas boiler | Backup heat supply |
| PV panels | On-site electricity generation (max 48.3 m²) |
| Wind turbines | Electricity generation (max 37,200 kW) |
| Thermal storage tank | Heat flexibility |
| Battery | Electricity flexibility |
| CCS *(ExtraMile.py)* | CO₂ capture from cement flue gases |

> The CHP engine is included in the codebase but currently commented out.

## Requirements

- Python 3.x
- [CVXPY](https://www.cvxpy.org/install/) with CLARABEL solver (default)
- pandas, numpy, matplotlib

```bash
pip install cvxpy pandas numpy matplotlib
```

## Data Files

Place the following CSVs in the `data/` directory:

| File | Description | Source |
|---|---|---|
| `heating_demand.csv` | Hourly heat demand [kWh] | nPro App + Open Power System Data |
| `solar.csv` | Hourly solar radiation [kWh/m²] | renewables.ninja |
| `wind.csv` | Hourly wind speed [m/s] | renewables.ninja |
| `siggenthal_waste_heat_profile.csv` | Hourly waste heat from cement plant [kWh] | Estimated from Holcim Siggenthal |

> `cement_emissions.csv` is auto-generated from the waste heat profile on first run.

## Usage

```bash
# Base model (cost or CO₂ minimization)
python model/EnergyHub.py

# Extended model with CCS (extra mile)
python model/ExtraMile.py
```

To switch between objectives, edit the following line in either script:

```python
objective = cost   # Minimize total system cost (NPV over 25 years)
# objective = co2  # Minimize total CO₂ emissions over 25 years
```

## Key Parameters

| Parameter | Value | Source |
|---|---|---|
| Natural gas price | 0.123 CHF/kWh | globalpetrolprices.com |
| Electricity price | 0.237 CHF/kWh | globalpetrolprices.com |
| Feed-in tariff | 0.0832 CHF/kWh | Swiss Federal Office of Energy |
| Discount rate | 4% | Swiss economics WACC report |
| Gas price escalation | 6%/yr | Swiss Federal Office of Energy |
| Electricity price escalation | 4.6%/yr | Swiss Federal Office of Energy |
| CCS abatement cost | 0.157 CHF/kg CO₂ | — |
| Cement plant CO₂ | 450,000 t/yr | — |
| `co2_elec` | 0 kgCO₂/kWh | Swiss grid assumption |

## Outputs

The script prints optimal capacities and objective values, and saves three plots to `results/`:

- `results/fig1_power.png` — Electricity node: PV, wind, GSHP consumption, battery, grid import/export
- `results/fig2_heat.png` — Heat node: waste heat, GSHP, gas boiler, thermal storage
- `results/fig3_gas.png` — Gas node: gas boiler consumption, grid import

## Project Structure

```
├── model/
│   ├── EnergyHub.py       # Base MES optimization model
│   └── ExtraMile.py       # Extended model with CCS
├── data/
│   ├── heating_demand.csv
│   ├── solar.csv
│   ├── wind.csv
│   ├── demands.csv
│   ├── siggenthal_waste_heat_profile.csv
│   ├── Cement_plant_waste_heat_profile_calculati...
│   ├── Ground Irradiation and PV output.csv
│   ├── Enercon E126 7500 Wind generation and ...
│   ├── Wind turbine and PV battery tech data.csv
│   └── cement_emissions.csv                      # auto-generated
├── documentation/
│   ├── EIM_Assignment_Session3_Energy_modelli...
│   ├── Energy_Hub_Documentation.pdf
│   └── Proposal.pdf
├── results/                                      # figures saved here after run
├── .gitignore
└── README.md
```

---
