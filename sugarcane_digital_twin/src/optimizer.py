"""
src/optimizer.py

Multi-Objective Optimization Engine (NSGA-II)
==============================================

Employs NSGA-II (via pymoo) to solve the multi-objective trade-off problem between:
1. Maximize Ethanol Production
2. Maximize Petroleum Displacement
3. Minimize Water Consumption
4. Minimize Nitrogen Fertilizer Application
5. Minimize Lifecycle GHG Emissions

Subject to a mandatory Production Constraint:
Ethanol Production >= 95% of baseline ethanol production.
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
import sys

from pymoo.core.problem import ElementwiseProblem
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.operators.sampling.rnd import FloatRandomSampling
from pymoo.operators.crossover.sbx import SBX
from pymoo.operators.mutation.pm import PM
from pymoo.optimize import minimize
from pymoo.termination import get_termination

sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.config import RESULTS_DIR, FIGURES_DIR, MIN_ETHANOL_PRODUCTION_THRESHOLD
from src.digital_twin import DigitalTwin

class SugarcaneOptimizationProblem(ElementwiseProblem):
    """
    Pymoo Problem Definition for Sugarcane Agronomic & Environmental Multi-Objective Optimization.
    """
    def __init__(self, baseline_ethanol: float, min_production_threshold: float = MIN_ETHANOL_PRODUCTION_THRESHOLD):
        self.twin = DigitalTwin(field_id="Optimization_Field")
        self.baseline_ethanol = baseline_ethanol
        self.min_ethanol_required = baseline_ethanol * min_production_threshold

        # Decision variables: x[0] = Nitrogen (kg/ha), x[1] = Irrigation (mm)
        # Bounds: Nitrogen [40, 250] kg/ha, Irrigation [20, 220] mm
        super().__init__(
            n_var=2,
            n_obj=5,
            n_ieq_constr=1,
            xl=np.array([40.0, 20.0]),
            xu=np.array([250.0, 220.0])
        )

    def _evaluate(self, x, out, *args, **kwargs):
        n_kg_ha, irr_mm = x[0], x[1]

        # Update Digital Twin management inputs
        self.twin.update_field_state(
            nitrogen_fertilizer_kg_ha=n_kg_ha,
            irrigation_mm=irr_mm
        )

        sim = self.twin.simulate()

        ethanol = sim["ethanol_litres_total"]
        petroleum_disp = sim["potential_petroleum_displacement_litres"]
        water = sim["total_water_m3"]
        nitrogen = n_kg_ha
        ghg = sim["total_ethanol_pathway_GHG_kg"]

        # Pymoo minimizes all objectives
        # 1. Maximize Ethanol -> Minimize -ethanol
        # 2. Maximize Petroleum Displacement -> Minimize -petroleum_disp
        # 3. Minimize Water Consumption -> water
        # 4. Minimize Nitrogen Fertilizer -> nitrogen
        # 5. Minimize Lifecycle GHG Emissions -> ghg
        f1 = -ethanol
        f2 = -petroleum_disp
        f3 = water
        f4 = nitrogen
        f5 = ghg

        out["F"] = [f1, f2, f3, f4, f5]

        # Production Constraint: ethanol >= min_ethanol_required
        # Formulate as g(x) <= 0:  min_ethanol_required - ethanol <= 0
        g1 = self.min_ethanol_required - ethanol
        out["G"] = [g1]


def run_multi_objective_optimization(pop_size: int = 100, n_gen: int = 80):
    """
    Run NSGA-II multi-objective optimization and save results and Pareto plots.
    """
    # 1. Calculate Baseline Digital Twin Simulation
    baseline_twin = DigitalTwin(field_id="Baseline_Field")
    baseline_sim = baseline_twin.simulate()
    baseline_ethanol = baseline_sim["ethanol_litres_total"]

    print(f"Baseline Calculated -> Yield: {baseline_sim['predicted_sugarcane_yield_t_ha']} t/ha | "
          f"Ethanol: {baseline_ethanol:,.0f} L | Water: {baseline_sim['total_water_m3']:,.0f} m3 | "
          f"GHG: {baseline_sim['total_ethanol_pathway_GHG_kg']:,.0f} kg CO2e")

    # 2. Initialize Problem and Algorithm
    problem = SugarcaneOptimizationProblem(baseline_ethanol=baseline_ethanol)
    
    algorithm = NSGA2(
        pop_size=pop_size,
        sampling=FloatRandomSampling(),
        crossover=SBX(prob=0.9, eta=15),
        mutation=PM(eta=20),
        eliminate_duplicates=True
    )

    termination = get_termination("n_gen", n_gen)

    # 3. Execute Optimization
    print("Running NSGA-II Multi-Objective Optimization...")
    res = minimize(
        problem,
        algorithm,
        termination,
        seed=42,
        save_history=False,
        verbose=False
    )

    # 4. Parse Solutions
    X_opt = res.X
    F_opt = res.F
    G_opt = res.G

    results_list = []
    eval_twin = DigitalTwin(field_id="Eval_Field")

    for i in range(len(X_opt)):
        n_val = float(X_opt[i, 0])
        irr_val = float(X_opt[i, 1])

        eval_twin.update_field_state(nitrogen_fertilizer_kg_ha=n_val, irrigation_mm=irr_val)
        sim = eval_twin.simulate()

        is_feasible = bool(G_opt[i, 0] <= 1e-5)

        results_list.append({
            "nitrogen_kg_ha": round(n_val, 2),
            "irrigation_mm": round(irr_val, 2),
            "predicted_yield": sim["predicted_sugarcane_yield_t_ha"],
            "ethanol_litres": sim["ethanol_litres_total"],
            "water_m3": sim["total_water_m3"],
            "N2O_CO2e": sim["estimated_N2O_CO2e_total_kg"],
            "total_GHG": sim["total_ethanol_pathway_GHG_kg"],
            "petroleum_displacement": sim["potential_petroleum_displacement_litres"],
            "feasibility": is_feasible
        })

    opt_df = pd.DataFrame(results_list)
    opt_df.to_csv(RESULTS_DIR / "optimization_results.csv", index=False)

    # 5. Transparent Decision Rule for Recommended Balanced Solution
    feasible_df = opt_df[opt_df["feasibility"] == True].copy()
    if len(feasible_df) == 0:
        feasible_df = opt_df.copy()

    # Calculate normalized environmental index: norm(Water) + norm(GHG) + norm(N)
    water_norm = (feasible_df["water_m3"] - feasible_df["water_m3"].min()) / max(1.0, feasible_df["water_m3"].max() - feasible_df["water_m3"].min())
    ghg_norm = (feasible_df["total_GHG"] - feasible_df["total_GHG"].min()) / max(1.0, feasible_df["total_GHG"].max() - feasible_df["total_GHG"].min())
    n_norm = (feasible_df["nitrogen_kg_ha"] - feasible_df["nitrogen_kg_ha"].min()) / max(1.0, feasible_df["nitrogen_kg_ha"].max() - feasible_df["nitrogen_kg_ha"].min())

    feasible_df["composite_score"] = water_norm + ghg_norm + n_norm
    recommended_row = feasible_df.sort_values(by="composite_score").iloc[0]

    print("\n--- RECOMMENDED BALANCED OPTIMAL STRATEGY ---")
    print(f"Nitrogen: {recommended_row['nitrogen_kg_ha']} kg/ha (vs Baseline {baseline_sim['nitrogen_fertilizer_kg_ha']} kg/ha)")
    print(f"Irrigation: {recommended_row['irrigation_mm']} mm (vs Baseline {baseline_sim['irrigation_mm']} mm)")
    print(f"Predicted Yield: {recommended_row['predicted_yield']} t/ha (vs Baseline {baseline_sim['predicted_sugarcane_yield_t_ha']} t/ha)")
    print(f"Ethanol Output: {recommended_row['ethanol_litres']:,.0f} L (vs Baseline {baseline_sim['ethanol_litres_total']:,.0f} L)")
    print(f"Water Consumption: {recommended_row['water_m3']:,.0f} m3 (vs Baseline {baseline_sim['total_water_m3']:,.0f} m3)")
    print(f"Total GHG: {recommended_row['total_GHG']:,.0f} kg CO2e (vs Baseline {baseline_sim['total_ethanol_pathway_GHG_kg']:,.0f} kg CO2e)")

    # 6. Generate Pareto Frontier Visualizations
    _generate_pareto_plots(opt_df, recommended_row, baseline_sim)

    return opt_df, recommended_row, baseline_sim

def _generate_pareto_plots(opt_df, rec_row, base_sim):
    """
    Generate clean academic Pareto frontier figures.
    """
    sns.set_theme(style="whitegrid")

    # 1. Ethanol vs GHG Pareto Scatter
    plt.figure(figsize=(8, 6))
    plt.scatter(opt_df["total_GHG"] / 1000.0, opt_df["ethanol_litres"] / 1000.0, c=opt_df["water_m3"] / 1000.0, cmap="viridis", alpha=0.8, edgecolors="k", s=60)
    cbar = plt.colorbar()
    cbar.set_label("Water Consumption (1,000 m³)", fontsize=10)

    # Plot baseline and recommended point
    plt.scatter(base_sim["total_ethanol_pathway_GHG_kg"] / 1000.0, base_sim["ethanol_litres_total"] / 1000.0, color="red", marker="^", s=150, label="Baseline Scenario", zorder=5)
    plt.scatter(rec_row["total_GHG"] / 1000.0, rec_row["ethanol_litres"] / 1000.0, color="gold", marker="*", s=250, label="Recommended Optimal", zorder=6, edgecolors="black")

    plt.title("Pareto Frontier: Ethanol Yield vs Lifecycle GHG Emissions", fontsize=12, fontweight='bold')
    plt.xlabel("Lifecycle GHG Emissions (tonnes CO2e)")
    plt.ylabel("Ethanol Production (1,000 Litres)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "pareto_ethanol_vs_ghg.png", dpi=300)
    plt.close()

    # 2. Ethanol vs Water Pareto Scatter
    plt.figure(figsize=(8, 6))
    plt.scatter(opt_df["water_m3"] / 1000.0, opt_df["ethanol_litres"] / 1000.0, c=opt_df["nitrogen_kg_ha"], cmap="plasma", alpha=0.8, edgecolors="k", s=60)
    cbar = plt.colorbar()
    cbar.set_label("Nitrogen Application (kg/ha)", fontsize=10)

    plt.scatter(base_sim["total_water_m3"] / 1000.0, base_sim["ethanol_litres_total"] / 1000.0, color="red", marker="^", s=150, label="Baseline Scenario", zorder=5)
    plt.scatter(rec_row["water_m3"] / 1000.0, rec_row["ethanol_litres"] / 1000.0, color="gold", marker="*", s=250, label="Recommended Optimal", zorder=6, edgecolors="black")

    plt.title("Pareto Frontier: Ethanol Yield vs Total Water Consumption", fontsize=12, fontweight='bold')
    plt.xlabel("Total Water Consumption (1,000 m³)")
    plt.ylabel("Ethanol Production (1,000 Litres)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "pareto_ethanol_vs_water.png", dpi=300)
    plt.close()

    # 3. Water vs GHG Trade-off
    plt.figure(figsize=(8, 6))
    plt.scatter(opt_df["water_m3"] / 1000.0, opt_df["total_GHG"] / 1000.0, c=opt_df["predicted_yield"], cmap="crest", alpha=0.8, edgecolors="k", s=60)
    cbar = plt.colorbar()
    cbar.set_label("Sugarcane Yield (t/ha)", fontsize=10)

    plt.scatter(base_sim["total_water_m3"] / 1000.0, base_sim["total_ethanol_pathway_GHG_kg"] / 1000.0, color="red", marker="^", s=150, label="Baseline", zorder=5)
    plt.scatter(rec_row["water_m3"] / 1000.0, rec_row["total_GHG"] / 1000.0, color="gold", marker="*", s=250, label="Recommended Optimal", zorder=6, edgecolors="black")

    plt.title("Environmental Trade-off: Water Consumption vs Lifecycle GHG", fontsize=12, fontweight='bold')
    plt.xlabel("Total Water Consumption (1,000 m³)")
    plt.ylabel("Lifecycle GHG Emissions (tonnes CO2e)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "water_vs_ghg.png", dpi=300)
    plt.close()

    # 4. Nitrogen vs Yield & Nitrogen vs GHG
    fig, ax = plt.subplots(1, 2, figsize=(14, 5))
    sns.scatterplot(data=opt_df, x="nitrogen_kg_ha", y="predicted_yield", ax=ax[0], color="#1f77b4", s=50)
    ax[0].set_title("Nitrogen Fertilizer vs Sugarcane Yield", fontsize=12, fontweight='bold')
    ax[0].set_xlabel("Nitrogen Fertilizer (kg/ha)")
    ax[0].set_ylabel("Predicted Yield (t/ha)")

    sns.scatterplot(data=opt_df, x="nitrogen_kg_ha", y="N2O_CO2e", ax=ax[1], color="#d62728", s=50)
    ax[1].set_title("Nitrogen Fertilizer vs Soil N2O Emissions", fontsize=12, fontweight='bold')
    ax[1].set_xlabel("Nitrogen Fertilizer (kg/ha)")
    ax[1].set_ylabel("N2O CO2e Emissions (kg)")

    plt.tight_layout()
    plt.savefig(FIGURES_DIR / "nitrogen_yield_ghg.png", dpi=300)
    plt.close()

if __name__ == "__main__":
    run_multi_objective_optimization()
