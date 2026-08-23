"""
src/generate_diagrams.py

Research Architecture & Dataflow Diagram Generator
==================================================

Generates high-resolution publication-grade visual diagrams for the Digital Twin architecture
and multi-objective dataflow pipeline.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).resolve().parent.parent))
from src.config import FIGURES_DIR

def generate_architecture_diagram():
    """
    Generate System Architecture Diagram (Requirement 18).
    Layered layout: Physical Field -> Data Sources -> Data Processing -> Digital Twin -> 
    Yield ML Model -> Biochemical/Environmental Models -> Multi-Objective Optimizer -> 
    Pareto Solutions -> Decision Support Dashboard.
    """
    fig, ax = plt.subplots(figsize=(14, 10), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Color palette
    c_real = "#e6f2ff"      # Light Blue (Real World / Sensors)
    c_proc = "#fff2e6"      # Light Orange (Data Processing)
    c_twin = "#e6ffe6"      # Light Green (Digital Twin & ML)
    c_env = "#f3e6ff"       # Light Purple (Environmental Models)
    c_opt = "#ffffe6"       # Light Yellow (Optimization)
    c_dash = "#ffe6e6"      # Light Red (Dashboard / UI)
    border_color = "#333333"

    # Layer 1: Physical Field & Inputs (Y: 84 - 96)
    rect1 = patches.FancyBboxPatch((5, 84), 90, 12, boxstyle="round,pad=0.3", facecolor=c_real, edgecolor=border_color, linewidth=1.5)
    ax.add_patch(rect1)
    ax.text(50, 93, "LAYER 1: PHYSICAL SUGARCANE FIELD & SENSING DATA SOURCES", fontsize=11, fontweight='bold', ha='center', va='center')
    
    inputs = ["Soil Sensors (pH, N, P, K, Moisture)", "Weather Stations (Temp, Rain, Humidity)", "Crop & Variety Metadata", "Management (N fert, Irrigation)", "Satellite Remote Sensing (NDVI)"]
    for i, inp in enumerate(inputs):
        x = 10 + i * 16.5
        box = patches.FancyBboxPatch((x, 85.5), 15, 6, boxstyle="round,pad=0.2", facecolor="white", edgecolor="#4a90e2", linewidth=1)
        ax.add_patch(box)
        ax.text(x + 7.5, 88.5, inp.replace(" ", "\n"), fontsize=8, ha='center', va='center', fontweight='medium')

    # Arrow 1 -> 2
    ax.annotate("", xy=(50, 78), xytext=(50, 84), arrowprops=dict(arrowstyle="->", lw=2, color="#333333"))

    # Layer 2: Data Preprocessing & Validation (Y: 67 - 78)
    rect2 = patches.FancyBboxPatch((15, 68), 70, 10, boxstyle="round,pad=0.3", facecolor=c_proc, edgecolor=border_color, linewidth=1.5)
    ax.add_patch(rect2)
    ax.text(50, 75, "LAYER 2: DATA PROCESSING & FEATURE ENGINEERING", fontsize=10, fontweight='bold', ha='center', va='center')
    
    sub_proc = ["Data Ingestion & Cleaning", "Feature Matrix Standardization", "Dataset Storage (sugarcane_dataset.csv)"]
    for i, sp in enumerate(sub_proc):
        x = 20 + i * 21
        box = patches.FancyBboxPatch((x, 69.5), 18, 4.5, boxstyle="round,pad=0.2", facecolor="white", edgecolor="#e67e22", linewidth=1)
        ax.add_patch(box)
        ax.text(x + 9, 71.75, sp.replace(" ", "\n"), fontsize=8, ha='center', va='center')

    # Arrow 2 -> 3
    ax.annotate("", xy=(50, 62), xytext=(50, 68), arrowprops=dict(arrowstyle="->", lw=2, color="#333333"))

    # Layer 3: Digital Twin & Yield ML Model (Y: 48 - 62)
    rect3 = patches.FancyBboxPatch((5, 48), 90, 14, boxstyle="round,pad=0.3", facecolor=c_twin, edgecolor=border_color, linewidth=1.5)
    ax.add_patch(rect3)
    ax.text(50, 59, "LAYER 3: DIGITAL TWIN CORE & MACHINE LEARNING YIELD MODEL", fontsize=11, fontweight='bold', ha='center', va='center')

    twin_boxes = [
        ("DigitalTwin Class\n(Virtual Agronomic State)", 10, 22),
        ("ML Yield Model\n(Gradient Boosting / XGBoost)", 39, 22),
        ("Predicted Yield Output\n(sugarcane_yield_t_ha)", 68, 22)
    ]
    for text, x, w in twin_boxes:
        box = patches.FancyBboxPatch((x, 49.5), w, 7.5, boxstyle="round,pad=0.2", facecolor="white", edgecolor="#27ae60", linewidth=1.2)
        ax.add_patch(box)
        ax.text(x + w/2, 53.25, text, fontsize=8.5, ha='center', va='center', fontweight='bold')

    ax.annotate("", xy=(39, 53.25), xytext=(32, 53.25), arrowprops=dict(arrowstyle="->", lw=1.5, color="#27ae60"))
    ax.annotate("", xy=(68, 53.25), xytext=(61, 53.25), arrowprops=dict(arrowstyle="->", lw=1.5, color="#27ae60"))

    # Arrow 3 -> 4
    ax.annotate("", xy=(50, 42), xytext=(50, 48), arrowprops=dict(arrowstyle="->", lw=2, color="#333333"))

    # Layer 4: Bioethanol & Environmental Lifecycle Models (Y: 27 - 42)
    rect4 = patches.FancyBboxPatch((5, 27), 90, 15, boxstyle="round,pad=0.3", facecolor=c_env, edgecolor=border_color, linewidth=1.5)
    ax.add_patch(rect4)
    ax.text(50, 39.5, "LAYER 4: BIOETHANOL & LIFECYCLE ENVIRONMENTAL IMPACT MODELS", fontsize=11, fontweight='bold', ha='center', va='center')

    env_models = [
        ("Ethanol Production Model\n(Juice -> Fermentation)", 8, 20),
        ("Petroleum Displacement\n(LHV Energy Equivalent)", 30, 20),
        ("Water Consumption Model\n(Agri Withdrawal + Mill)", 52, 20),
        ("Nitrogen & GHG Models\n(Soil N2O + WTW LCA)", 74, 18)
    ]
    for text, x, w in env_models:
        box = patches.FancyBboxPatch((x, 28.5), w, 8.5, boxstyle="round,pad=0.2", facecolor="white", edgecolor="#8e44ad", linewidth=1)
        ax.add_patch(box)
        ax.text(x + w/2, 32.75, text, fontsize=8, ha='center', va='center', fontweight='medium')

    # Arrow 4 -> 5
    ax.annotate("", xy=(30, 21), xytext=(30, 27), arrowprops=dict(arrowstyle="->", lw=2, color="#333333"))
    ax.annotate("", xy=(70, 21), xytext=(70, 27), arrowprops=dict(arrowstyle="->", lw=2, color="#333333"))

    # Layer 5: Optimization & Decision Dashboard (Y: 4 - 21)
    rect5 = patches.FancyBboxPatch((5, 4), 42, 17, boxstyle="round,pad=0.3", facecolor=c_opt, edgecolor=border_color, linewidth=1.5)
    ax.add_patch(rect5)
    ax.text(26, 18.5, "LAYER 5: MULTI-OBJECTIVE OPTIMIZER", fontsize=10, fontweight='bold', ha='center', va='center')
    ax.text(26, 11, "NSGA-II Algorithm (pymoo)\n5 Objectives: Max Ethanol/Fuel,\nMin Water, N, GHG\nConstraint: Production >= 95%", fontsize=8.5, ha='center', va='center')

    ax.annotate("", xy=(52, 12.5), xytext=(47, 12.5), arrowprops=dict(arrowstyle="->", lw=2, color="#333333"))

    rect6 = patches.FancyBboxPatch((52, 4), 43, 17, boxstyle="round,pad=0.3", facecolor=c_dash, edgecolor=border_color, linewidth=1.5)
    ax.add_patch(rect6)
    ax.text(73.5, 18.5, "LAYER 6: STREAMLIT DECISION DASHBOARD", fontsize=10, fontweight='bold', ha='center', va='center')
    ax.text(73.5, 11, "Interactive Field Sliders | What-If Simulator\nPareto Frontier Plotly Visualizer\nRecommended Balanced Strategy\nBaseline vs Optimized KPI Comparison", fontsize=8.5, ha='center', va='center')

    plt.title("Sugarcane Digital Twin System Architecture", fontsize=15, fontweight='bold', pad=15)
    plt.tight_layout()
    output_path = FIGURES_DIR / "architecture_diagram.png"
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Architecture diagram saved to {output_path}")

def generate_dataflow_diagram():
    """
    Generate Detailed Dataflow Diagram (Requirement 19).
    Flow: User/Sensors -> Raw Data -> Validation & Preprocessing -> Feature Matrix ->
    Yield Model -> Ethanol Model -> Water/Nitrogen/GHG Models -> Optimization Engine ->
    Pareto Strategies -> Dashboard -> User Decision.
    """
    fig, ax = plt.subplots(figsize=(14, 8), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    c_node = "#ffffff"
    c_datastore = "#e1f5fe"
    c_process = "#fff9c4"
    border = "#263238"

    nodes = [
        ("1. User / IoT Sensors / Synthetic Data Generator", 5, 45, 18, 10, "#e8eaf6"),
        ("2. Raw Agricultural Data\n(sugarcane_dataset.csv)", 26, 45, 16, 10, c_datastore),
        ("3. Preprocessing &\nFeature Engineering", 45, 45, 15, 10, c_process),
        ("4. ML Yield Predictor\n(yield_model.pkl)", 63, 45, 14, 10, c_datastore),
        ("5. Predicted Yield (t/ha)", 80, 45, 15, 10, "#e8f5e9"),
    ]

    for label, x, y, w, h, bg in nodes:
        box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3", facecolor=bg, edgecolor=border, linewidth=1.2)
        ax.add_patch(box)
        ax.text(x + w/2, y + h/2, label, fontsize=8.5, ha='center', va='center', fontweight='bold')

    # Top row connections
    ax.annotate("", xy=(26, 50), xytext=(23, 50), arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.annotate("", xy=(45, 50), xytext=(42, 50), arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.annotate("", xy=(63, 50), xytext=(60, 50), arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.annotate("", xy=(80, 50), xytext=(77, 50), arrowprops=dict(arrowstyle="->", lw=1.5))

    # Down arrow from Yield (5) to Multi-Domain Calculations (6)
    ax.annotate("", xy=(87.5, 30), xytext=(87.5, 45), arrowprops=dict(arrowstyle="->", lw=1.5))

    nodes_bottom = [
        ("6. Bioethanol, Water, Nitrogen & Lifecycle GHG Models", 55, 20, 35, 10, c_process),
        ("7. Optimization Engine\n(NSGA-II Multi-Objective)", 32, 20, 18, 10, c_process),
        ("8. Pareto Optimal Strategies\n(optimization_results.csv)", 10, 20, 17, 10, c_datastore),
        ("9. Interactive Streamlit Dashboard\n& Decision Support", 10, 2, 40, 12, "#ffe0b2"),
        ("10. User Decision &\nAgronomic Prescription", 60, 2, 30, 12, "#d1c4e9")
    ]

    for label, x, y, w, h, bg in nodes_bottom:
        box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3", facecolor=bg, edgecolor=border, linewidth=1.2)
        ax.add_patch(box)
        ax.text(x + w/2, y + h/2, label, fontsize=8.5, ha='center', va='center', fontweight='bold')

    # Bottom row connections
    ax.annotate("", xy=(50, 25), xytext=(55, 25), arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.annotate("", xy=(27, 25), xytext=(32, 25), arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.annotate("", xy=(18.5, 14), xytext=(18.5, 20), arrowprops=dict(arrowstyle="->", lw=1.5))
    ax.annotate("", xy=(60, 8), xytext=(50, 8), arrowprops=dict(arrowstyle="->", lw=1.5))

    plt.title("Sugarcane Digital Twin End-to-End Dataflow Diagram", fontsize=15, fontweight='bold', pad=15)
    plt.tight_layout()
    output_path = FIGURES_DIR / "dataflow_diagram.png"
    plt.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close()
    print(f"Dataflow diagram saved to {output_path}")

if __name__ == "__main__":
    generate_architecture_diagram()
    generate_dataflow_diagram()
