""" Energy Innovation and Management - Spring Semester 2026
 ========================================================================
 Author of original code: M.Hohmann                                         |
 Source: https://hues.empa.ch/index.php/Model:Generic_Energy_Hub_YALMIP     |
 Edited and extended by: G. Mavromatidis (gmavroma@ethz.ch) 28.01.2020      |
 Converted from Matlab to Python by: S. Powell (spowell@ethz.ch) 05.01.2024 |
 ========================================================================
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import cvxpy as cp

# Energy demands
# ===============
def optimize_heat(wh_factor):
    demand_data = pd.read_csv('data/heating_demand.csv',
                                names=['Heating demand [kWh]'],
                                header=None)

    heat_demand = demand_data['Heating demand [kWh]'].values*1000
    elec_demand = heat_demand*0

    # Renewable energy potentials
    # ============================
    solar = pd.read_csv('data/Ground Irradiation and PV output.csv', usecols=[2], header=0, names=['Ground-level solar irradiance (W / m²)'])
    solar['Solar radiation [kWh/m2]'] = solar['Ground-level solar irradiance (W / m²)'] * (1/1000)  # Convert from W/m2 to kW/m2, which is equivalent to kWh/m2 for a 1 hour time step
    wind = pd.read_csv('data/Enercon E126 7500 Wind generation and wind speed.csv', usecols=[3], header=0, names=['wind_speed in m/s'])
    wind['Wind speed [m/s]'] = wind['wind_speed in m/s']

    # Waste heat potential
    # ============================
    waste_heat = pd.read_csv('data/siggenthal_waste_heat_profile.csv',
                                names=['Waste Heat [kWh]'],
                                header=None)

    # Optimization horizon
    # =====================
    Horizon = 8760  # Hours in a calendar year
    # Discounted cash flow calculations
    # ==================================
    d = 0.04  # Interest rate used to discount future operational cashflows (Source: https://swiss-economics.ch/project/items/wacc-f%C3%BCr-schweizer-stromnetze-und-erneuerbare-energien.html)

    # Connections with energy grids at the input of the energy system
    # ================================================================

    # Variable definitions
    # --------------------
    Imp_elec = cp.Variable(Horizon)  # Electricity import from the grid for every time step [kWh]
    Imp_gas = cp.Variable(Horizon)  # Natural gas import from the grid for every time step [kWh]
    Curtail = cp.Variable(Horizon)  # Curtailment variable for excess electricity
    Exp_elec = cp.Variable(Horizon)  # Electricity export from the grid for every time step [kWh] # Beware: if you remove this variable, you will need to create a new variable that makes it possible to curtail excess generation. 

    # Parameter definitions
    # ---------------------
    price_gas = 0.123  # Natural gas price [CHF/kWh] (Source: https://www.globalpetrolprices.com/Switzerland/)
    esc_gas = 0.06  # Escalation rate per year for natural gas price. Calculated from the prices in march of 2020 and march of 2026 in "Price index gas final consumption" graph from Swiss Federal Office of Energy: https://energiedashboard.admin.ch/preise/gas 
    price_elec = 0.237  # Grid electricity price [CHF/kWh] (Source: https://www.globalpetrolprices.com/Switzerland/)
    esc_elec = 0.046  # Escalation rate per year for electricity price. Calculated from the prices in march of 2020 and march of 2026 in "Price index electricity final consumption" graph from Swiss Federal Office of Energy: https://energiedashboard.admin.ch/preise/strom
    exp_price_elec = 0.0832  # Feed-in tariff for exported electricity [CHF/kWh]. Calculated as the average between the quarterly PV and wind feed-in tariff in 2025. Data from Swiss Federal Office of Energy: https://www.bfe.admin.ch/bfe/en/home/promotion/renewable-energy/feed-in-remuneration-at-cost.html#kw-96336
    esc_elec_exp = 0.0415  # Escalation rate per year for feed-in tariff for exported electricity [%]. Calculated from the annual average PV feed-in tariffs in 2018 and 2025. Data from Swiss Federal Office of Energy: https://www.bfe.admin.ch/bfe/en/home/promotion/renewable-energy/feed-in-remuneration-at-cost.html#kw-96336
    co2_gas = 0.198  # Natural gas emission factor [kgCO2/kWh] - Appendix of the assignment description
    co2_elec = 0  # Electricity emission factor [kgCO2/kWh] # 90% of Swiss electricity is hydro and nuclear, so we can assume an average emission factor of 0 for grid electricity (Source: https://www.bfe.admin.ch/bfe/en/home/supply/renewable-energy.html)

    # Constraint definitions
    # ----------------------
    grid_con = [Imp_elec >= 0, Imp_gas >= 0, Curtail >= 0]


    ## Waste Heat (wh)
    # ========================
    waste_heat_np = cp.Variable(Horizon)

    wh_con = [waste_heat_np <= wh_factor*waste_heat['Waste Heat [kWh]'].values[:Horizon], waste_heat_np >= 0]

    ## Natural gas boiler (gb)
    # ========================

    # Parameter definitions
    # ---------------------
    eff_gb = 0.9  # Conversion efficiency of gas boiler (From Appendix of the assignment description)
    cost_gb = 110  # Investment cost for gas boiler [CHF, EUR, USD/kW]  (From Appendix of the assignment description)

    # Capacity variable
    # ------------------
    Cap_gb = cp.Variable(1)  # Capacity of natural gas boiler [kW]

    # Input and output variables
    # --------------------------
    P_in_gb = cp.Variable(Horizon)  # Input energy to natural gas boiler [kWh]
    P_out_gb = cp.Variable(Horizon)  # Heat generation by natural gas boiler [kWh]

    # Gas boiler constraints
    # ----------------------
    gb_con = [Cap_gb >= 0, P_out_gb == P_in_gb * eff_gb, P_in_gb >= 0, P_out_gb >= 0, P_out_gb <= Cap_gb]

    # Ground-source heat pump (gshp)
    # ===============================

    # Parameter definitions
    # ---------------------
    eff_gshp =  4.0  # Conversion efficiency (Coefficient of Performance) of ground-source heat pump
    cost_gshp = 850  # Investment cost for ground-source heat pump [CHF/kW]

    # Capacity variables
    # ------------------
    Cap_gshp = cp.Variable(1)  # Capacity of ground-source heat pump [kW]

    # Input and output variables
    # --------------------------
    P_in_gshp = cp.Variable(Horizon)  # Input energy to ground-source heat pump [kWh]
    P_out_gshp = cp.Variable(Horizon)  # Heat generation by ground-source heat pump [kWh]

    # GSHP constraints
    # ----------------
    gshp_con = [Cap_gshp >= 0, P_out_gshp == P_in_gshp * eff_gshp, P_in_gshp >= 0, P_out_gshp >= 0, P_out_gshp <= Cap_gshp]

    # Combined heat and power engine (chp)
    # =====================================

    """
    # Parameter definitions
    # ---------------------
    eff_elec_chp = XXX  # Electrical efficiency of combined heat and power engine
    eff_heat_chp = XXX  # Thermal efficiency of combined heat and power engine
    cost_chp = XXX  # Investment cost for combined heat and power engine [CHF, EUR, USD/kWe]

    # Capacity variable
    # -----------------
    Cap_chp = cp.Variable(1)  # Electrical capacity of combined heat and power engine [kWe]

    # Input and output variables
    # --------------------------
    P_in_chp = cp.Variable(Horizon)  # Input energy to combined heat and power engine (natural gas) [kWh]
    P_out_heat_chp = cp.Variable(Horizon)  # Heat generation by combined heat and power engine [kWh]
    P_out_elec_chp = cp.Variable(Horizon)  # Electricity generation by combined heat and power engine [kWh]

    # CHP constraints
    # ---------------
    chp_con = [Cap_chp >= 0, P_out_heat_chp == P_in_chp * eff_heat_chp, P_out_elec_chp == P_in_chp * eff_elec_chp,
            P_in_chp >= 0, P_out_heat_chp >= 0, P_out_elec_chp >= 0, P_out_elec_chp <= Cap_chp]
    """
    # Photovoltaic panels
    # ====================

    # Definitions
    # -----------
    eff_pv = 0.15  # Conversion efficiency (Coefficient of Performance) of photovoltaic panels
    cost_pv = 250  # Investment cost for photovoltaic panels [CHF, EUR, USD/m2]
    max_solar_area = 48.3  # Maximum available area to accommodate photovoltaic panels [m2]

    # Capacity variable
    # -----------------
    Cap_pv = cp.Variable(1)  # Capacity of photovoltaic panels [m2]

    # Input and output variables
    # --------------------------
    P_out_pv = cp.Variable(Horizon)  # Electricity generation by photovoltaic panels [kWh]

    # PV constraints
    # --------------
    pv_con = [Cap_pv >= 0, Cap_pv <= max_solar_area, P_out_pv >= 0,
            P_out_pv == solar['Solar radiation [kWh/m2]'].values * Cap_pv * eff_pv]

    # Wind turbine
    # =============

    # Definitions
    # -----------
    cut_out_wind_speed = 25  # Cut-off wind speed [m/s]
    cut_in_wind_speed = 3  # Cut-in wind speed [m/s]
    rated_wind_speed = 2.5  # Rated wind speed [m/s]
    cost_wind = 1600  # Investment cost for wind turbines [CHF, EUR, USD/kW]
    max_wind_cap = 37200  # Maximum possible capacity of wind turbines that can be accommodated [kW] (Source: https://www.bfe.admin.ch/bfe/en/home/supply/renewable-energy/wind-energy.html/)

    # Capacity variable
    # -----------------
    Cap_wind = cp.Variable(1)  # Capacity of wind turbines [kW]

    # Input and output variables
    # --------------------------
    P_out_wind = cp.Variable(Horizon)  # Electricity generation by wind turbines [kWh]

    # Wind constraints
    # ----------------
    wind_con = [Cap_wind >= 0, Cap_wind <= max_wind_cap, P_out_wind >= 0]

    for t in np.arange(0, 8760):
        if wind.loc[t, 'Wind speed [m/s]'] <= cut_in_wind_speed or wind.loc[t, 'Wind speed [m/s]'] >= cut_out_wind_speed:
            wind_con = wind_con + [P_out_wind[t] == 0]
        elif wind.loc[t, 'Wind speed [m/s]'] < cut_out_wind_speed and wind.loc[t, 'Wind speed [m/s]'] >= rated_wind_speed:
            wind_con = wind_con + [P_out_wind[t] == Cap_wind]
        else:
            wind_con = wind_con + [P_out_wind[t] == Cap_wind * (wind.loc[t, 'Wind speed [m/s]'] - cut_in_wind_speed) / (
                        rated_wind_speed - cut_in_wind_speed)]

    # Thermal storage tank
    # =====================

    # Definitions
    # -----------
    self_dis_ts = 0.01  # Self-discharging losses of thermal storage tank (from Appendix in the provided PDF)
    ch_eff_ts = 0.90  # Charging efficiency of thermal storage tank (from Appendix in the provided PDF)
    dis_eff_ts = 0.90  # Discharging efficiency of thermal storage tank (from Appendix in the provided PDF)
    max_ch_ts = 0.25  # Maximum charging rate of thermal storage tank (given as percentage of tank capacity) (from Appendix in the provided PDF)
    max_dis_ts = 0.25  # Maximum discharging rate of thermal storage tank (from Appendix in the provided PDF)
    cost_ts = 30  # Investment cost for thermal storage tank [CHF, EUR, USD/kWh] (from Appendix in the provided PDF)

    # Capacity variables
    # ------------------
    Cap_ts = cp.Variable(1)  # Capacity of thermal storage tank [kWh]

    # Storage variables
    # -----------------
    Q_in_ts = cp.Variable(Horizon) # Input energy flow to thermal storage tank [kWh]
    Q_out_ts = cp.Variable(Horizon)  # Output energy flow from thermal storage tank [kWh]
    E_ts = cp.Variable(Horizon + 1)  # Stored energy in thermal storage tank [kWh]

    # Storage tank constraints
    # ------------------------
    ts_con_1 = [Cap_ts >= 0, Q_in_ts >= 0, Q_out_ts >= 0, E_ts >= 0, E_ts <= Cap_ts, Q_in_ts <= max_ch_ts * Cap_ts,
                Q_out_ts <= max_dis_ts * Cap_ts]

    # Storage constraints
    # -------------------
    ts_con_2 = [E_ts[1:] == (1 - self_dis_ts) * E_ts[:-1] + ch_eff_ts * Q_in_ts - (1 / dis_eff_ts) * Q_out_ts, E_ts[0] == 0]

    # Combine constraints
    # -------------------
    ts_con = ts_con_1 + ts_con_2

    # Battery
    # ========

    # Definitions
    # -----------
    self_dis_bat = 0.001  # Self-discharging losses of battery
    ch_eff_bat = 0.95  # Charging efficiency of battery
    dis_eff_bat = 0.95  # Discharging efficiency of battery
    max_ch_bat = 0.3  # Maximum charging rate of battery (as percentage of capacity)
    max_dis_bat = 0.3  # Maximum discharging rate of battery
    cost_bat = 350  # Investment cost for battery [CHF, EUR, USD/kWh]

    # Capacity variables
    # ------------------
    Cap_bat = cp.Variable(1)  # Capacity of battery [kWh]

    # Storage variables
    # -----------------
    Q_in_bat = cp.Variable(Horizon)  # Input energy flow to battery [kWh]
    Q_out_bat = cp.Variable(Horizon)  # Output energy flow from battery [kWh]
    E_bat = cp.Variable(Horizon + 1)  # Stored energy in battery [kWh]

    # Battery constraints
    # -------------------
    bat_con_1 = [Cap_bat >= 0, Q_in_bat >= 0, Q_out_bat >= 0, E_bat >= 0, E_bat <= Cap_bat,
                Q_in_bat <= max_ch_bat * Cap_bat, Q_out_bat <= max_dis_bat * Cap_bat]

    # Battery constraints
    # -------------------
    bat_con_2 = [E_bat[1:] == (1 - self_dis_bat) * E_bat[:-1] + ch_eff_bat * Q_in_bat - (1 / dis_eff_bat) * Q_out_bat,
                E_bat[1] == 0]

    # Combine constraints
    # -------------------
    bat_con = bat_con_1 + bat_con_2

    # Balance equations
    # ==================
    heat_con = [P_out_gshp + P_out_gb + Q_out_ts - Q_in_ts + waste_heat_np == heat_demand[:Horizon]]   # Heat balance
    power_con = [Imp_elec + P_out_pv + P_out_wind - P_in_gshp + Q_out_bat - Q_in_bat - Curtail == elec_demand[:Horizon]]  # Electricity balance
    gas_con = [Imp_gas - P_in_gb == 0]  # Natural gas balance

    # Objective function
    # ===================

    # Total costs: Investment costs + 25 years of energy costs
    # --------------------------------------------------------
    Inv = Cap_gb * cost_gb + Cap_gshp * cost_gshp + Cap_pv * cost_pv + Cap_wind * cost_wind + Cap_ts * cost_ts + Cap_bat * cost_bat

    Op = cp.Variable(25)
    op_con = []
    for y in np.arange(0, 25):
         op_con = op_con + [Op[y] == cp.sum(Imp_gas * price_gas * (np.power(1 + esc_gas, y - 1))) 
                            + cp.sum(Imp_elec * price_elec * (np.power(1 + esc_elec, y - 1)))] 
                            #- cp.sum(Exp_elec * exp_price_elec * (np.power(1 + esc_elec_exp, y - 1)))] # no export electricity 

    cost = Inv + cp.sum(Op / np.power((1 + d), np.arange(1, 26)))
    co2 = 25 * cp.sum(Imp_gas * co2_gas + Imp_elec * co2_elec)
    # Collect all constraints
    # ========================
    constraints = grid_con + gb_con + gshp_con + pv_con + wind_con + ts_con + bat_con + heat_con + power_con + gas_con + op_con + wh_con

    # Start the optimization
    # =======================

    # Select the desired scenario comparison by uncommenting
    #=========================================================
    
    #Scenario 1 & 2: Cost Optimization without Carbon tax Comparison(without and with waste heat)
    objective = cost
    
    #Scenario 3 & 4: Carbon Optimization without Carbon tax Comparison(without and with waste heat)
    #alpha = 1e-4  
    #objective = co2 + alpha * Cap_gb * cost_gb
    
    #Scenario 5 & 6: Cost Optimization with Carbon tax Comparison(without and with waste heat)
    #co2_price = 0.12  # CHF/kg CO₂ (Swiss carbon tax)
    #objective = cost + co2_price * co2
    

    prob = cp.Problem(cp.Minimize(objective), constraints)
    # Optimize the design of the energy system
    # ----------------------------------------

    print('Installed solvers:', cp.installed_solvers())
    prob.solve(solver='CLARABEL')

    return [cost.value, np.round(co2.value), np.round(Cap_gb.value, 1),
    np.round(Cap_gshp.value), np.round(Cap_pv.value),
    np.round(Cap_wind.value), np.round(Cap_ts.value),
    np.round(Cap_bat.value),
    P_in_gb.value, Imp_gas.value,          # [8][9]
    P_in_gshp.value, P_out_pv.value, P_out_wind.value,  # [10][11][12]
    Imp_elec.value, Q_out_bat.value, Q_in_bat.value,    # [13][14][15]
    waste_heat_np.value, P_out_gb.value,   # [16][17]
    heat_demand[:Horizon], elec_demand[:Horizon], Curtail.value,  # [18][19][20]
    P_out_gshp.value, Q_out_ts.value, Q_in_ts.value]   # [21][22][23]

no_wh = optimize_heat(0)
with_wh = optimize_heat(1)

#new
t = np.arange(0, 8760)

# Heat node comparison
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
for ax, result, title in zip(axes,
                              [no_wh, with_wh],
                              ['Without Waste Heat', 'With Waste Heat']):
    ax.plot(t, result[18], label='Load')
    ax.plot(t, result[16], label='Cement Plant Waste Heat')
    ax.plot(t, result[21], label='GSHP')
    ax.plot(t, result[17], label='Gas boiler')
    ax.plot(t, result[22], label='Storage tank out')
    ax.plot(t, -result[23], label='Storage tank in')
    ax.set_title(f'Heat node — {title}')
    ax.set_xlabel('Time [h]')
    ax.set_ylabel('Output [kW]')
    ax.legend()
plt.tight_layout()
plt.savefig('results/heat_node_comparison.png', bbox_inches='tight')
plt.close()

# Power node comparison
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
for ax, result, title in zip(axes,
                              [no_wh, with_wh],
                              ['Without Waste Heat', 'With Waste Heat']):
    ax.plot(t, result[19], label='Load')
    ax.plot(t, -result[10], label='GSHP')
    ax.plot(t, result[11], label='PV')
    ax.plot(t, result[12], label='Wind')
    ax.plot(t, result[13], label='Electricity grid')
    ax.plot(t, result[14], label='Battery out')
    ax.plot(t, -result[15], label='Battery in')
    ax.plot(t, result[20], label='Curtailment')
    ax.set_title(f'Power node — {title}')
    ax.set_xlabel('Time [h]')
    ax.set_ylabel('Output [kW]')
    ax.legend()
plt.tight_layout()
plt.savefig('results/power_node_comparison.png', bbox_inches='tight')
plt.close()

# Gas node comparison
fig, axes = plt.subplots(1, 2, figsize=(14, 5))
for ax, result, title in zip(axes,
                              [no_wh, with_wh],
                              ['Without Waste Heat', 'With Waste Heat']):
    ax.plot(t, result[8], label='Gas boiler')
    ax.plot(t, result[9], label='Natural gas grid')
    ax.set_title(f'Gas node — {title}')
    ax.set_xlabel('Time [h]')
    ax.set_ylabel('Output [kW]')
    ax.legend()
plt.tight_layout()
plt.savefig('results/gas_node_comparison.png', bbox_inches='tight')
plt.close()

print(f"{'':45} {'Without WH':>20} {'With WH':>20}")
print("-" * 87)
print(f"{'Total Cost [CHF]':45} {float(np.array(no_wh[0]).flatten()[0]):>20,.0f} {float(np.array(with_wh[0]).flatten()[0]):>20,.0f}")
print(f"{'CO2 [kg]':45} {float(np.array(no_wh[1]).flatten()[0]):>20,.0f} {float(np.array(with_wh[1]).flatten()[0]):>20,.0f}")
print(f"{'Gas Boiler Capacity [kW]':45} {float(np.array(no_wh[2]).flatten()[0]):>20,.1f} {float(np.array(with_wh[2]).flatten()[0]):>20,.1f}")
print(f"{'GSHP Capacity [kW]':45} {float(np.array(no_wh[3]).flatten()[0]):>20,.0f} {float(np.array(with_wh[3]).flatten()[0]):>20,.0f}")
print(f"{'PV Capacity [m2]':45} {float(np.array(no_wh[4]).flatten()[0]):>20,.0f} {float(np.array(with_wh[4]).flatten()[0]):>20,.0f}")
print(f"{'Wind Capacity [kW]':45} {float(np.array(no_wh[5]).flatten()[0]):>20,.0f} {float(np.array(with_wh[5]).flatten()[0]):>20,.0f}")
print(f"{'Thermal Storage Capacity [kWh]':45} {float(np.array(no_wh[6]).flatten()[0]):>20,.0f} {float(np.array(with_wh[6]).flatten()[0]):>20,.0f}")
print(f"{'Battery Capacity [kWh]':45} {float(np.array(no_wh[7]).flatten()[0]):>20,.0f} {float(np.array(with_wh[7]).flatten()[0]):>20,.0f}")


"""
print('Cost savings due to waste heat: ', str(no_wh[0]), str(with_wh[0]), ' CHF')
print('CO2 abatement due to waste heat: ', str(no_wh[1]), str(with_wh[1]), ' kg')
print('Change in gas boiler capacity due to waste heat: ', str(no_wh[2]), str(with_wh[2]), ' KW')
print('Change in ground-source heat pump capacity due to waste heat: ', str(no_wh[3]), str(with_wh[3]), ' KW')
print('Change in photovoltaic capacity due to waste heat: ', str(no_wh[4]), str(with_wh[4]), ' m2')
print('Change in wind turbine capacity due to waste heat: ', str(no_wh[5]), str(with_wh[5]), ' kW')
print('Change in thermal storage capacity due to waste heat: ', str(no_wh[6]), str(with_wh[6]), ' kWh')
print('Change in battery capacity due to waste heat: ', str(no_wh[7]), str(with_wh[7]), ' kWh')

# Output objective function value
# ================================
print('The value of the total system cost is equal to: ', str(cost.value), ' CHF, EUR, USD')
print('The value of the total system emissions is equal to: ', str(co2.value), ' kg CO_2')

# Output optimal energy system design
# ====================================
print('The capacity of the gas boiler is: ', str(np.round(Cap_gb.value, 1)), ' kW')
#print('The capacity of the combined heat and power engine is: ', str(np.round(Cap_chp.value)), ' kW')
print('The capacity of the ground-source heat pump is: ', str(np.round(Cap_gshp.value)), ' kW')
print('The capacity of the photovoltaic panels is: ', str(np.round(Cap_pv.value)), ' m2')
print('The capacity of the wind turbines is: ', str(np.round(Cap_wind.value)), ' kW')
print('The capacity of the thermal storage is: ', str(np.round(Cap_ts.value)), ' kWh')
print('The capacity of the battery is: ', str(np.round(Cap_bat.value)), ' kWh')

# Plot the optimal energy system operation results
# =================================================

# Power

plt.figure()
plt.plot(t, elec_demand[:Horizon], label='Load')
#plt.plot(t, P_out_elec_chp.value, label='CHP')
plt.plot(t, -P_in_gshp.value, label='GSHP')
plt.plot(t, P_out_pv.value, label='PV')
plt.plot(t, P_out_wind.value, label='Wind')
plt.plot(t, Imp_elec.value, label='Electricity grid')
plt.plot(t, Q_out_bat.value, label='Battery out')
plt.plot(t, -Q_in_bat.value, label='Battery in')
plt.legend()
plt.xlabel('Time [h]')
plt.ylabel('Output [kW]')
plt.title('Power node')
plt.tight_layout()
plt.savefig('results/fig1.png', bbox_inches='tight')
plt.show()

# Heat
plt.figure()
plt.plot(t, heat_demand[:Horizon], label='Load')
#plt.plot(t, P_out_heat_chp.value, label='CHP')
plt.plot(t, waste_heat_np.value, label='Cement Plant Waste Heat')
plt.plot(t, P_out_gshp.value, label='GSHP')
plt.plot(t, P_out_gb.value, label='Gas boiler')
plt.plot(t, Q_out_ts.value, label='Storage tank out')
plt.plot(t, -Q_in_ts.value, label='Storage tank in')
plt.legend()
plt.xlabel('Time [h]')
plt.ylabel('Output [kW]')
plt.title('Heat node')
plt.tight_layout()
plt.savefig('results/fig2.png', bbox_inches='tight')
plt.show()

# Gas
t = np.arange(0, Horizon)
plt.figure()
#plt.plot(t, P_in_chp.value, label='CHP')
plt.plot(t, P_in_gb.value, label='Gas boiler')
plt.plot(t, Imp_gas.value, label='Natural gas grid')
plt.legend()
plt.xlabel('Time [h]')
plt.ylabel('Output [kW]')
plt.title('Gas node')
plt.tight_layout()
plt.savefig('results/fig3.png', bbox_inches='tight')
plt.show()

# End
"""
