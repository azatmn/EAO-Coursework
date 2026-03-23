# -*- coding: utf-8 -*-
"""
Построение всех графиков из статьи EAO для классических 23 бенчмарк-функций.
- Fig. 6:  Sensitivity analysis heatmaps (F1-F12)
- Fig. 7:  Search history, trajectory, average fitness (F1, F4, F6, F10, F11, F13, F18)
- Fig. 11: Convergence curves Full Range + Zoom (F1-F4, F9-F11, F14)
- Fig. 13: Exploration and Exploitation analysis (F14, F15, F18)
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib
from mpl_toolkits.mplot3d import Axes3D
import os
import time

from get_f import Get_F

matplotlib.rcParams['font.size'] = 10
matplotlib.rcParams['figure.dpi'] = 150
matplotlib.rcParams['axes.grid'] = True
matplotlib.rcParams['grid.alpha'] = 0.3

PLOTS_DIR = 'plots_paper'
os.makedirs(PLOTS_DIR, exist_ok=True)


# =============================================================================
# Модифицированный EAO с записью истории
# =============================================================================
def EAO_with_history(EnzymeCount, MaxIter, LB, UB, ActiveSiteDimension, EvaluateCatalysis, EC=0.1):
    """
    EAO optimizer that also records:
    - search_history: all substrate positions at each iteration (for scatter)
    - first_trajectory: position of first substrate at each iteration
    - avg_fitness: average fitness of population at each iteration
    - exploration_pct / exploitation_pct: exploration/exploitation percentages
    """
    LB = np.array(LB, dtype=float)
    UB = np.array(UB, dtype=float)

    SubstratePool = LB + (UB - LB) * np.random.rand(EnzymeCount, ActiveSiteDimension)
    ReactionRate = np.array([EvaluateCatalysis(SubstratePool[i, :]) for i in range(EnzymeCount)])

    OptimalCatalysis = np.min(ReactionRate)
    idx = np.argmin(ReactionRate)
    BestSubstrate = SubstratePool[idx, :].copy()

    conv_curve = np.zeros(MaxIter)

    # History storage
    search_history_x1 = []
    search_history_x2 = []
    first_trajectory = np.zeros((MaxIter, ActiveSiteDimension))
    avg_fitness = np.zeros(MaxIter)
    exploration_pct = np.zeros(MaxIter)
    exploitation_pct = np.zeros(MaxIter)

    search_range = UB - LB
    search_range_norm = np.where(search_range > 0, search_range, 1.0)

    for t in range(MaxIter):
        AF = np.sqrt((t + 1) / MaxIter)

        # Record search history (x1, x2 of all agents)
        if ActiveSiteDimension >= 2:
            search_history_x1.extend(SubstratePool[:, 0].tolist())
            search_history_x2.extend(SubstratePool[:, 1].tolist())
        else:
            search_history_x1.extend(SubstratePool[:, 0].tolist())
            search_history_x2.extend(np.zeros(EnzymeCount).tolist())

        # Record first substrate trajectory
        first_trajectory[t, :] = SubstratePool[0, :].copy()

        # Record average fitness
        avg_fitness[t] = np.mean(ReactionRate)

        # Calculate exploration/exploitation percentage
        # Based on normalized mean distance of all agents from best solution
        distances = np.sqrt(np.sum(((SubstratePool - BestSubstrate) / search_range_norm) ** 2, axis=1))
        mean_dist = np.mean(distances)
        # Exploration percentage: higher when agents are spread out
        max_possible_dist = np.sqrt(ActiveSiteDimension)
        exp_pct = min(100.0, (mean_dist / max_possible_dist) * 100.0)
        exploration_pct[t] = exp_pct
        exploitation_pct[t] = 100.0 - exp_pct

        for i in range(EnzymeCount):
            FirstSubstratePosition = (BestSubstrate - SubstratePool[i, :]) + \
                                     np.random.rand(ActiveSiteDimension) * \
                                     np.sin(AF * SubstratePool[i, :])
            FirstSubstratePosition = np.minimum(FirstSubstratePosition, UB)
            FirstSubstratePosition = np.maximum(FirstSubstratePosition, LB)
            FirstEvaluation = EvaluateCatalysis(FirstSubstratePosition)

            while True:
                rand_idx = np.random.choice(EnzymeCount, 2, replace=False)
                if i not in rand_idx:
                    break
            S1 = SubstratePool[rand_idx[0], :]
            S2 = SubstratePool[rand_idx[1], :]

            scA1 = EC + (1 - EC) * np.random.rand(ActiveSiteDimension)
            exA = (EC + (1 - EC) * np.random.rand(ActiveSiteDimension)) * AF
            CandidateA = SubstratePool[i, :] + scA1 * (S1 - S2) + exA * (BestSubstrate - SubstratePool[i, :])
            CandidateA = np.minimum(CandidateA, UB)
            CandidateA = np.maximum(CandidateA, LB)
            CandidateAFitness = EvaluateCatalysis(CandidateA)

            scB1 = EC + (1 - EC) * np.random.rand()
            exB = (EC + (1 - EC) * np.random.rand()) * AF
            CandidateB = SubstratePool[i, :] + scB1 * (S1 - S2) + exB * (BestSubstrate - SubstratePool[i, :])
            CandidateB = np.minimum(CandidateB, UB)
            CandidateB = np.maximum(CandidateB, LB)
            CandidateBFitness = EvaluateCatalysis(CandidateB)

            if CandidateAFitness < CandidateBFitness:
                SecondSubstratePosition = CandidateA
                SecondEvaluation = CandidateAFitness
            else:
                SecondSubstratePosition = CandidateB
                SecondEvaluation = CandidateBFitness

            if FirstEvaluation < SecondEvaluation:
                UpdatedPosition = FirstSubstratePosition
                UpdatedFitness = FirstEvaluation
            else:
                UpdatedPosition = SecondSubstratePosition
                UpdatedFitness = SecondEvaluation

            if UpdatedFitness < ReactionRate[i]:
                SubstratePool[i, :] = UpdatedPosition
                ReactionRate[i] = UpdatedFitness
                if UpdatedFitness < OptimalCatalysis:
                    OptimalCatalysis = UpdatedFitness
                    BestSubstrate = UpdatedPosition.copy()

        conv_curve[t] = OptimalCatalysis

    history = {
        'search_x1': np.array(search_history_x1),
        'search_x2': np.array(search_history_x2),
        'first_trajectory': first_trajectory,
        'avg_fitness': avg_fitness,
        'conv_curve': conv_curve,
        'exploration_pct': exploration_pct,
        'exploitation_pct': exploitation_pct,
        'best_position': BestSubstrate,
    }

    return OptimalCatalysis, BestSubstrate, conv_curve, history


# =============================================================================
# Fig. 6: Sensitivity Analysis Heatmaps (F1-F12)
# =============================================================================
def plot_sensitivity_analysis():
    """
    Sensitivity analysis: vary EC parameter and Number of Substrates.
    Heatmap of mean best fitness for each combination.
    EC values: [0.1, 0.3, 0.5, 0.7, 0.9]
    Substrate counts: [10, 20, 30, 40, 50]
    """
    print("=" * 60)
    print("Fig. 6: Sensitivity Analysis (this takes a while...)")
    print("=" * 60)

    ec_values = [0.1, 0.3, 0.5, 0.7, 0.9]
    substrate_counts = [10, 20, 30, 40, 50]
    max_iter = 200
    num_runs = 3  # reduced for speed
    functions = [f'F{i}' for i in range(1, 13)]

    fig, axes = plt.subplots(4, 3, figsize=(16, 20))
    fig.suptitle('Fig. 6: Sensitivity Analysis of EAO Parameters (F1–F12)',
                 fontsize=16, fontweight='bold', y=0.98)

    for f_idx, f_name in enumerate(functions):
        row, col = divmod(f_idx, 3)
        ax = axes[row, col]

        lb, ub, dim, fobj = Get_F(f_name)
        print(f"  {f_name}...", end=" ", flush=True)

        heatmap_data = np.zeros((len(substrate_counts), len(ec_values)))

        for si, n_sub in enumerate(substrate_counts):
            for ei, ec_val in enumerate(ec_values):
                vals = []
                for _ in range(num_runs):
                    opt_val, _, _, _ = EAO_with_history(
                        n_sub, max_iter, lb, ub, dim, fobj, EC=ec_val
                    )
                    vals.append(opt_val)
                heatmap_data[si, ei] = np.mean(vals)

        im = ax.imshow(heatmap_data, cmap='YlGnBu', aspect='auto')

        # Annotate cells
        for si in range(len(substrate_counts)):
            for ei in range(len(ec_values)):
                val = heatmap_data[si, ei]
                if abs(val) < 1e-2:
                    text = f"{val:.0e}" if val != 0 else "0"
                elif abs(val) > 1000:
                    text = f"{val:.0f}"
                else:
                    text = f"{val:.2f}" if abs(val) >= 0.01 else f"{val:.2e}"
                # Choose text color based on background
                color = 'white' if heatmap_data[si, ei] > (heatmap_data.max() + heatmap_data.min()) / 2 else 'black'
                ax.text(ei, si, text, ha='center', va='center', fontsize=7, color=color)

        ax.set_xticks(range(len(ec_values)))
        ax.set_xticklabels(ec_values)
        ax.set_yticks(range(len(substrate_counts)))
        ax.set_yticklabels(substrate_counts)
        ax.set_xlabel('EC Parameter')
        ax.set_ylabel('Number of Substrates')
        ax.set_title(f_name, fontsize=12, fontweight='bold')

        print("done")

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    plt.savefig(os.path.join(PLOTS_DIR, 'fig6_sensitivity_analysis.png'),
                bbox_inches='tight', dpi=150)
    plt.close()
    print("  Saved: fig6_sensitivity_analysis.png\n")


# =============================================================================
# Fig. 7: Search History, Trajectory, Average Fitness
# =============================================================================
def plot_search_history_trajectory():
    """
    4 columns for selected functions:
    1) Parameter space (3D surface)
    2) Search history (2D scatter of x1, x2)
    3) Trajectory of 1st Substrate (x1 over iterations)
    4) Average fitness over iterations
    Functions: F1, F4, F6, F10, F11, F13, F18
    """
    print("=" * 60)
    print("Fig. 7: Search History, Trajectory, Average Fitness")
    print("=" * 60)

    selected_funcs = ['F1', 'F4', 'F6', 'F10', 'F11', 'F13', 'F18']
    n_funcs = len(selected_funcs)
    enzyme_count = 30
    max_iter = 100  # as in paper's Fig. 7

    fig = plt.figure(figsize=(20, 4 * n_funcs))

    for f_idx, f_name in enumerate(selected_funcs):
        lb, ub, dim, fobj = Get_F(f_name)
        print(f"  {f_name}...", end=" ", flush=True)

        # Run EAO with history
        _, best_pos, _, history = EAO_with_history(
            enzyme_count, max_iter, lb, ub, dim, fobj
        )

        # --- Column 1: Parameter space (3D surface) ---
        ax1 = fig.add_subplot(n_funcs, 4, f_idx * 4 + 1, projection='3d')
        lb_scalar = lb if np.isscalar(lb) else lb[0]
        ub_scalar = ub if np.isscalar(ub) else ub[0]
        x_range = np.linspace(lb_scalar, ub_scalar, 80)
        y_range = np.linspace(lb_scalar, ub_scalar, 80)
        X, Y = np.meshgrid(x_range, y_range)
        Z = np.zeros_like(X)
        for i in range(X.shape[0]):
            for j in range(X.shape[1]):
                point = np.zeros(dim)
                point[0] = X[i, j]
                point[1] = Y[i, j]
                Z[i, j] = fobj(point)

        ax1.plot_surface(X, Y, Z, cmap='viridis', alpha=0.7, edgecolor='none')
        ax1.contour(X, Y, Z, zdir='z', offset=Z.min(), cmap='viridis', alpha=0.5)
        ax1.set_xlabel('$x_1$')
        ax1.set_ylabel('$x_2$')
        ax1.set_zlabel('$f(x)$')
        ax1.set_title(f'Parameter space', fontsize=9)
        if f_idx == 0:
            ax1.text2D(0.5, 1.15, f_name, transform=ax1.transAxes,
                       fontsize=12, fontweight='bold', ha='center')

        # --- Column 2: Search history (scatter x1 vs x2) ---
        ax2 = fig.add_subplot(n_funcs, 4, f_idx * 4 + 2)
        ax2.scatter(history['search_x1'], history['search_x2'],
                    s=1, c='black', alpha=0.3)
        # Mark best solution
        ax2.scatter(best_pos[0], best_pos[1] if dim >= 2 else 0,
                    s=80, c='red', marker='*', zorder=5, label='Best Solution')
        ax2.set_xlabel('$x_1$')
        ax2.set_ylabel('$x_2$')
        ax2.set_title('Search history (x1 and x2 only)', fontsize=9)
        ax2.legend(fontsize=7, loc='upper right')

        # --- Column 3: Trajectory of 1st substrate ---
        ax3 = fig.add_subplot(n_funcs, 4, f_idx * 4 + 3)
        iterations = np.arange(1, max_iter + 1)
        ax3.plot(iterations, history['first_trajectory'][:, 0],
                 'b-', linewidth=1.0)
        ax3.set_xlabel('Iteration#')
        ax3.set_ylabel('Position $x_1$')
        ax3.set_title('Trajectory of 1st Substrate', fontsize=9)

        # --- Column 4: Average fitness ---
        ax4 = fig.add_subplot(n_funcs, 4, f_idx * 4 + 4)
        ax4.plot(iterations, history['avg_fitness'], 'g-', linewidth=1.5,
                 label='Average Fitness')
        ax4.set_xlabel('Iteration#')
        ax4.set_ylabel('Average $f$')
        ax4.set_title('Average fitness', fontsize=9)
        ax4.legend(fontsize=7)

        # Add function name label on left
        fig.text(0.01, 1.0 - (f_idx + 0.5) / n_funcs, f_name,
                 fontsize=13, fontweight='bold', va='center', rotation=90)

        print("done")

    fig.suptitle('Fig. 7: Search History, Trajectory, and Average Fitness of EAO\n'
                 '(F1, F4, F6, F10, F11, F13, F18 from Classical 23 Functions)',
                 fontsize=14, fontweight='bold', y=1.01)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, 'fig7_search_history_trajectory.png'),
                bbox_inches='tight', dpi=150)
    plt.close()
    print("  Saved: fig7_search_history_trajectory.png\n")


# =============================================================================
# Fig. 11: Convergence Curves (Full Range + Zoom Around Optimum)
# =============================================================================
def plot_convergence_full_zoom():
    """
    Convergence curves with Full Range and Zoom Around Optimum.
    Functions: F1-F4, F9-F11, F14
    Only EAO (since we don't have other optimizers' data).
    """
    print("=" * 60)
    print("Fig. 11: Convergence Curves (Full Range + Zoom)")
    print("=" * 60)

    selected_funcs = ['F1', 'F2', 'F3', 'F4', 'F9', 'F10', 'F11', 'F14']
    enzyme_count = 30
    max_iter = 500
    num_runs = 5

    n_funcs = len(selected_funcs)
    fig, axes = plt.subplots(n_funcs, 2, figsize=(14, 4 * n_funcs))

    colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2']

    for f_idx, f_name in enumerate(selected_funcs):
        lb, ub, dim, fobj = Get_F(f_name)
        print(f"  {f_name}...", end=" ", flush=True)

        all_curves = np.zeros((num_runs, max_iter))
        for run in range(num_runs):
            _, _, conv, _ = EAO_with_history(enzyme_count, max_iter, lb, ub, dim, fobj)
            all_curves[run, :] = conv

        mean_curve = np.mean(all_curves, axis=0)
        iterations = np.arange(1, max_iter + 1)

        # Full Range
        ax_full = axes[f_idx, 0]
        ax_full.plot(iterations, mean_curve, color=colors[0], linewidth=1.5, label='EAO')
        ax_full.set_title(f'{f_name} - Full Range', fontsize=11, fontweight='bold')
        ax_full.set_xlabel('Iterations')
        ax_full.set_ylabel('Fitness')
        ax_full.legend(fontsize=8)
        ax_full.grid(True, alpha=0.3)

        # Zoom Around Optimum (last 70% of iterations)
        ax_zoom = axes[f_idx, 1]
        zoom_start = int(max_iter * 0.3)
        ax_zoom.plot(iterations[zoom_start:], mean_curve[zoom_start:],
                     color=colors[0], linewidth=1.5, label='EAO')
        ax_zoom.set_title(f'{f_name} - Zoom Around Optimum', fontsize=11, fontweight='bold')
        ax_zoom.set_xlabel('Iterations')
        ax_zoom.set_ylabel('Fitness')
        ax_zoom.legend(fontsize=8)
        ax_zoom.grid(True, alpha=0.3)

        print("done")

    fig.suptitle('Fig. 11: Convergence Curve Analysis over Classical Benchmark Functions\n'
                 '(F1–F4, F9–F11, F14)',
                 fontsize=14, fontweight='bold', y=1.01)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, 'fig11_convergence_full_zoom.png'),
                bbox_inches='tight', dpi=150)
    plt.close()
    print("  Saved: fig11_convergence_full_zoom.png\n")


# =============================================================================
# Fig. 13: Exploration and Exploitation Analysis
# =============================================================================
def plot_exploration_exploitation():
    """
    Exploration and Exploitation percentages over iterations.
    Functions: F14, F15, F18
    """
    print("=" * 60)
    print("Fig. 13: Exploration and Exploitation Analysis")
    print("=" * 60)

    selected_funcs = ['F14', 'F15', 'F18']
    enzyme_count = 30
    max_iter = 100
    num_runs = 5

    fig, axes = plt.subplots(1, 3, figsize=(18, 5))

    for f_idx, f_name in enumerate(selected_funcs):
        lb, ub, dim, fobj = Get_F(f_name)
        print(f"  {f_name}...", end=" ", flush=True)

        all_exploration = np.zeros((num_runs, max_iter))
        all_exploitation = np.zeros((num_runs, max_iter))

        for run in range(num_runs):
            _, _, _, history = EAO_with_history(
                enzyme_count, max_iter, lb, ub, dim, fobj
            )
            all_exploration[run, :] = history['exploration_pct']
            all_exploitation[run, :] = history['exploitation_pct']

        mean_exploration = np.mean(all_exploration, axis=0)
        mean_exploitation = np.mean(all_exploitation, axis=0)

        ax = axes[f_idx]
        iterations = np.arange(1, max_iter + 1)
        ax.plot(iterations, mean_exploration, 'b-', linewidth=2, label='Exploration')
        ax.plot(iterations, mean_exploitation, 'r-', linewidth=2, label='Exploitation')
        ax.set_xlabel('Iteration')
        ax.set_ylabel('Percentage')
        ax.set_title(f'Exploration and Exploitation {f_name}', fontsize=12, fontweight='bold')
        ax.legend(fontsize=10)
        ax.set_ylim(0, 100)
        ax.grid(True, alpha=0.3)

        print("done")

    fig.suptitle('Fig. 13: Exploration and Exploitation Analysis\n'
                 '(F14, F15, F18 from Classical 23 Functions)',
                 fontsize=14, fontweight='bold', y=1.05)
    plt.tight_layout()
    plt.savefig(os.path.join(PLOTS_DIR, 'fig13_exploration_exploitation.png'),
                bbox_inches='tight', dpi=150)
    plt.close()
    print("  Saved: fig13_exploration_exploitation.png\n")


# =============================================================================
# Main
# =============================================================================
if __name__ == "__main__":
    start = time.time()

    print("\n" + "=" * 60)
    print("Building all paper figures for EAO")
    print("=" * 60 + "\n")

    plot_sensitivity_analysis()
    plot_search_history_trajectory()
    plot_convergence_full_zoom()
    plot_exploration_exploitation()

    elapsed = time.time() - start
    print(f"\nAll figures saved to '{PLOTS_DIR}/'")
    print(f"Total time: {elapsed:.1f}s")
