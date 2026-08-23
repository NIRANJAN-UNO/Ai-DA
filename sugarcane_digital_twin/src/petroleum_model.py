"""
src/petroleum_model.py

Petroleum Displacement Model
============================

Calculates energy-equivalent displacement potential of bioethanol relative to conventional 
gasoline based on Lower Heating Values (LHV).

Note: Represents energy-equivalent displacement potential, not necessarily actual 1:1 market fuel substitution.
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.config import ETHANOL_LHV_MJ_L, GASOLINE_LHV_MJ_L

class PetroleumDisplacementModel:
    """
    Petroleum displacement calculation engine.
    """
    def __init__(
        self,
        ethanol_lhv_mj_l: float = ETHANOL_LHV_MJ_L,
        gasoline_lhv_mj_l: float = GASOLINE_LHV_MJ_L
    ):
        self.ethanol_lhv = ethanol_lhv_mj_l
        self.gasoline_lhv = gasoline_lhv_mj_l

    def calculate(self, ethanol_litres_total: float) -> dict:
        """
        Calculate energy content and gasoline-equivalent petroleum displacement.
        """
        # 1. Total energy output in bioethanol (MJ)
        ethanol_energy_MJ = ethanol_litres_total * self.ethanol_lhv

        # 2. Gasoline volume required to deliver equivalent lower heating value energy (Litres)
        gasoline_equivalent_litres = ethanol_energy_MJ / self.gasoline_lhv

        # 3. Potential petroleum displacement (Liters of gasoline displaced)
        potential_petroleum_displacement = gasoline_equivalent_litres

        return {
            "ethanol_litres_total": round(ethanol_litres_total, 2),
            "ethanol_energy_MJ": round(ethanol_energy_MJ, 2),
            "gasoline_equivalent_litres": round(gasoline_equivalent_litres, 2),
            "potential_petroleum_displacement_litres": round(potential_petroleum_displacement, 2),
            "energy_substitution_ratio": round(self.ethanol_lhv / self.gasoline_lhv, 4)
        }

if __name__ == "__main__":
    model = PetroleumDisplacementModel()
    res = model.calculate(ethanol_litres_total=600000.0)
    print("Petroleum Displacement Calculation Example:")
    for k, v in res.items():
        print(f"  {k}: {v}")
