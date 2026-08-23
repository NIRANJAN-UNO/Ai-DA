"""
dashboard/app.py

Streamlit Interactive Research Dashboard
==========================================

Digital Twin-Based Multi-Objective Optimization of Sugarcane-to-Ethanol Production
for Water, Nitrogen and Carbon Efficiency.
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from PIL import Image
from pathlib import Path
import sys

# Add project root to sys.path
sys.path.append(str(Path(__file__).resolve().parent.parent))

from src.config import (
    DATA_DIR, RESULTS_DIR, FIGURES_DIR, MODELS_DIR,
    DEFAULT_FIELD_AREA_HA, BASELINE_NITROGEN_KG_HA, BASELINE_IRRIGATION_MM
)
from src.digital_twin import DigitalTwin
from src.optimizer import run_multi_objective_optimization

# Page Setup
st.set_page_config(
    page_title="Sugarcane Digital Twin & Multi-Objective Optimization",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Styling (Vanilla CSS Injection)
st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1b4332;
        text-align: center;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #40916c;
        text-align: center;
        margin-bottom: 1.5rem;
    }
    .metric-card {
        background: linear-gradient(135deg, #ffffff 0%, #f4f9f4 100%);
        border: 1px solid #d8f3dc;
        border-radius: 10px;
        padding: 15px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        text-align: center;
    }
    .metric-title {
        font-size: 0.85rem;
        font-weight: 600;
        color: #52b788;
        text-transform: uppercase;
        margin-bottom: 5px;
    }
    .metric-value {
        font-size: 1.5rem;
        font-weight: 700;
        color: #081c15;
    }
    .metric-unit {
        font-size: 0.8rem;
        color: #74c69d;
    }
    .disclaimer-box {
        background-color: #fff3cd;
        border-left: 5px solid #ffc107;
        padding: 10px 15px;
        font-size: 0.85rem;
        color: #856404;
        margin-bottom: 15px;
        border-radius: 4px;
    }
</style>
""", unsafe_allow_html=True)

# Header Banner
st.markdown("<div class='main-header'>🌾 Sugarcane Digital Twin & Optimization Engine</div>", unsafe_allow_html=True)
st.markdown("<div class='sub-header'>Digital Twin-Based Multi-Objective Optimization of Sugarcane-to-Ethanol Production for Water, Nitrogen and Carbon Efficiency</div>", unsafe_allow_html=True)

st.markdown("""
<div class='disclaimer-box'>
    <strong>SCIENTIFIC RESEARCH PROTOTYPE DISCLAIMER:</strong> Environmental lifecycle metrics (GHG, N2O, Water Intensity) and fuel displacement figures represent <em>estimated proof-of-concept calculations</em> based on configured IPCC/LCA emission parameters and empirical crop response curves. They do not constitute ISO-certified lifecycle assessment (LCA) results.
</div>
""", unsafe_allow_html=True)

# -----------------------------------------------------------------------------
# SIDEBAR: FIELD & MANAGEMENT CONFIGURATION
# -----------------------------------------------------------------------------
st.sidebar.header("⚙️ Field & Management Inputs")

field_area_ha = st.sidebar.slider("Field Area (ha)", 10.0, 300.0, float(DEFAULT_FIELD_AREA_HA), step=5.0)

st.sidebar.subheader("🌱 Soil Parameters")
soil_pH = st.sidebar.slider("Soil pH", 4.5, 8.5, 6.5, step=0.1)
soil_nitrogen = st.sidebar.slider("Soil Initial N (ppm)", 10.0, 100.0, 45.0, step=5.0)
soil_moisture = st.sidebar.slider("Soil Volumetric Moisture (%)", 10.0, 50.0, 30.0, step=1.0)

st.sidebar.subheader("☀️ Weather Parameters")
rainfall = st.sidebar.slider("Seasonal Rainfall (mm)", 300.0, 1800.0, 1000.0, step=50.0)
temperature = st.sidebar.slider("Mean Temperature (°C)", 18.0, 38.0, 28.0, step=0.5)
humidity = st.sidebar.slider("Relative Humidity (%)", 40.0, 90.0, 65.0, step=5.0)

st.sidebar.subheader("🌽 Crop & Variety")
crop_age_days = st.sidebar.slider("Crop Age (days)", 280, 420, 360, step=10)
NDVI = st.sidebar.slider("Satellite NDVI Index", 0.35, 0.95, 0.75, step=0.01)

st.sidebar.subheader("🚜 Agronomic Management (Decision Variables)")
nitrogen_fertilizer_kg_ha = st.sidebar.slider("Nitrogen Fertilizer (kg/ha)", 40.0, 260.0, float(BASELINE_NITROGEN_KG_HA), step=5.0)
irrigation_mm = st.sidebar.slider("Irrigation Depth (mm)", 0.0, 250.0, float(BASELINE_IRRIGATION_MM), step=5.0)

# Instantiate Digital Twin with Sidebar Parameters
twin = DigitalTwin(field_id="Dashboard_Field")
twin.update_field_state(
    field_area_ha=field_area_ha,
    soil_pH=soil_pH,
    soil_nitrogen=soil_nitrogen,
    soil_moisture=soil_moisture,
    rainfall=rainfall,
    temperature=temperature,
    humidity=humidity,
    crop_age_days=crop_age_days,
    NDVI=NDVI,
    nitrogen_fertilizer_kg_ha=nitrogen_fertilizer_kg_ha,
    irrigation_mm=irrigation_mm
)

# Run Current Field State Simulation
sim = twin.simulate()

# -----------------------------------------------------------------------------
# MAIN DASHBOARD TABS
# -----------------------------------------------------------------------------
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Digital Twin Simulation", 
    "💧 Water, N2O & GHG Footprint", 
    "🧪 What-If Scenario Analysis", 
    "🚀 NSGA-II Multi-Objective Optimization", 
    "📐 System Architecture & Methodology"
])

# -----------------------------------------------------------------------------
# TAB 1: DIGITAL TWIN SIMULATION & PREDICTIONS
# -----------------------------------------------------------------------------
with tab1:
    st.subheader("🌾 Virtual Field Predicted Outputs")

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(
            label="Predicted Sugarcane Yield", 
            value=f"{sim['predicted_sugarcane_yield_t_ha']:.2f} t/ha",
            delta=f"Total: {sim['predicted_sugarcane_yield_t_ha']*field_area_ha:,.0f} tonnes"
        )
    with col2:
        st.metric(
            label="Estimated Bioethanol Output", 
            value=f"{sim['ethanol_litres_total']:,.0f} L",
            delta=f"{sim['ethanol_litres_per_ha']:,.0f} L/ha"
        )
    with col3:
        st.metric(
            label="Ethanol Energy Density", 
            value=f"{sim['ethanol_energy_MJ']/1e6:.2f} TJ",
            delta=f"21.2 MJ/L LHV"
        )
    with col4:
        st.metric(
            label="Gasoline Energy Equivalent", 
            value=f"{sim['gasoline_equivalent_litres']:,.0f} L",
            delta="Potential Petroleum Displacement"
        )

    st.markdown("---")
    
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("#### 📈 Response Curve: Nitrogen vs Yield")
        n_range = np.linspace(40, 260, 45)
        n_yields = []
        for n_val in n_range:
            twin.update_field_state(nitrogen_fertilizer_kg_ha=n_val)
            n_yields.append(twin.predict_yield())
        twin.update_field_state(nitrogen_fertilizer_kg_ha=nitrogen_fertilizer_kg_ha) # restore

        fig_n = px.line(x=n_range, y=n_yields, labels={"x": "Nitrogen Fertilizer (kg/ha)", "y": "Predicted Yield (t/ha)"}, title="Nitrogen Fertilizer Response Curve (Diminishing Returns)")
        fig_n.add_vline(x=nitrogen_fertilizer_kg_ha, line_dash="dash", line_color="red", annotation_text="Current Input")
        fig_n.update_traces(line_color="#2d6a4f", line_width=3)
        st.plotly_chart(fig_n, use_container_width=True)

    with col_b:
        st.markdown("#### 💧 Response Curve: Irrigation vs Yield")
        irr_range = np.linspace(0, 250, 45)
        irr_yields = []
        for irr_val in irr_range:
            twin.update_field_state(irrigation_mm=irr_val)
            irr_yields.append(twin.predict_yield())
        twin.update_field_state(irrigation_mm=irrigation_mm) # restore

        fig_i = px.line(x=irr_range, y=irr_yields, labels={"x": "Irrigation Depth (mm)", "y": "Predicted Yield (t/ha)"}, title="Irrigation Depth Yield Response")
        fig_i.add_vline(x=irrigation_mm, line_dash="dash", line_color="blue", annotation_text="Current Input")
        fig_i.update_traces(line_color="#1d3557", line_width=3)
        st.plotly_chart(fig_i, use_container_width=True)

# -----------------------------------------------------------------------------
# TAB 2: WATER, N2O & LIFECYCLE GHG FOOTPRINT
# -----------------------------------------------------------------------------
with tab2:
    st.subheader("🌿 Multi-Domain Environmental Impact Indicators")

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total Water Withdrawal", f"{sim['total_water_m3']:,.0f} m³", f"Agri: {sim['irrigation_water_m3']:,.0f} m³")
    with c2:
        st.metric("Water Intensity", f"{sim['water_intensity_m3_per_L']:.3f} m³/L", "m³ water per L ethanol")
    with c3:
        st.metric("Estimated Soil N2O Emissions", f"{sim['estimated_N2O_CO2e_total_kg']/1000:.2f} t CO2e", f"{sim['estimated_N2O_kg_ha']:.2f} kg N2O/ha")
    with c4:
        st.metric("Net Avoided GHG vs Gasoline", f"{sim['potential_GHG_reduction_tonnes']:,.1f} t CO2e", f"-{sim['percentage_GHG_reduction']:.1f}% carbon reduction")

    st.markdown("---")

    col_ghg1, col_ghg2 = st.columns(2)
    with col_ghg1:
        st.markdown("#### ⚡ Lifecycle GHG Breakdown by Component")
        ghg_details = twin.estimate_ghg()
        breakdown_df = pd.DataFrame([
            {"Component": "N Fertilizer Production", "GHG (kg CO2e)": ghg_details["fertilizer_production_ghg_kg"]},
            {"Component": "Soil N2O Emissions", "GHG (kg CO2e)": ghg_details["soil_n2o_ghg_kg"]},
            {"Component": "Irrigation Energy", "GHG (kg CO2e)": ghg_details["irrigation_energy_ghg_kg"]},
            {"Component": "Farm Machinery Fuel", "GHG (kg CO2e)": ghg_details["farm_machinery_ghg_kg"]},
            {"Component": "Cane Transportation", "GHG (kg CO2e)": ghg_details["transport_ghg_kg"]},
            {"Component": "Biorefinery Processing", "GHG (kg CO2e)": ghg_details["processing_ghg_kg"]}
        ])

        fig_pie = px.pie(breakdown_df, names="Component", values="GHG (kg CO2e)", title="Ethanol Pathway Carbon Footprint Breakdown", hole=0.4, color_discrete_sequence=px.colors.qualitative.Set2)
        st.plotly_chart(fig_pie, use_container_width=True)

    with col_ghg2:
        st.markdown("#### ⛽ Lifecycle GHG Comparison: Bioethanol vs Gasoline Reference")
        comp_df = pd.DataFrame([
            {"Pathway": "Sugarcane Bioethanol Pathway", "GHG (tonnes CO2e)": sim['total_ethanol_pathway_GHG_tonnes']},
            {"Pathway": "Baseline Petroleum Gasoline Reference", "GHG (tonnes CO2e)": sim['petroleum_reference_GHG_kg']/1000.0}
        ])
        fig_b = px.bar(comp_df, x="Pathway", y="GHG (tonnes CO2e)", color="Pathway", title="Total Lifecycle GHG Footprint Comparison", color_discrete_map={"Sugarcane Bioethanol Pathway": "#2a9d8f", "Baseline Petroleum Gasoline Reference": "#e76f51"})
        st.plotly_chart(fig_b, use_container_width=True)

# -----------------------------------------------------------------------------
# TAB 3: WHAT-IF SCENARIO ANALYSIS
# -----------------------------------------------------------------------------
with tab3:
    st.subheader("🧪 Prescribed What-If Scenario Matrix")
    st.write("Compare standard preset management scenarios against current digital twin field parameters:")

    scenarios = {
        "Baseline Scenario (N=180, Irr=150)": {"nitrogen_fertilizer_kg_ha": 180.0, "irrigation_mm": 150.0},
        "Reduced Nitrogen (N=150, Irr=150)": {"nitrogen_fertilizer_kg_ha": 150.0, "irrigation_mm": 150.0},
        "Water-Saving (N=180, Irr=120)": {"nitrogen_fertilizer_kg_ha": 180.0, "irrigation_mm": 120.0},
        "Balanced Eco (N=150, Irr=120)": {"nitrogen_fertilizer_kg_ha": 150.0, "irrigation_mm": 120.0},
        "Current Interactive State": {"nitrogen_fertilizer_kg_ha": nitrogen_fertilizer_kg_ha, "irrigation_mm": irrigation_mm}
    }

    scen_rows = []
    scen_twin = DigitalTwin(field_id="Scenario_Twin")
    for name, params in scenarios.items():
        scen_twin.update_field_state(**params)
        res = scen_twin.simulate()
        scen_rows.append({
            "Scenario": name,
            "N (kg/ha)": params["nitrogen_fertilizer_kg_ha"],
            "Irrigation (mm)": params["irrigation_mm"],
            "Yield (t/ha)": res["predicted_sugarcane_yield_t_ha"],
            "Ethanol (L)": res["ethanol_litres_total"],
            "Water (m³)": res["total_water_m3"],
            "N2O CO2e (kg)": res["estimated_N2O_CO2e_total_kg"],
            "Total GHG (t CO2e)": res["total_ethanol_pathway_GHG_tonnes"],
            "GHG Reduction %": res["percentage_GHG_reduction"]
        })

    scen_df = pd.DataFrame(scen_rows)
    st.dataframe(scen_df.style.highlight_max(axis=0, subset=["Yield (t/ha)", "Ethanol (L)"]).highlight_min(axis=0, subset=["Water (m³)", "Total GHG (t CO2e)"]), use_container_width=True)

    fig_scen = px.scatter(
        scen_df, x="Water (m³)", y="Total GHG (t CO2e)", size="Ethanol (L)", color="Scenario",
        text="Scenario", title="Scenario Comparison: Water vs GHG Trade-off (Bubble Size = Ethanol Yield)"
    )
    fig_scen.update_traces(textposition='top center')
    st.plotly_chart(fig_scen, use_container_width=True)

# -----------------------------------------------------------------------------
# TAB 4: NSGA-II MULTI-OBJECTIVE OPTIMIZATION
# -----------------------------------------------------------------------------
with tab4:
    st.subheader("🚀 Multi-Objective Evolutionary Optimization (NSGA-II)")
    st.write("Simultaneously optimize Nitrogen & Irrigation to **maximize Bioethanol** while **minimizing Water, Nitrogen & GHG Emissions** under a 95% baseline yield threshold.")

    if st.button("▶️ Execute NSGA-II Optimization", type="primary"):
        with st.spinner("Running NSGA-II multi-objective algorithm (100 population, 80 generations)..."):
            opt_df, rec_row, base_sim = run_multi_objective_optimization(pop_size=100, n_gen=80)
            st.session_state["opt_df"] = opt_df
            st.session_state["rec_row"] = rec_row
            st.session_state["base_sim"] = base_sim
            st.success("Optimization completed successfully!")

    if "opt_df" in st.session_state:
        opt_df = st.session_state["opt_df"]
        rec_row = st.session_state["rec_row"]
        base_sim = st.session_state["base_sim"]

        st.markdown("### 🏆 Recommended Balanced Solution vs Baseline")

        n_diff = ((rec_row['nitrogen_kg_ha'] - base_sim['nitrogen_fertilizer_kg_ha']) / base_sim['nitrogen_fertilizer_kg_ha']) * 100
        i_diff = ((rec_row['irrigation_mm'] - base_sim['irrigation_mm']) / base_sim['irrigation_mm']) * 100
        y_diff = ((rec_row['predicted_yield'] - base_sim['predicted_sugarcane_yield_t_ha']) / base_sim['predicted_sugarcane_yield_t_ha']) * 100
        e_diff = ((rec_row['ethanol_litres'] - base_sim['ethanol_litres_total']) / base_sim['ethanol_litres_total']) * 100
        w_diff = ((rec_row['water_m3'] - base_sim['total_water_m3']) / base_sim['total_water_m3']) * 100
        g_diff = ((rec_row['total_GHG'] - base_sim['total_ethanol_pathway_GHG_kg']) / base_sim['total_ethanol_pathway_GHG_kg']) * 100

        rc1, rc2, rc3, rc4, rc5, rc6 = st.columns(6)
        rc1.metric("Recommended N", f"{rec_row['nitrogen_kg_ha']:.1f} kg/ha", f"{n_diff:.1f}%")
        rc2.metric("Recommended Irrigation", f"{rec_row['irrigation_mm']:.1f} mm", f"{i_diff:.1f}%")
        rc3.metric("Expected Yield", f"{rec_row['predicted_yield']:.1f} t/ha", f"{y_diff:.1f}%")
        rc4.metric("Ethanol Output", f"{rec_row['ethanol_litres']:,.0f} L", f"{e_diff:.1f}%")
        rc5.metric("Water Saved", f"{abs(base_sim['total_water_m3'] - rec_row['water_m3']):,.0f} m³", f"{w_diff:.1f}%")
        rc6.metric("GHG Savings", f"{abs(base_sim['total_ethanol_pathway_GHG_kg'] - rec_row['total_GHG'])/1000:.1f} t CO2e", f"{g_diff:.1f}%")

        st.markdown("---")
        st.markdown("### 📈 Interactive Pareto Frontier Visualizations")

        col_p1, col_p2 = st.columns(2)
        with col_p1:
            fig_p1 = px.scatter(
                opt_df, x="total_GHG", y="ethanol_litres", color="water_m3", size="nitrogen_kg_ha",
                labels={"total_GHG": "Lifecycle GHG (kg CO2e)", "ethanol_litres": "Ethanol Output (L)", "water_m3": "Water (m³)"},
                title="Pareto Front: Ethanol Production vs Lifecycle GHG"
            )
            fig_p1.add_scatter(x=[base_sim['total_ethanol_pathway_GHG_kg']], y=[base_sim['ethanol_litres_total']], mode="markers", marker=dict(size=14, color="red", symbol="triangle-up"), name="Baseline")
            fig_p1.add_scatter(x=[rec_row['total_GHG']], y=[rec_row['ethanol_litres']], mode="markers", marker=dict(size=18, color="gold", symbol="star"), name="Recommended Optimal")
            st.plotly_chart(fig_p1, use_container_width=True)

        with col_p2:
            fig_p2 = px.scatter(
                opt_df, x="water_m3", y="total_GHG", color="predicted_yield",
                labels={"water_m3": "Total Water (m³)", "total_GHG": "Lifecycle GHG (kg CO2e)"},
                title="Pareto Front: Water Consumption vs Lifecycle GHG"
            )
            fig_p2.add_scatter(x=[base_sim['total_water_m3']], y=[base_sim['total_ethanol_pathway_GHG_kg']], mode="markers", marker=dict(size=14, color="red", symbol="triangle-up"), name="Baseline")
            fig_p2.add_scatter(x=[rec_row['water_m3']], y=[rec_row['total_GHG']], mode="markers", marker=dict(size=18, color="gold", symbol="star"), name="Recommended Optimal")
            st.plotly_chart(fig_p2, use_container_width=True)

# -----------------------------------------------------------------------------
# TAB 5: ARCHITECTURE & METHODOLOGY
# -----------------------------------------------------------------------------
with tab5:
    st.subheader("📐 System Architecture & Methodological Blueprint")

    arch_img_path = FIGURES_DIR / "architecture_diagram.png"
    df_img_path = FIGURES_DIR / "dataflow_diagram.png"

    col_arch1, col_arch2 = st.columns(2)
    with col_arch1:
        st.markdown("#### System Architecture Diagram")
        if arch_img_path.exists():
            st.image(str(arch_img_path), use_container_width=True)
    with col_arch2:
        st.markdown("#### End-to-End Dataflow Diagram")
        if df_img_path.exists():
            st.image(str(df_img_path), use_container_width=True)

    st.markdown(r"""
    ### 🔬 Scientific & Mathematical Transparency Matrix
    - **Yield Prediction Model**: Data-driven Gradient Boosting ensemble trained on synthetic agronomic dataset ($R^2 = 0.866$).
    - **Ethanol Bio-conversion**: Stoichiometric conversion (0.5114 kg ethanol / kg sucrose) adjusted by empirical fermentation ($90\%$) and distillation ($95\%$) recovery factors.
    - **Water Model**: Agricultural gross withdrawal (irrigation + effective rainfall) + mill processing ($1.5\text{ m}^3/\text{t cane}$).
    - **Biogenic N2O Emissions**: IPCC Tier 1 direct ($1.0\%$) and indirect ($0.4\%$) emission factors converted via GWP-100 factor ($273.0$).
    - **Lifecycle Carbon Footprint**: Cradle-to-gate LCA boundary covering N synthesis, field operations, pumping, cane transport, and biorefinery processing.
    """)
