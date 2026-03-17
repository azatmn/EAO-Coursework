# -*- coding: utf-8 -*-
"""
Курсовая работа: построение графиков по результатам EAO
- Графики сходимости (convergence curves)
- Box-plot диаграммы (индивидуальные)
- Итоговая таблица + сравнительная таблица с результатами статьи
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib
import os

matplotlib.rcParams['font.size'] = 11
matplotlib.rcParams['figure.dpi'] = 150

RESULTS_DIR = 'results'
PLOTS_DIR = 'plots'
os.makedirs(PLOTS_DIR, exist_ok=True)

FUNCTIONS = [f'F{i}' for i in range(1, 24)]

# Функции с отрицательным оптимумом (для корректного отображения графиков)
NEGATIVE_FUNCS = {'F8', 'F16', 'F19', 'F20', 'F21', 'F22', 'F23'}

# Размерности из get_f.py
DIMENSIONS = {
    'F1': 30, 'F2': 30, 'F3': 30, 'F4': 30, 'F5': 30, 'F6': 30, 'F7': 30,
    'F8': 30, 'F9': 30, 'F10': 30, 'F11': 30, 'F12': 30, 'F13': 30,
    'F14': 2, 'F15': 4, 'F16': 2, 'F17': 2, 'F18': 2,
    'F19': 3, 'F20': 6, 'F21': 4, 'F22': 4, 'F23': 4
}

# Известные оптимальные значения
KNOWN_OPTIMA = {
    'F1': 0, 'F2': 0, 'F3': 0, 'F4': 0, 'F5': 0, 'F6': 0, 'F7': 0,
    'F8': -12569.5, 'F9': 0, 'F10': 0, 'F11': 0, 'F12': 0, 'F13': 0,
    'F14': 0.998, 'F15': 0.0003075, 'F16': -1.0316, 'F17': 0.398,
    'F18': 3.0, 'F19': -3.86, 'F20': -3.32,
    'F21': -10.1532, 'F22': -10.4029, 'F23': -10.5363
}

# Результаты из статьи (Table 4) — EAO столбец
PAPER_RESULTS = {
    'F1':  {'mean': 0.000e+00, 'std': 0.000e+00},
    'F2':  {'mean': 0.000e+00, 'std': 0.000e+00},
    'F3':  {'mean': 0.000e+00, 'std': 0.000e+00},
    'F4':  {'mean': 0.000e+00, 'std': 0.000e+00},
    'F5':  {'mean': 2.594e-07, 'std': 3.399e-04},
    'F6':  {'mean': 1.077e-06, 'std': 4.638e-04},
    'F7':  {'mean': 1.344e-74, 'std': 3.140e-74},
    'F8':  {'mean': -1.043e+04, 'std': 1.462e+03},
    'F9':  {'mean': 0.000e+00, 'std': 0.000e+00},
    'F10': {'mean': 4.441e-16, 'std': 0.000e+00},
    'F11': {'mean': 0.000e+00, 'std': 0.000e+00},
    'F12': {'mean': 2.994e-09, 'std': 1.227e-08},
    'F13': {'mean': 1.831e-03, 'std': 4.165e-03},
    'F14': {'mean': 9.980e-01, 'std': 3.002e-16},
    'F15': {'mean': 3.075e-04, 'std': 7.771e-04},
    'F16': {'mean': -1.032e+00, 'std': 2.278e-16},
    'F17': {'mean': 3.979e-01, 'std': 0.000e+00},
    'F18': {'mean': 3.000e+00, 'std': 7.160e-06},
    'F19': {'mean': -3.863e+00, 'std': 3.714e-10},
    'F20': {'mean': -3.257e+00, 'std': 6.459e-02},
    'F21': {'mean': -1.015e+01, 'std': 1.620e+00},
    'F22': {'mean': -1.040e+01, 'std': 1.405e-04},
    'F23': {'mean': -1.054e+01, 'std': 1.831e-03},
}


def load_results():
    """Загрузка результатов из .npz файла."""
    data = np.load(os.path.join(RESULTS_DIR, 'eao_results.npz'))
    results = {}
    for f_name in FUNCTIONS:
        results[f_name] = {
            'best_values': data[f'{f_name}_best_values'],
            'conv_curves': data[f'{f_name}_conv_curves'],
        }
        results[f_name]['mean'] = np.mean(results[f_name]['best_values'])
        results[f_name]['std'] = np.std(results[f_name]['best_values'])
    return results


def plot_convergence_curves(results):
    """Графики сходимости для каждой функции (по группам)."""
    groups = {
        'Unimodal (F1-F7)': [f'F{i}' for i in range(1, 8)],
        'Multimodal (F8-F13)': [f'F{i}' for i in range(8, 14)],
        'Fixed-dim Multimodal (F14-F23)': [f'F{i}' for i in range(14, 24)],
    }

    for group_name, funcs in groups.items():
        n = len(funcs)
        cols = min(4, n)
        rows = (n + cols - 1) // cols

        fig, axes = plt.subplots(rows, cols, figsize=(5 * cols, 4 * rows))
        if rows == 1 and cols == 1:
            axes = np.array([axes])
        axes = np.atleast_2d(axes)
        fig.suptitle(f'Convergence Curves — {group_name}', fontsize=14, y=1.02)

        for idx, f_name in enumerate(funcs):
            row, col = divmod(idx, cols)
            ax = axes[row, col]

            conv = results[f_name]['conv_curves']
            mean_curve = np.mean(conv, axis=0)
            iterations = np.arange(1, len(mean_curve) + 1)

            # Для отрицательных функций — обычный график
            if f_name in NEGATIVE_FUNCS:
                ax.plot(iterations, mean_curve, 'b-', linewidth=1.5)
                ax.set_ylabel('Best Value')
            else:
                ax.semilogy(iterations, np.abs(mean_curve) + 1e-300, 'b-', linewidth=1.5)
                ax.set_ylabel('Best Value (log)')

            ax.set_title(f_name, fontsize=12, fontweight='bold')
            ax.set_xlabel('Iteration')
            ax.grid(True, alpha=0.3)

        for idx in range(len(funcs), rows * cols):
            row, col = divmod(idx, cols)
            axes[row, col].set_visible(False)

        plt.tight_layout()
        safe_name = group_name.replace(' ', '_').replace('(', '').replace(')', '').replace('-', '_')
        plt.savefig(os.path.join(PLOTS_DIR, f'convergence_{safe_name}.png'),
                    bbox_inches='tight', dpi=150)
        plt.close()
        print(f"  Saved: convergence_{safe_name}.png")


def plot_boxplots(results):
    """Индивидуальные box-plot диаграммы для каждой функции."""
    groups = {
        'Unimodal (F1-F7)': [f'F{i}' for i in range(1, 8)],
        'Multimodal (F8-F13)': [f'F{i}' for i in range(8, 14)],
        'Fixed-dim Multimodal (F14-F23)': [f'F{i}' for i in range(14, 24)],
    }

    for group_name, funcs in groups.items():
        n = len(funcs)
        cols = min(4, n)
        rows = (n + cols - 1) // cols

        fig, axes = plt.subplots(rows, cols, figsize=(4.5 * cols, 4 * rows))
        if rows == 1 and cols == 1:
            axes = np.array([axes])
        axes = np.atleast_2d(axes)
        fig.suptitle(f'Box-plots — {group_name}', fontsize=14, y=1.02)

        colors = plt.cm.Set3(np.linspace(0, 1, n))

        for idx, f_name in enumerate(funcs):
            row, col = divmod(idx, cols)
            ax = axes[row, col]

            bp = ax.boxplot([results[f_name]['best_values']],
                            tick_labels=[f_name], patch_artist=True)
            bp['boxes'][0].set_facecolor(colors[idx])

            ax.set_title(f_name, fontsize=12, fontweight='bold')
            ax.set_ylabel('Best Value')
            ax.grid(True, axis='y', alpha=0.3)

        for idx in range(n, rows * cols):
            row, col = divmod(idx, cols)
            axes[row, col].set_visible(False)

        plt.tight_layout()
        safe_name = group_name.replace(' ', '_').replace('(', '').replace(')', '').replace('-', '_')
        plt.savefig(os.path.join(PLOTS_DIR, f'boxplot_{safe_name}.png'),
                    bbox_inches='tight', dpi=150)
        plt.close()
        print(f"  Saved: boxplot_{safe_name}.png")


def plot_comparison_table(results):
    """Сравнительная таблица: наши результаты vs статья."""
    fig, ax = plt.subplots(figsize=(18, 12))
    ax.axis('off')

    headers = ['Function', 'Dim',
               'Paper Mean', 'Our Mean',
               'Paper Std', 'Our Std', 'Match']
    cell_data = []

    for f_name in FUNCTIONS:
        r = results[f_name]
        p = PAPER_RESULTS[f_name]
        dim = DIMENSIONS[f_name]

        # Определяем совпадение
        if p['mean'] == 0:
            match = 'YES' if abs(r['mean']) < 1e-2 else 'NO'
        else:
            ratio = abs(r['mean'] / p['mean']) if p['mean'] != 0 else float('inf')
            match = 'YES' if 0.5 < ratio < 2.0 else '~' if 0.1 < ratio < 10 else 'NO'

        cell_data.append([
            f_name, str(dim),
            f"{p['mean']:.4e}", f"{r['mean']:.4e}",
            f"{p['std']:.4e}", f"{r['std']:.4e}",
            match
        ])

    table = ax.table(cellText=cell_data, colLabels=headers,
                     loc='center', cellLoc='center')
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1.0, 1.5)

    for j in range(len(headers)):
        table[0, j].set_facecolor('#4472C4')
        table[0, j].set_text_props(color='white', fontweight='bold')

    for i in range(1, len(cell_data) + 1):
        bg = '#D9E2F3' if i % 2 == 0 else 'white'
        for j in range(len(headers)):
            table[i, j].set_facecolor(bg)

        # Подсветка столбца Match
        match_val = cell_data[i - 1][-1]
        if match_val == 'YES':
            table[i, 6].set_facecolor('#C6EFCE')
        elif match_val == 'NO':
            table[i, 6].set_facecolor('#FFC7CE')
        else:
            table[i, 6].set_facecolor('#FFEB9C')

    ax.set_title('Comparison: Our Results vs Paper (Table 4)\n'
                 'EAO on 23 Classical Benchmark Functions (n=30, M=500, 30 runs)',
                 fontsize=14, fontweight='bold', pad=20)

    plt.savefig(os.path.join(PLOTS_DIR, 'comparison_table.png'),
                bbox_inches='tight', dpi=150)
    plt.close()
    print("  Saved: comparison_table.png")


def plot_summary_table(results):
    """Итоговая таблица наших результатов."""
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.axis('off')

    headers = ['Function', 'Dim', 'Mean', 'Std', 'Known\nOptimum']
    cell_data = []

    for f_name in FUNCTIONS:
        r = results[f_name]
        dim = DIMENSIONS[f_name]
        opt = KNOWN_OPTIMA.get(f_name, '—')
        cell_data.append([
            f_name, str(dim),
            f"{r['mean']:.6e}",
            f"{r['std']:.6e}",
            str(opt)
        ])

    table = ax.table(cellText=cell_data, colLabels=headers,
                     loc='center', cellLoc='center')
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1.0, 1.5)

    for j in range(len(headers)):
        table[0, j].set_facecolor('#4472C4')
        table[0, j].set_text_props(color='white', fontweight='bold')

    for i in range(1, len(cell_data) + 1):
        color = '#D9E2F3' if i % 2 == 0 else 'white'
        for j in range(len(headers)):
            table[i, j].set_facecolor(color)

    ax.set_title('EAO Results on 23 Classical Benchmark Functions\n'
                 '(EnzymeCount=30, MaxIter=500, 30 runs)',
                 fontsize=14, fontweight='bold', pad=20)

    plt.savefig(os.path.join(PLOTS_DIR, 'summary_table.png'),
                bbox_inches='tight', dpi=150)
    plt.close()
    print("  Saved: summary_table.png")


def plot_individual_convergence(results):
    """Отдельные графики сходимости с диапазоном мин-макс."""
    individual_dir = os.path.join(PLOTS_DIR, 'individual')
    os.makedirs(individual_dir, exist_ok=True)

    for f_name in FUNCTIONS:
        fig, ax = plt.subplots(figsize=(8, 5))

        conv = results[f_name]['conv_curves']
        mean_curve = np.mean(conv, axis=0)
        min_curve = np.min(conv, axis=0)
        max_curve = np.max(conv, axis=0)
        iterations = np.arange(1, len(mean_curve) + 1)

        if f_name in NEGATIVE_FUNCS:
            ax.plot(iterations, mean_curve, 'b-', linewidth=2, label='Mean')
            ax.fill_between(iterations, min_curve, max_curve,
                            alpha=0.2, color='blue', label='Min-Max range')
            ax.set_ylabel('Best Value')
        else:
            ax.semilogy(iterations, np.abs(mean_curve) + 1e-300, 'b-',
                        linewidth=2, label='Mean')
            ax.fill_between(iterations,
                            np.abs(min_curve) + 1e-300,
                            np.abs(max_curve) + 1e-300,
                            alpha=0.2, color='blue', label='Min-Max range')
            ax.set_ylabel('Best Value (log)')

        ax.set_title(f'Convergence Curve — {f_name}', fontsize=13)
        ax.set_xlabel('Iteration')
        ax.legend()
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(os.path.join(individual_dir, f'convergence_{f_name}.png'),
                    bbox_inches='tight', dpi=150)
        plt.close()

    print(f"  Saved: {len(FUNCTIONS)} individual plots in plots/individual/")


if __name__ == "__main__":
    print("Loading results...")
    results = load_results()

    print("\n1. Convergence curves (grouped)...")
    plot_convergence_curves(results)

    print("\n2. Box-plots (individual per function)...")
    plot_boxplots(results)

    print("\n3. Summary table...")
    plot_summary_table(results)

    print("\n4. Comparison table (ours vs paper)...")
    plot_comparison_table(results)

    print("\n5. Individual convergence curves...")
    plot_individual_convergence(results)

    print(f"\nAll plots saved to '{PLOTS_DIR}/'")
