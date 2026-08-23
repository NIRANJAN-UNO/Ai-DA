# Digital Twin-Based Multi-Objective Optimization of Sugarcane-to-Ethanol Production for Water, Nitrogen and Carbon Efficiency

A scientifically structured research prototype demonstrating the feasibility of a Digital Twin decision-support framework to balance agronomic productivity, water consumption, nitrogen fertilizer input, biogenic nitrous oxide ($N_2O$) emissions, and lifecycle greenhouse gas (GHG) emissions.

---

## 1. Problem Statement
Maximizing sugarcane crop yield through excessive nitrogen fertilization and flood/unmanaged irrigation causes severe environmental degradation:
- High synthetic nitrogen application leads to elevated biogenic nitrous oxide ($N_2O$) emissions ($GWP_{100} = 273$).
- Excessive water application depletes freshwater reserves and causes nutrient leaching.
- Conventional management fails to consider the non-linear trade-offs between ethanol bioenergy yield and environmental footprints.

---

## 2. Research Motivation & Core Question
The system directly addresses:

> **Core Question:** *What combination of nitrogen fertilizer and irrigation strategy can maintain sufficient sugarcane/ethanol production while reducing water consumption, nitrogen use, and estimated greenhouse-gas emissions?*

The system **does not** simply maximize sugarcane yield. It computes Pareto-optimal trade-offs balancing productivity against multi-domain environmental impacts.

---

## 3. System Architecture & Dataflow

```
Physical Sugarcane Field / Sensors / Data
                  │
                  ▼
   Data Ingestion & Feature Engineering
                  │
                  ▼
     Sugarcane Digital Twin State
                  │
                  ▼
       Yield Prediction ML Model
                  │
                  ▼
  ┌───────────────────────────────┐
  │ Biochemical & Eco-LCA Models  │
  ├───────────────────────────────┤
  │ 1. Ethanol Production Model   │
  │ 2. Petroleum Displacement     │
  │ 3. Water Consumption Model    │
  │ 4. Soil N2O Emission Model    │
  │ 5. Lifecycle GHG Model        │
  └───────────────┬───────────────┘
                  │
                  ▼
   NSGA-II Multi-Objective Optimizer
                  │
                  ▼
  Pareto Frontier & Recommended Policy
                  │
                  ▼
  Streamlit Interactive Research Dashboard
```

---

## 4. Dataset Description
The synthetic dataset (`data/sugarcane_dataset.csv`, $n=1,200$ field observations) captures non-linear agronomic relationships:
- **Field & Soil:** `field_area_ha`, `soil_pH` (optimum 6.4-6.8), `soil_nitrogen`, `soil_phosphorus`, `soil_potassium`, `soil_moisture`.
- **Weather & Remote Sensing:** `temperature`, `rainfall`, `humidity`, `crop_age_days`, `sugarcane_variety`, `NDVI`.
- **Management Inputs (Decision Variables):** `nitrogen_fertilizer_kg_ha` (Mitscherlich diminishing returns response), `irrigation_mm`, `irrigation_efficiency`.
- **Target:** `sugarcane_yield_t_ha` ($35 - 145 \text{ t/ha}$).

---

## 5. Machine Learning Methodology
Four candidate regression architectures were benchmarked using 5-fold cross-validation solely on the training split:
1. **Linear Regression:** CV $R^2 = 0.6544$, RMSE $= 10.06 \text{ t/ha}$
2. **Random Forest Regressor:** CV $R^2 = 0.7588$, RMSE $= 8.41 \text{ t/ha}$
3. **Gradient Boosting Regressor (Selected):** CV $R^2 = 0.8316$, RMSE $= 7.02 \text{ t/ha}$ (Holdout Test $R^2 = 0.8663$, RMSE $= 6.29 \text{ t/ha}$)
4. **XGBoost Regressor:** CV $R^2 = 0.8311$, RMSE $= 7.03 \text{ t/ha}$

The best model is saved at `models/yield_model.pkl`.

---

## 6. Multi-Domain Mathematical Models

### A. Ethanol Bio-Conversion Model
$$\text{Recoverable Sugar (kg/ha)} = \text{Yield (t/ha)} \times 1000 \times \theta_{\text{sugar}}$$
$$\text{Bioethanol Mass (kg/ha)} = \text{Recoverable Sugar} \times \eta_{\text{ferm}} \times 0.5114 \times \eta_{\text{rec}}$$
$$\text{Bioethanol Volume (L/ha)} = \frac{\text{Bioethanol Mass}}{\rho_{\text{ethanol}}}$$

### B. Petroleum Displacement Model
Displacement potential is evaluated on Lower Heating Value (LHV) energy equivalence ($21.2 \text{ MJ/L}$ ethanol vs $32.4 \text{ MJ/L}$ gasoline):
$$\text{Gasoline Equivalent (L)} = \frac{\text{Ethanol Volume (L)} \times 21.2 \text{ MJ/L}}{32.4 \text{ MJ/L}}$$

### C. Water Consumption Model
$$\text{Total Water (m}^3\text{)} = (\text{Irrigation}_{\text{mm}} \times 10 \times A_{\text{ha}}) + (\text{Rainfall}_{\text{eff}} \times 10 \times A_{\text{ha}}) + (\text{Yield}_{\text{total}} \times 1.5 \text{ m}^3/\text{t})$$

### D. Biogenic Nitrous Oxide ($N_2O$) Model
$$N_2O\text{-}N_{\text{mass}} = \text{Applied N} \times (\text{EF}_{\text{direct}} + \text{EF}_{\text{indirect}})$$
$$\text{Emissions}_{\text{CO2e}} = N_2O\text{-}N_{\text{mass}} \times \left(\frac{44.013}{28.013}\right) \times 273.0$$

### E. Lifecycle GHG Footprint
$$\text{GHG}_{\text{total}} = \text{GHG}_{\text{N-fert}} + \text{GHG}_{\text{N2O}} + \text{GHG}_{\text{irr-energy}} + \text{GHG}_{\text{machinery}} + \text{GHG}_{\text{transport}} + \text{GHG}_{\text{processing}}$$

---

## 7. Multi-Objective Optimization Methodology (NSGA-II)
- **Decision Variables:** Nitrogen $N \in [40, 250] \text{ kg/ha}$, Irrigation $I \in [20, 220] \text{ mm}$.
- **Objectives:**
  1. Maximize Bioethanol Output ($\min -E$)
  2. Maximize Petroleum Displacement ($\min -P$)
  3. Minimize Water Consumption ($\min W$)
  4. Minimize Nitrogen Fertilizer ($\min N$)
  5. Minimize Lifecycle GHG Emissions ($\min \text{GHG}$)
- **Mandatory Production Constraint:**
  $$\text{Ethanol Output} \ge 95\% \times \text{Baseline Ethanol Output}$$

---

## 8. Classification of System Components

| Component | Nature / Methodology | Source / Basis |
| :--- | :--- | :--- |
| Crop Yield Prediction | **Data-Driven** | Gradient Boosting ML on synthetic dataset |
| Ethanol Bio-conversion | **Mathematical** | Stoichiometric equations & bioprocess parameters |
| Energy Displacement | **Mathematical** | LHV ratio ($21.2 / 32.4 \text{ MJ/L}$) |
| Water Consumption | **Mathematical** | Field water withdrawal + mill processing intensity |
| Soil $N_2O$ Emissions | **Empirical/Mathematical** | IPCC Tier 1 emission factors & AR6 GWP-100 |
| Lifecycle GHG Footprint | **Calculated/LCA** | Cradle-to-gate GHG sum vs gasoline WTW baseline |
| Conversion Efficiencies | **Assumptions** | Peer-reviewed sugarcane literature benchmarks |
| Policy Decision | **Optimized** | NSGA-II Evolutionary Algorithm |

---

## 9. Assumptions & Limitations
- **Assumptions:** Conversion factors ($\theta_{\text{sugar}}=13.5\%$, $\eta_{\text{ferm}}=90\%$, $\eta_{\text{rec}}=95\%$, processing water $=1.5 \text{ m}^3/\text{t}$) are configured as standard industry defaults in `src/config.py`.
- **Limitations:** The prototype uses synthetic data. It is not an ISO 14040/44 certified LCA. Soil carbon sequestration and land-use change (LUC) are omitted in this basic prototype.

---

## 10. How to Run the Project

### Environment Activation
Execute commands using the project python environment:
```bash
source /home/niranjs/Projects/myenv/bin/activate
```

### Execution Steps
1. **Generate Dataset:**
   ```bash
   python src/data_generator.py
   ```
2. **Train ML Yield Model:**
   ```bash
   python src/train_yield_model.py
   ```
3. **Test Digital Twin Simulation:**
   ```bash
   python src/digital_twin.py
   ```
4. **Run NSGA-II Optimization:**
   ```bash
   python src/optimizer.py
   ```
5. **Generate System Diagrams:**
   ```bash
   python src/generate_diagrams.py
   ```
6. **Launch Streamlit Dashboard:**
   ```bash
   streamlit run dashboard/app.py
   ```

---

## 11. Baseline vs Recommended Optimal Results Example

| Metric | Baseline Scenario | Recommended Optimal | Change (%) |
| :--- | :--- | :--- | :--- |
| **Nitrogen Input** | $180.0 \text{ kg/ha}$ | $151.9 \text{ kg/ha}$ | **-15.6%** |
| **Irrigation Depth** | $150.0 \text{ mm}$ | $27.7 \text{ mm}$ | **-81.5%** |
| **Sugarcane Yield** | $106.6 \text{ t/ha}$ | $101.4 \text{ t/ha}$ | **-4.9%** (Constraint $\ge 95\%$ Met) |
| **Ethanol Output** | $797,593 \text{ L}$ | $758,615 \text{ L}$ | **-4.9%** |
| **Water Consumption** | $915,992 \text{ m}^3$ | $792,912 \text{ m}^3$ | **-13.4%** |
| **Lifecycle GHG** | $535,891 \text{ kg CO2e}$ | $478,783 \text{ kg CO2e}$ | **-10.7%** |

---

## 12. Future Work to Upgrade to Production Digital Twin
1. Integrate real-time IoT soil sensor telemetry (MQTT/REST API).
2. Incorporate Sentinel-2 satellite optical bands & SAM (Segment Anything Model) for field boundary extraction.
3. Integrate biophysical crop growth models (APSIM-Sugarcane or DSSAT).
4. Upgrade to ISO 14040-compliant OpenLCA / Brightway2 LCA engine.
