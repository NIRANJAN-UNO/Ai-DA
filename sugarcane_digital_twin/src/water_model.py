"""
src/water_model.py

Water Consumption Model
=======================

Distinguishes between agricultural field water withdrawal (irrigation + effective rainfall)
and biorefinery industrial processing water consumption.

System Boundary:
- Agricultural Water: Total applied irrigation volume (withdrawal) and effective precipitation.
- Industrial Processing Water: Mill crushing, steam generation, distillation, and cooling.
- Water Intensity: Total m3 water consumed/withdrawn per Litre of bioethanol produced.
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.config import MM_HA_TO_M3, PROCESSING_WATER_M3_PER_TONNE, IRRIGATION_EFFICIENCY_DEFAULT

class WaterConsumptionModel:
    """
    Water consumption and intensity estimation engine.
    """
    def __init__(
        self,
        processing_water_per_tonne: float = PROCESSING_WATER_M3_PER_TONNE,
        default_irrigation_eff: float = IRRIGATION_EFFICIENCY_DEFAULT
    ):
        self.processing_water_per_tonne = processing_water_per_tonne
        self.default_irrigation_eff = default_irrigation_eff

    def calculate(
        self,
        irrigation_mm: float,
        rainfall_mm: float,
        sugarcane_yield_t_ha: float,
        ethanol_litres_total: float,
        field_area_ha: float = 100.0,
        irrigation_efficiency: float = None
    ) -> dict:
        """
        Calculate agricultural water, industrial processing water, total water (m3), and water intensity (m3/L).
        """
        if irrigation_efficiency is None:
            irrigation_efficiency = self.default_irrigation_eff

        # 1. Agricultural Applied Irrigation Water (m3) - Gross Withdrawal
        irrigation_water_m3 = irrigation_mm * MM_HA_TO_M3 * field_area_ha

        # 2. Agricultural Effective Rainfall (m3) (assuming 75% effective precipitation fraction)
        effective_rainfall_mm = rainfall_mm * 0.75
        effective_rainfall_m3 = effective_rainfall_mm * MM_HA_TO_M3 * field_area_ha

        # 3. Total Agricultural Field Water Input (m3)
        agricultural_water_m3 = irrigation_water_m3 + effective_rainfall_m3

        # 4. Industrial Processing Water (m3) in Mill & Distillation
        total_sugarcane_harvested_t = sugarcane_yield_t_ha * field_area_ha
        processing_water_m3 = total_sugarcane_harvested_t * self.processing_water_per_tonne

        # 5. Combined Total Water (m3)
        total_water_m3 = agricultural_water_m3 + processing_water_m3

        # 6. Water Intensity (m3 water per Litre ethanol)
        if ethanol_litres_total > 0:
            water_intensity_m3_per_L = total_water_m3 / ethanol_litres_total
        else:
            water_intensity_m3_per_L = 0.0

        return {
            "irrigation_water_m3": round(irrigation_water_m3, 2),
            "effective_rainfall_m3": round(effective_rainfall_m3, 2),
            "agricultural_water_m3": round(agricultural_water_m3, 2),
            "processing_water_m3": round(processing_water_m3, 2),
            "total_water_m3": round(total_water_m3, 2),
            "water_intensity_m3_per_L": round(water_intensity_m3_per_L, 4)
        }

if __name__ == "__main__":
    model = WaterConsumptionModel()
    res = model.calculate(
        irrigation_mm=150.0,
        rainfall_mm=1000.0,
        sugarcane_yield_t_ha=100.0,
        ethanol_litres_total=600000.0,
        field_area_ha=100.0
    )
    print("Water Consumption Calculation Example:")
    for k, v in res.items():
        print(f"  {k}: {v}")
