import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

import cvxpy as cp

waste_heat = pd.read_csv('data/siggenthal_waste_heat_profile.csv',
                            names=['Waste Heat [kWh]'],
                            header=None)

Horizon = 8760 
## CCS
# ========================
cost_ab = 0.157 # Abatement cost CCS [CHF/kg]
cement_total_co2 = 450000000 # kg CO2 per year

waste_heat_vals = waste_heat['Waste Heat [kWh]'].values[:Horizon]
cement_co2_profile = (waste_heat_vals / waste_heat_vals.mean()) * (cement_total_co2 / Horizon)

pd.DataFrame(cement_co2_profile.flatten()).to_csv('data/cement_emissions.csv', index=False, header=False)
cement_emissions = pd.read_csv('data/cement_emissions.csv')

ccs_eff = 0.9 # CCS efficiency [%]

heat_intensity = 0.00086 # Heat input per unit CO2 captured [kWh/kg]
elec_intensity = 0.00013 # Electricity input per unit CO2 captured [kWh/kg]

co2_intensity_g = 0.128 # grid emissions intensity [kg/kWh]
co2_intensity_h = 0.198 # heating emissions intensity [kg/kWh]

ccs = cp.variable(Horizon) # Carbon Capture [kg CO2]

E_in_ccs = cp.Variable(Horizon) # CCS electricity input [kWh]
H_in_ccs = cp.Variable(Horizon) # CCS heat input [kWh]

ccs_emissions = cp.Variable(Horizon) # Emissions caused by CCS [kg CO2]

net_emissions_cement = cp.Variable(Horizon)

ccs_con = [ccs >= 0, ccs <= ccs_eff*cement_emissions['CO2 Emissions [kg]'].values[:Horizon], 
           H_in_ccs == E_in_ccs*heat_intensity/elec_intensity, 
           ccs_emissions == E_in_ccs*co2_intensity_g + H_in_ccs*co2_intensity_h,
           net_emissions_cement == cement_emissions + ccs_emissions - ccs]