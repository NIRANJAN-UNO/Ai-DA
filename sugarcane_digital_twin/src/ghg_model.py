"""
src/ghg_model.py

Lifecycle Greenhouse Gas (GHG) Emissions Model
==============================================

Estimates cradle-to-gate lifecycle GHG emissions for sugarcane bioethanol production
and compares against baseline conventional petroleum gasoline emissions.

System Boundary:
- Ethanol Pathway: Upstream N fertilizer production + Soil N2O emissions + Irrigation pumping energy 
  + Farm machinery operations + Cane hauling transport + Mill ethanol processing.
- Petroleum Reference Pathway: Well-to-Wheel (WTW) lifecycle emissions of energy-equivalent gasoline.
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.config import (
    FERTILIZER_PROD_EF_KG_CO2E_PER_KG_N,
    FARM_MACHINERY_EF_KG_CO2E_PER_HA,
    IRRIGATION_ENERGY_EF_KG_CO2E_PER_MM,
    TRANSPORT_EF_KG_CO2E_PER_TONNE,
    PROCESSING_EF_KG_CO2E_PER_L_ETHANOL,
    PETROLEUM_REF_EF_KG_CO2E_PER_L_GASOLINE
)

class LifecycleGHGModel:
    """
    Lifecycle GHG footprint and petroleum displacement comparison model.
    """
    def __init__(
        self,
        fertilizer_prod_ef: float = FERTILIZER_PROD_EF_KG_CO2E_PER_KG_N,
        farm_machinery_ef: float = FARM_MACHINERY_EF_KG_CO2E_PER_HA,
        irrigation_energy_ef: float = IRRIGATION_ENERGY_EF_KG_CO2E_PER_MM,
        transport_ef: float = TRANSPORT_EF_KG_CO2E_PER_TONNE,
        processing_ef: float = PROCESSING_EF_KG_CO2E_PER_L_ETHANOL,
        petroleum_ref_ef: float = PETROLEUM_REF_EF_KG_CO2E_PER_L_GASOLINE
    ):
        self.fert_prod_ef = fertilizer_prod_ef
        self.machinery_ef = farm_machinery_ef
        self.irrigation_ef = irrigation_energy_ef
        self.transport_ef = transport_ef
        self.processing_ef = processing_ef
        self.petroleum_ref_ef = petroleum_ref_ef

    def calculate(
        self,
        nitrogen_fertilizer_kg_ha: float,
        irrigation_mm: float,
        sugarcane_yield_t_ha: float,
        ethanol_litres_total: float,
        n2o_co2e_total_kg: float,
        gasoline_equivalent_litres: float,
        field_area_ha: float = 100.0
    ) -> dict:
        """
        Calculate individual GHG emission components, total ethanol pathway emissions, 
        petroleum reference emissions, and net avoided carbon emissions.
        """
        # 1. Upstream N fertilizer manufacturing emissions (kg CO2e)
        fert_prod_ghg = nitrogen_fertilizer_kg_ha * field_area_ha * self.fert_prod_ef

        # 2. Soil N2O biogenic field emissions (kg CO2e)
        field_n2o_ghg = n2o_co2e_total_kg

        # 3. Irrigation water pumping energy emissions (kg CO2e)
        irrigation_energy_ghg = irrigation_mm * field_area_ha * self.irrigation_ef

        # 4. Farm machinery & diesel operations (kg CO2e)
        farm_machinery_ghg = self.machinery_ef * field_area_ha

        # 5. Cane transportation from farm gate to biorefinery (kg CO2e)
        transport_ghg = sugarcane_yield_t_ha * field_area_ha * self.transport_ef

        # 6. Biorefinery ethanol processing & distillation (kg CO2e)
        processing_ghg = ethanol_litres_total * self.processing_ef

        # Total Ethanol Pathway Lifecycle GHG Emissions (kg CO2e)
        total_ethanol_pathway_GHG = (
            fert_prod_ghg +
            field_n2o_ghg +
            irrigation_energy_ghg +
            farm_machinery_ghg +
            transport_ghg +
            processing_ghg
        )

        # Baseline Petroleum Pathway Lifecycle GHG Emissions (kg CO2e)
        petroleum_reference_GHG = gasoline_equivalent_litres * self.petroleum_ref_ef

        # Net Avoided GHG Emissions (Potential reduction)
        potential_GHG_reduction = petroleum_reference_GHG - total_ethanol_pathway_GHG

        # Percentage carbon intensity reduction vs petroleum
        if petroleum_reference_GHG > 0:
            percentage_GHG_reduction = (potential_GHG_reduction / petroleum_reference_GHG) * 100.0
        else:
            percentage_GHG_reduction = 0.0

        # Carbon Intensity per Litre Bioethanol (kg CO2e / L)
        carbon_intensity_kg_co2e_per_L = total_ethanol_pathway_GHG / max(1.0, ethanol_litres_total)

        return {
            "fertilizer_production_ghg_kg": round(fert_prod_ghg, 2),
            "soil_n2o_ghg_kg": round(field_n2o_ghg, 2),
            "irrigation_energy_ghg_kg": round(irrigation_energy_ghg, 2),
            "farm_machinery_ghg_kg": round(farm_machinery_ghg, 2),
            "transport_ghg_kg": round(transport_ghg, 2),
            "processing_ghg_kg": round(processing_ghg, 2),
            "total_ethanol_pathway_GHG_kg": round(total_ethanol_pathway_GHG, 2),
            "total_ethanol_pathway_GHG_tonnes": round(total_ethanol_pathway_GHG / 1000.0, 2),
            "petroleum_reference_GHG_kg": round(petroleum_reference_GHG, 2),
            "potential_GHG_reduction_kg": round(potential_GHG_reduction, 2),
            "potential_GHG_reduction_tonnes": round(potential_GHG_reduction / 1000.0, 2),
            "percentage_GHG_reduction": round(percentage_GHG_reduction, 2),
            "carbon_intensity_kg_co2e_per_L": round(carbon_intensity_kg_co2e_per_L, 4)
        }

if __name__ == "__main__":
    model = LifecycleGHGModel()
    res = model.calculate(
        nitrogen_fertilizer_kg_ha=180.0,
        irrigation_mm=150.0,
        sugarcane_yield_t_ha=100.0,
        ethanol_litres_total=600000.0,
        n2o_co2e_total_kg=13840.0,
        gasoline_equivalent_litres=392500.0,
        field_area_ha=100.0
    )
    print("Lifecycle GHG Model Calculation Example:")
    for k, v in res.items():
        print(f"  {k}: {v}")
