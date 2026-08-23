"""
src/digital_twin.py

Sugarcane Field Digital Twin Engine
====================================

Encapsulates virtual sugarcane field state, ML yield prediction, biochemical ethanol 
conversion, agricultural/industrial water accounting, biogenic nitrogen emissions, 
and lifecycle GHG footprint into a unified object model.
"""

import pandas as pd
import numpy as np
from typing import Dict, Any, Union
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.config import DEFAULT_FIELD_AREA_HA, BASELINE_NITROGEN_KG_HA, BASELINE_IRRIGATION_MM
from src.yield_prediction import SugarcaneYieldPredictor
from src.ethanol_model import EthanolProductionModel
from src.petroleum_model import PetroleumDisplacementModel
from src.water_model import WaterConsumptionModel
from src.nitrogen_model import NitrogenImpactModel
from src.ghg_model import LifecycleGHGModel

class DigitalTwin:
    """
    Virtual Sugarcane Field Digital Twin.
    """
    def __init__(self, field_id: str = "Virtual_Field_01", field_state: Dict[str, Any] = None):
        self.field_id = field_id

        # Default field state
        self.state = {
            "field_area_ha": DEFAULT_FIELD_AREA_HA,
            "soil_pH": 6.5,
            "soil_nitrogen": 45.0,
            "soil_phosphorus": 30.0,
            "soil_potassium": 150.0,
            "soil_moisture": 30.0,
            "temperature": 28.0,
            "rainfall": 1000.0,
            "humidity": 65.0,
            "crop_age_days": 360,
            "sugarcane_variety": "RB966928",
            "NDVI": 0.75,
            "nitrogen_fertilizer_kg_ha": BASELINE_NITROGEN_KG_HA,
            "irrigation_mm": BASELINE_IRRIGATION_MM,
            "irrigation_efficiency": 0.75
        }

        if field_state:
            self.state.update(field_state)

        # Initialize sub-models
        self.yield_predictor = SugarcaneYieldPredictor()
        self.ethanol_model = EthanolProductionModel()
        self.petroleum_model = PetroleumDisplacementModel()
        self.water_model = WaterConsumptionModel()
        self.nitrogen_model = NitrogenImpactModel()
        self.ghg_model = LifecycleGHGModel()

        self.predicted_yield_t_ha = None
        self.simulation_results = None

    def update_field_state(self, **kwargs) -> Dict[str, Any]:
        """
        Update arbitrary state variables of the virtual sugarcane field.
        """
        for k, v in kwargs.items():
            if k in self.state:
                self.state[k] = v
        return self.state

    def predict_yield(self) -> float:
        """
        Predict sugarcane crop yield (t/ha) using the trained ML model.
        """
        self.predicted_yield_t_ha = self.yield_predictor.predict(self.state)
        return self.predicted_yield_t_ha

    def estimate_ethanol(self, yield_t_ha: float = None) -> dict:
        """
        Estimate bioethanol production volume from sugarcane yield.
        """
        if yield_t_ha is None:
            yield_t_ha = self.predict_yield()
        return self.ethanol_model.calculate(
            sugarcane_yield_t_ha=yield_t_ha,
            field_area_ha=self.state["field_area_ha"]
        )

    def estimate_water(self, yield_t_ha: float = None, ethanol_litres_total: float = None) -> dict:
        """
        Estimate agricultural water withdrawal, industrial water, and water intensity.
        """
        if yield_t_ha is None:
            yield_t_ha = self.predict_yield()
        if ethanol_litres_total is None:
            eth_res = self.estimate_ethanol(yield_t_ha)
            ethanol_litres_total = eth_res["ethanol_litres_total"]

        return self.water_model.calculate(
            irrigation_mm=self.state["irrigation_mm"],
            rainfall_mm=self.state["rainfall"],
            sugarcane_yield_t_ha=yield_t_ha,
            ethanol_litres_total=ethanol_litres_total,
            field_area_ha=self.state["field_area_ha"],
            irrigation_efficiency=self.state["irrigation_efficiency"]
        )

    def estimate_nitrogen_impact(self) -> dict:
        """
        Estimate N application, direct/indirect biogenic N2O, and N2O CO2e mass.
        """
        return self.nitrogen_model.calculate(
            nitrogen_fertilizer_kg_ha=self.state["nitrogen_fertilizer_kg_ha"],
            field_area_ha=self.state["field_area_ha"]
        )

    def estimate_petroleum_displacement(self, ethanol_litres_total: float = None) -> dict:
        """
        Estimate petroleum energy displacement based on bioethanol LHV output.
        """
        if ethanol_litres_total is None:
            eth_res = self.estimate_ethanol()
            ethanol_litres_total = eth_res["ethanol_litres_total"]
        return self.petroleum_model.calculate(ethanol_litres_total=ethanol_litres_total)

    def estimate_ghg(
        self,
        yield_t_ha: float = None,
        ethanol_litres_total: float = None,
        n2o_co2e_total_kg: float = None,
        gasoline_equivalent_litres: float = None
    ) -> dict:
        """
        Estimate complete lifecycle GHG emissions footprint and avoided carbon emissions.
        """
        if yield_t_ha is None:
            yield_t_ha = self.predict_yield()
        if ethanol_litres_total is None:
            eth_res = self.estimate_ethanol(yield_t_ha)
            ethanol_litres_total = eth_res["ethanol_litres_total"]
        if n2o_co2e_total_kg is None:
            n2o_res = self.estimate_nitrogen_impact()
            n2o_co2e_total_kg = n2o_res["estimated_N2O_CO2e_total_kg"]
        if gasoline_equivalent_litres is None:
            pet_res = self.estimate_petroleum_displacement(ethanol_litres_total)
            gasoline_equivalent_litres = pet_res["gasoline_equivalent_litres"]

        return self.ghg_model.calculate(
            nitrogen_fertilizer_kg_ha=self.state["nitrogen_fertilizer_kg_ha"],
            irrigation_mm=self.state["irrigation_mm"],
            sugarcane_yield_t_ha=yield_t_ha,
            ethanol_litres_total=ethanol_litres_total,
            n2o_co2e_total_kg=n2o_co2e_total_kg,
            gasoline_equivalent_litres=gasoline_equivalent_litres,
            field_area_ha=self.state["field_area_ha"]
        )

    def simulate(self) -> dict:
        """
        Execute full Digital Twin simulation pipeline across all agronomic and lifecycle domains.
        """
        yield_val = self.predict_yield()
        eth_res = self.estimate_ethanol(yield_val)
        pet_res = self.estimate_petroleum_displacement(eth_res["ethanol_litres_total"])
        water_res = self.estimate_water(yield_val, eth_res["ethanol_litres_total"])
        n2o_res = self.estimate_nitrogen_impact()
        ghg_res = self.estimate_ghg(
            yield_t_ha=yield_val,
            ethanol_litres_total=eth_res["ethanol_litres_total"],
            n2o_co2e_total_kg=n2o_res["estimated_N2O_CO2e_total_kg"],
            gasoline_equivalent_litres=pet_res["gasoline_equivalent_litres"]
        )

        full_simulation = {
            "field_id": self.field_id,
            "field_area_ha": self.state["field_area_ha"],
            "nitrogen_fertilizer_kg_ha": self.state["nitrogen_fertilizer_kg_ha"],
            "irrigation_mm": self.state["irrigation_mm"],
            "predicted_sugarcane_yield_t_ha": yield_val,
            "ethanol_litres_total": eth_res["ethanol_litres_total"],
            "ethanol_litres_per_ha": eth_res["ethanol_litres_per_ha"],
            "ethanol_energy_MJ": pet_res["ethanol_energy_MJ"],
            "gasoline_equivalent_litres": pet_res["gasoline_equivalent_litres"],
            "potential_petroleum_displacement_litres": pet_res["potential_petroleum_displacement_litres"],
            "irrigation_water_m3": water_res["irrigation_water_m3"],
            "processing_water_m3": water_res["processing_water_m3"],
            "total_water_m3": water_res["total_water_m3"],
            "water_intensity_m3_per_L": water_res["water_intensity_m3_per_L"],
            "estimated_N2O_kg_ha": n2o_res["estimated_N2O_kg_ha"],
            "estimated_N2O_CO2e_total_kg": n2o_res["estimated_N2O_CO2e_total_kg"],
            "total_ethanol_pathway_GHG_kg": ghg_res["total_ethanol_pathway_GHG_kg"],
            "total_ethanol_pathway_GHG_tonnes": ghg_res["total_ethanol_pathway_GHG_tonnes"],
            "petroleum_reference_GHG_kg": ghg_res["petroleum_reference_GHG_kg"],
            "potential_GHG_reduction_kg": ghg_res["potential_GHG_reduction_kg"],
            "potential_GHG_reduction_tonnes": ghg_res["potential_GHG_reduction_tonnes"],
            "percentage_GHG_reduction": ghg_res["percentage_GHG_reduction"],
            "carbon_intensity_kg_co2e_per_L": ghg_res["carbon_intensity_kg_co2e_per_L"]
        }

        self.simulation_results = full_simulation
        return full_simulation

if __name__ == "__main__":
    twin = DigitalTwin()
    sim = twin.simulate()
    print("Digital Twin Full Simulation Results:")
    for k, v in sim.items():
        print(f"  {k}: {v}")
