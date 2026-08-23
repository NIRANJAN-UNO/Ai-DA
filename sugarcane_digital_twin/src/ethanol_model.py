"""
src/ethanol_model.py

Ethanol Production Model
========================

Transparent biochemical process calculation model converting predicted sugarcane yield 
into ethanol volume per hectare and total field output.

Sugarcane (tonnes) 
  --> Recoverable Sucrose (kg) 
  --> Fermentable Sugar (kg) 
  --> Stoichiometric Ethanol Mass (kg) 
  --> Recovered Bioethanol Mass (kg) 
  --> Bioethanol Volume (Litres)
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.config import (
    RECOVERABLE_SUGAR_FRACTION,
    FERMENTATION_EFFICIENCY,
    STOICHIOMETRIC_ETHANOL_YIELD,
    ETHANOL_RECOVERY_EFFICIENCY,
    ETHANOL_DENSITY_KG_L
)

class EthanolProductionModel:
    """
    Bioethanol production calculation engine.
    """
    def __init__(
        self,
        recoverable_sugar_fraction: float = RECOVERABLE_SUGAR_FRACTION,
        fermentation_efficiency: float = FERMENTATION_EFFICIENCY,
        recovery_efficiency: float = ETHANOL_RECOVERY_EFFICIENCY,
        ethanol_density: float = ETHANOL_DENSITY_KG_L
    ):
        self.sugar_fraction = recoverable_sugar_fraction
        self.fermentation_eff = fermentation_efficiency
        self.recovery_eff = recovery_efficiency
        self.density = ethanol_density

    def calculate(self, sugarcane_yield_t_ha: float, field_area_ha: float = 100.0) -> dict:
        """
        Calculate bioethanol yield per hectare and total volume.
        """
        # 1. Sugarcane biomass in kg/ha
        cane_mass_kg_ha = sugarcane_yield_t_ha * 1000.0

        # 2. Recoverable sucrose content (kg/ha)
        recoverable_sucrose_kg_ha = cane_mass_kg_ha * self.sugar_fraction

        # 3. Fermentable sugar mass actually converted (kg/ha)
        fermentable_sugar_kg_ha = recoverable_sucrose_kg_ha * self.fermentation_eff

        # 4. Stoichiometric ethanol yield mass (kg/ha)
        stoichiometric_ethanol_kg_ha = fermentable_sugar_kg_ha * STOICHIOMETRIC_ETHANOL_YIELD

        # 5. Recovered ethanol mass after distillation/dehydration (kg/ha)
        recovered_ethanol_kg_ha = stoichiometric_ethanol_kg_ha * self.recovery_eff

        # 6. Ethanol volume in Litres/ha
        ethanol_litres_per_ha = recovered_ethanol_kg_ha / self.density

        # 7. Total ethanol volume for field
        ethanol_litres_total = ethanol_litres_per_ha * field_area_ha

        return {
            "sugarcane_yield_t_ha": round(sugarcane_yield_t_ha, 2),
            "recoverable_sugar_kg_ha": round(recoverable_sucrose_kg_ha, 2),
            "ethanol_litres_per_ha": round(ethanol_litres_per_ha, 2),
            "ethanol_litres_total": round(ethanol_litres_total, 2),
            "ethanol_mass_total_kg": round(recovered_ethanol_kg_ha * field_area_ha, 2)
        }

if __name__ == "__main__":
    model = EthanolProductionModel()
    res = model.calculate(sugarcane_yield_t_ha=100.0, field_area_ha=100.0)
    print("Ethanol Production Calculation Example:")
    for k, v in res.items():
        print(f"  {k}: {v}")
