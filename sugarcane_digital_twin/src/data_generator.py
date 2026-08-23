"""
src/data_generator.py

Synthetic Sugarcane Agronomic Data Generator
============================================

Generates a realistic synthetic dataset of sugarcane field observations (1,200 rows)
incorporating non-linear agronomic responses (Mitscherlich response curve for N,
pH optima, water response, NDVI correlation, temperature bounds, diminishing returns).
"""

import numpy as np
import pandas as pd
from pathlib import Path
import sys

# Ensure parent directory is in python path for imports
sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.config import DATA_DIR

def generate_sugarcane_dataset(num_samples: int = 1200, seed: int = 42) -> pd.DataFrame:
    """
    Generate synthetic sugarcane field dataset with realistic non-linear agronomic relationships.
    """
    np.random.seed(seed)

    # 1. Field metadata
    field_area_ha = np.round(np.random.uniform(10.0, 200.0, num_samples), 1)
    # Tropical/Subtropical sugarcane growing coordinates (e.g. Sao Paulo / Maharashtra / Queensland bounds)
    location_latitude = np.round(np.random.uniform(-22.5, -15.0, num_samples), 4)
    location_longitude = np.round(np.random.uniform(-48.5, -45.0, num_samples), 4)

    # 2. Soil variables
    soil_pH = np.round(np.random.normal(6.5, 0.7, num_samples), 2)
    soil_pH = np.clip(soil_pH, 4.8, 8.5)

    soil_nitrogen = np.round(np.random.uniform(20.0, 90.0, num_samples), 1)  # ppm
    soil_phosphorus = np.round(np.random.uniform(10.0, 65.0, num_samples), 1)  # ppm
    soil_potassium = np.round(np.random.uniform(50.0, 260.0, num_samples), 1)  # ppm
    soil_moisture = np.round(np.random.uniform(15.0, 45.0, num_samples), 1)  # % volumetric

    # 3. Weather variables
    temperature = np.round(np.random.uniform(20.0, 36.0, num_samples), 1)  # °C
    rainfall = np.round(np.random.uniform(500.0, 1600.0, num_samples), 1)  # mm/season
    humidity = np.round(np.random.uniform(45.0, 88.0, num_samples), 1)  # %

    # 4. Crop variables
    crop_age_days = np.random.randint(300, 420, num_samples)
    varieties = ["RB966928", "CTC4", "SP81-3250", "Co 86032"]
    sugarcane_variety = np.random.choice(varieties, num_samples)

    # 5. Management variables
    nitrogen_fertilizer_kg_ha = np.round(np.random.uniform(40.0, 280.0, num_samples), 1)
    irrigation_mm = np.round(np.random.uniform(0.0, 250.0, num_samples), 1)
    irrigation_efficiency = np.round(np.random.uniform(0.60, 0.90, num_samples), 2)

    # 6. Synthesize NDVI (dependent on soil moisture, nitrogen, and crop age)
    ndvi_base = 0.45 + 0.0008 * (nitrogen_fertilizer_kg_ha + soil_nitrogen) + 0.004 * soil_moisture + 0.0005 * crop_age_days
    NDVI = np.round(ndvi_base + np.random.normal(0, 0.03, num_samples), 3)
    NDVI = np.clip(NDVI, 0.35, 0.92)

    # 7. Non-linear Target Variable Synthesis: sugarcane_yield_t_ha
    # Baseline maximum potential yield under optimal conditions: ~110 t/ha
    base_potential = 95.0

    # pH response (Parabolic optimum around 6.4 - 6.8)
    ph_factor = 1.0 - 0.08 * ((soil_pH - 6.5) ** 2)
    ph_factor = np.clip(ph_factor, 0.6, 1.0)

    # Nitrogen response with diminishing returns (Mitscherlich equation)
    # Total available N = soil_N + applied_N
    total_N = soil_nitrogen + nitrogen_fertilizer_kg_ha
    # N factor approaches ~1.15 max at high N, showing saturation and slight penalty at extreme excess (>260)
    n_factor = 1.25 * (1.0 - np.exp(-0.011 * total_N))
    diff_n = np.maximum(0.0, nitrogen_fertilizer_kg_ha - 220.0)
    excess_n_penalty = 0.0004 * (diff_n ** 1.2)
    n_factor = n_factor - excess_n_penalty

    # Water response (Effective rainfall + applied irrigation * efficiency)
    total_effective_water = rainfall * 0.70 + irrigation_mm * irrigation_efficiency + soil_moisture * 10
    # Sugarcane optimum water ~1100-1400 mm
    water_ratio = total_effective_water / 1200.0
    water_factor = np.where(water_ratio <= 1.0, 
                            0.3 + 0.7 * np.sin(np.pi * 0.5 * water_ratio), 
                            1.0 - 0.05 * (water_ratio - 1.0)) # slight drop if waterlogged
    water_factor = np.clip(water_factor, 0.4, 1.0)

    # Temperature factor (Optimum 27-31°C)
    temp_diff = np.abs(temperature - 28.5)
    temp_factor = np.clip(1.0 - 0.02 * temp_diff, 0.65, 1.0)

    # Age factor (Older crop accumulates more biomass up to ~380 days)
    age_factor = 0.85 + 0.3 * ((crop_age_days - 300) / 120.0)

    # Variety factor multiplier
    variety_map = {"RB966928": 1.04, "CTC4": 1.0, "SP81-3250": 0.98, "Co 86032": 1.02}
    variety_factor = np.array([variety_map[v] for v in sugarcane_variety])

    # NDVI biomass multiplier
    ndvi_factor = 0.7 + 0.4 * NDVI

    # Combine multiplicative & additive response
    raw_yield = base_potential * ph_factor * n_factor * water_factor * temp_factor * age_factor * variety_factor * ndvi_factor

    # Add realistic random noise (std ~4.5 t/ha)
    noise = np.random.normal(0, 4.5, num_samples)
    sugarcane_yield_t_ha = np.round(raw_yield + noise, 2)
    sugarcane_yield_t_ha = np.clip(sugarcane_yield_t_ha, 35.0, 145.0)

    df = pd.DataFrame({
        "field_area_ha": field_area_ha,
        "location_latitude": location_latitude,
        "location_longitude": location_longitude,
        "soil_pH": soil_pH,
        "soil_nitrogen": soil_nitrogen,
        "soil_phosphorus": soil_phosphorus,
        "soil_potassium": soil_potassium,
        "soil_moisture": soil_moisture,
        "temperature": temperature,
        "rainfall": rainfall,
        "humidity": humidity,
        "crop_age_days": crop_age_days,
        "sugarcane_variety": sugarcane_variety,
        "NDVI": NDVI,
        "nitrogen_fertilizer_kg_ha": nitrogen_fertilizer_kg_ha,
        "irrigation_mm": irrigation_mm,
        "irrigation_efficiency": irrigation_efficiency,
        "sugarcane_yield_t_ha": sugarcane_yield_t_ha
    })

    return df

if __name__ == "__main__":
    df = generate_sugarcane_dataset(num_samples=1200, seed=42)
    output_path = DATA_DIR / "sugarcane_dataset.csv"
    df.to_csv(output_path, index=False)
    print(f"Generated synthetic sugarcane dataset with {len(df)} rows saved to {output_path}")
    print(df.head())
