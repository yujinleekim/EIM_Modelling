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
cement_total_co2 = 450000000 # kg CO2 per year (Source: https://www.globalcement.com/news/18185-holcim-to-invest-us-278m-in-swiss-cement-plants) 

waste_heat_vals = waste_heat['Waste Heat [kWh]'].values[:Horizon]
cement_co2_profile = (waste_heat_vals / waste_heat_vals.mean()) * (cement_total_co2 / Horizon)

pd.DataFrame(cement_co2_profile.flatten()).to_csv('data/cement_emissions.csv', index=False, header=False)
cement_emissions = pd.read_csv('data/cement_emissions.csv',
                            names=['CO2 Emissions [kg]'],
                            header=None)

ccs_eff = 0.9 # CCS efficiency [%]

heat_intensity = 0.855 # Heat input per unit CO2 captured [kWh/kg] (Source: https://www.bafu.admin.ch/dam/it/sd-web/PG4gu60Tb5qq/decarbonizing-cement.pdf)
elec_intensity = 0.129 # Electricity input per unit CO2 captured [kWh/kg] (Source: https://www.bafu.admin.ch/dam/it/sd-web/PG4gu60Tb5qq/decarbonizing-cement.pdf)

co2_intensity_g = 0 # grid emissions intensity [kg/kWh]
co2_intensity_h = 0.198 # heating emissions intensity [kg/kWh]

ccs = cp.Variable(Horizon) # Carbon Capture [kg CO2]

E_in_ccs = cp.Variable(Horizon) # CCS electricity input [kWh]
H_in_ccs = cp.Variable(Horizon) # CCS heat input [kWh]

ccs_con = [ccs >= 0, ccs <= ccs_eff*cement_emissions['CO2 Emissions [kg]'].values[:Horizon],
           ccs == E_in_ccs/elec_intensity, H_in_ccs == E_in_ccs*heat_intensity/elec_intensity]

cost = cp.sum(cost_ab*ccs)

ccs_emissions = E_in_ccs*co2_intensity_g + H_in_ccs*co2_intensity_h

co2 = cp.sum(cement_emissions['CO2 Emissions [kg]'].values[:Horizon] + ccs_emissions - ccs)

objective = co2

prob = cp.Problem(cp.Minimize(objective), ccs_con)

prob.solve(solver='CLARABEL')

# Output objective function value
# ================================
print('The value of the total system cost is equal to: ', str(cost.value), ' CHF, EUR, USD')
print('The value of the total system emissions is equal to: ', str(co2.value), ' kg CO_2')
print('The percentage of CO_2 abated is equal to: ', str(100*(1-co2.value/cement_total_co2)), '%')

plt.figure()
plt.bar(['Without CCS', 'With CCS'],[cement_total_co2,co2.value])
plt.ylabel("Emissions [kg CO_2]")
plt.title("Cement Plant Emissions")
plt.tight_layout()
plt.savefig('results/ccs_emissions.png', bbox_inches='tight')
plt.close()

plt.figure()
plt.plot(np.arange(0, Horizon),E_in_ccs.value, label = 'Electricity')
plt.plot(np.arange(0, Horizon),H_in_ccs.value, label = 'Heat')
plt.xlabel('Time/Hours')
plt.ylabel('Energy used for CCS (kWh)')
plt.legend()
plt.tight_layout()
plt.savefig('results/ccs_energy.png', bbox_inches='tight')
plt.close()