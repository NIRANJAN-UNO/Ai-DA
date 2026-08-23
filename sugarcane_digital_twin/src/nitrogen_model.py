"""
src/nitrogen_model.py

Nitrogen Impact and N2O Emission Model
======================================

Calculates nitrous oxide (N2O) emissions resulting from synthetic nitrogen fertilizer application
in sugarcane fields using IPCC Tier 1 emission factors.

SCIENTIFIC EXPLANATION:
Synthetic N fertilizer applied to soil undergoes microbial nitrification and denitrification.
A fraction of applied N is emitted as N2O gas. N2O is a potent greenhouse gas with a 100-year 
Global Warming Potential (GWP) of 273 relative to CO2 (IPCC AR6). Synthetic N fertilizer itself 
does not possess GWP; rather, the biogenic N2O emitted from soil drives radiative forcing.
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.config import (
    N2O_EMISSION_FACTOR_DIRECT,
    N2O_EMISSION_FACTOR_INDIRECT,
    N2O_TO_N_CONVERSION,
    N2O_GWP_100
)

class NitrogenImpactModel:
    """
    Nitrogen application impact and biogenic N2O emissions calculator.
    """
    def __init__(
        self,
        direct_ef: float = N2O_EMISSION_FACTOR_DIRECT,
        indirect_ef: float = N2O_EMISSION_FACTOR_INDIRECT,
        conversion_factor: float = N2O_TO_N_CONVERSION,
        gwp_100: float = N2O_GWP_100
    ):
        self.direct_ef = direct_ef
        self.indirect_ef = indirect_ef
        self.conversion_factor = conversion_factor
        self.gwp_100 = gwp_100

    def calculate(self, nitrogen_fertilizer_kg_ha: float, field_area_ha: float = 100.0) -> dict:
        """
        Calculate N applied, direct/indirect N2O emissions mass, and CO2-equivalent emissions.
        """
        # 1. Total Nitrogen applied across field (kg N)
        total_N_applied_kg = nitrogen_fertilizer_kg_ha * field_area_ha

        # 2. Total N2O-N mass emitted (kg N2O-N)
        total_ef = self.direct_ef + self.indirect_ef
        n2o_n_mass_kg = total_N_applied_kg * total_ef

        # 3. Full N2O molecule mass emitted (kg N2O)
        n2o_mass_kg = n2o_n_mass_kg * self.conversion_factor

        # 4. N2O Greenhouse Gas footprint in CO2-equivalent (kg CO2e)
        n2o_co2e_kg = n2o_mass_kg * self.gwp_100

        # Per hectare indicators
        n2o_kg_ha = n2o_mass_kg / field_area_ha
        n2o_co2e_kg_ha = n2o_co2e_kg / field_area_ha

        return {
            "N_applied_kg_ha": round(nitrogen_fertilizer_kg_ha, 2),
            "total_N_applied_kg": round(total_N_applied_kg, 2),
            "estimated_N2O_kg_ha": round(n2o_kg_ha, 4),
            "estimated_N2O_mass_total_kg": round(n2o_mass_kg, 2),
            "estimated_N2O_CO2e_kg_ha": round(n2o_co2e_kg_ha, 2),
            "estimated_N2O_CO2e_total_kg": round(n2o_co2e_kg, 2)
        }

if __name__ == "__main__":
    model = NitrogenImpactModel()
    res = model.calculate(nitrogen_fertilizer_kg_ha=180.0, field_area_ha=100.0)
    print("Nitrogen / N2O Emission Calculation Example:")
    for k, v in res.items():
        print(f"  {k}: {v}")
