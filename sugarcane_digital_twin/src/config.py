"""
sugarcane_digital_twin/src/config.py

Global Scientific Configuration and Assumptions Repository
===========================================================

This module centralizes all physical constants, conversion factors, 
emission factors, and empirical coefficients used across the sugarcane 
digital twin, environmental models, and multi-objective optimization.

SCIENTIFIC TRANSPARENCY NOTE:
- Measured/Input Data: Soil test parameters, weather stats, management inputs.
- ML Predictions: Sugarcane crop yield (t/ha).
- Model Assumptions: Conversion efficiencies, emission factors, energy densities.
- Calculated Outputs: Ethanol yield, water intensity, N2O/GHG emissions, fuel displacement.

All placeholder parameters are explicitly tagged with [ASSUMPTION].
"""

import os
from pathlib import Path

# Load environment variables from .env if present
try:
    from dotenv import load_dotenv
    env_file = Path(__file__).resolve().parent.parent / ".env"
    if env_file.exists():
        load_dotenv(env_file)
except ImportError:
    pass

# Base Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
MODELS_DIR = BASE_DIR / "models"
RESULTS_DIR = BASE_DIR / "results"
FIGURES_DIR = RESULTS_DIR / "figures"

# Ensure directories exist
for p in [DATA_DIR, MODELS_DIR, RESULTS_DIR, FIGURES_DIR]:
    p.mkdir(parents=True, exist_ok=True)

# -----------------------------------------------------------------------------
# 1. ETHANOL PRODUCTION MODEL CONSTANTS
# -----------------------------------------------------------------------------
# Recoverable sugar content in harvested sugarcane biomass (w/w fraction).
# Typical tropical sugarcane sucrose content ranges between 12% and 15%.
# Type: [ASSUMPTION - Empirical literature baseline]
RECOVERABLE_SUGAR_FRACTION = 0.135  # 13.5% sucrose content by weight

# Industrial fermentation efficiency of sugar to bioethanol.
# Theoretical Gay-Lussac limit is 0.511 kg ethanol / kg glucose.
# Industrial conversion achieves ~88-92% of theoretical limit.
# Type: [ASSUMPTION - Bioprocess efficiency]
FERMENTATION_EFFICIENCY = 0.90  # 90% stoichiometric efficiency

# Stoichiometric conversion factor (kg ethanol per kg glucose/sucrose hydrolyzed)
# C6H12O6 -> 2 C2H5OH + 2 CO2 (46.07*2 / 180.16 = 0.5114)
# Type: [SCIENTIFIC CONSTANT]
STOICHIOMETRIC_ETHANOL_YIELD = 0.5114

# Ethanol distillation and dehydration recovery efficiency.
# Type: [ASSUMPTION - Industrial distillation recovery]
ETHANOL_RECOVERY_EFFICIENCY = 0.95  # 95% recovery

# Density of anhydrous bioethanol at 20°C (kg/L)
# Type: [PHYSICAL CONSTANT - Standard reference]
ETHANOL_DENSITY_KG_L = 0.789  # kg / Litre

# -----------------------------------------------------------------------------
# 2. PETROLEUM DISPLACEMENT & ENERGY CONSTANTS
# -----------------------------------------------------------------------------
# Lower Heating Value (LHV) of anhydrous bioethanol (MJ/L)
# Type: [PHYSICAL CONSTANT - Standard biofuel energy density]
ETHANOL_LHV_MJ_L = 21.2  # MJ / Litre

# Lower Heating Value (LHV) of conventional gasoline (MJ/L)
# Type: [PHYSICAL CONSTANT - Standard fossil fuel energy density]
GASOLINE_LHV_MJ_L = 32.4  # MJ / Litre

# Note: Energy equivalency ratio = 21.2 / 32.4 = 0.654 L gasoline equivalent per L ethanol.
# Market fuel substitution may vary based on engine thermal efficiency.

# -----------------------------------------------------------------------------
# 3. WATER CONSUMPTION MODEL CONSTANTS
# -----------------------------------------------------------------------------
# Default agricultural irrigation application efficiency (0.0 to 1.0)
# Drip irrigation: 0.85-0.90, Sprinkler: 0.70-0.80, Surface: 0.50-0.65
# Type: [ASSUMPTION - Agronomic field default]
IRRIGATION_EFFICIENCY_DEFAULT = 0.75

# Processing water requirement per tonne of sugarcane processed in mill/biorefinery (m3/t)
# Typical sugarcane biorefinery consumes 1.2 - 2.0 m3 water / tonne cane.
# Type: [ASSUMPTION - Mill operational benchmark]
PROCESSING_WATER_M3_PER_TONNE = 1.5  # m3 water / t cane

# Water conversion factor: 1 mm irrigation on 1 hectare = 10 m3 water
# Type: [PHYSICAL CONSTANT]
MM_HA_TO_M3 = 10.0

# -----------------------------------------------------------------------------
# 4. NITROGEN & DIRECT/INDIRECT N2O EMISSION CONSTANTS
# -----------------------------------------------------------------------------
# Fraction of synthetic N fertilizer emitted as direct N2O-N (IPCC Tier 1 default: 1%)
# Type: [ASSUMPTION - IPCC 2019 Refinement Guidelines]
N2O_EMISSION_FACTOR_DIRECT = 0.010

# Fraction of synthetic N fertilizer lost to volatilization and leaching contributing to indirect N2O-N
# Type: [ASSUMPTION - IPCC Tier 1 default]
N2O_EMISSION_FACTOR_INDIRECT = 0.004

# Molecular weight ratio converting N2O-N to full N2O mass (44.013 / 28.013 = 1.5711)
# Type: [PHYSICAL CONSTANT - Stoichiometric mass ratio]
N2O_TO_N_CONVERSION = 44.013 / 28.013  # ~1.5711

# Global Warming Potential (100-year GWP) of N2O relative to CO2 (IPCC Sixth Assessment Report - AR6)
# Type: [SCIENTIFIC CONSTANT - IPCC AR6]
N2O_GWP_100 = 273.0  # kg CO2e / kg N2O

# -----------------------------------------------------------------------------
# 5. LIFECYCLE GREENHOUSE GAS (GHG) EMISSION FACTORS
# -----------------------------------------------------------------------------
# Upstream GHG footprint of synthetic Nitrogen fertilizer manufacture (Haber-Bosch process + transport)
# Type: [ASSUMPTION - Ecoinvent / Agri-footprint LCA average]
FERTILIZER_PROD_EF_KG_CO2E_PER_KG_N = 3.5  # kg CO2e / kg N

# Farm diesel & machinery fuel footprint for soil prep, planting, harvesting, cultivation (kg CO2e / ha)
# Type: [ASSUMPTION - Agronomic operations LCA benchmark]
FARM_MACHINERY_EF_KG_CO2E_PER_HA = 250.0  # kg CO2e / ha

# Irrigation pumping energy carbon intensity (kg CO2e / mm applied water / ha)
# Type: [ASSUMPTION - Electric pumping grid intensity baseline]
IRRIGATION_ENERGY_EF_KG_CO2E_PER_MM = 1.2  # kg CO2e / mm / ha

# Cane transportation emission factor from farm gate to biorefinery mill (kg CO2e / tonne cane)
# Type: [ASSUMPTION - Regional truck haulage LCA factor]
TRANSPORT_EF_KG_CO2E_PER_TONNE = 4.0  # kg CO2e / t cane

# Biorefinery ethanol processing GHG footprint (kg CO2e / L ethanol produced)
# (Net value accounting for steam generation and bagasse cogeneration offset)
# Type: [ASSUMPTION - Biorefinery process LCA]
PROCESSING_EF_KG_CO2E_PER_L_ETHANOL = 0.35  # kg CO2e / L ethanol

# Conventional Gasoline Well-to-Wheel (WTW) lifecycle GHG intensity (kg CO2e / L gasoline)
# Type: [ASSUMPTION - Reference fossil fuel LCA baseline]
PETROLEUM_REF_EF_KG_CO2E_PER_L_GASOLINE = 3.15  # kg CO2e / L gasoline

# -----------------------------------------------------------------------------
# 6. DIGITAL TWIN SIMULATION & OPTIMIZATION DEFAULTS
# -----------------------------------------------------------------------------
DEFAULT_FIELD_AREA_HA = float(os.getenv("DEFAULT_FIELD_AREA_HA", 100.0))  # standard baseline field size in hectares
BASELINE_NITROGEN_KG_HA = float(os.getenv("BASELINE_NITROGEN_KG_HA", 180.0))  # standard baseline N application rate
BASELINE_IRRIGATION_MM = float(os.getenv("BASELINE_IRRIGATION_MM", 150.0))   # standard baseline irrigation depth

# Minimum production constraint threshold (Fraction of baseline ethanol yield)
MIN_ETHANOL_PRODUCTION_THRESHOLD = float(os.getenv("MIN_ETHANOL_PRODUCTION_THRESHOLD", 0.95))  # 95% of baseline ethanol production
