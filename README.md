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
| CCS *(extra mile)* | CO₂ capture from cement flue gases |
 