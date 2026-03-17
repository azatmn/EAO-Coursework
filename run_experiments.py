# -*- coding: utf-8 -*-
"""
Курсовая работа: воспроизведение результатов статьи EAO
Запуск EAO на 23 классических бенчмарк-функциях (30 запусков каждая)
Параметры из статьи: EnzymeCount=30, MaxIter=500, 30 runs
"""

import numpy as np
import time
import os
from eao import EAO
from get_f import Get_F

# --- Параметры из статьи ---
ENZYME_COUNT = 30      # количество агентов (n=30)
MAX_ITER = 500         # максимальное число итераций (M=500)
NUM_RUNS = 30          # количество запусков для статистики
FUNCTIONS = [f'F{i}' for i in range(1, 24)]  # F1-F23

# Директория для результатов
RESULTS_DIR = 'results'
os.makedirs(RESULTS_DIR, exist_ok=True)

def run_all_experiments():
    """Запуск EAO на всех 23 функциях, 30 раз каждая."""

    all_results = {}

    print("=" * 70)
    print("EAO: Запуск экспериментов на 23 классических бенчмарк-функциях")
    print(f"Параметры: EnzymeCount={ENZYME_COUNT}, MaxIter={MAX_ITER}, Runs={NUM_RUNS}")
    print("=" * 70)

    for f_name in FUNCTIONS:
        lb, ub, dim, fobj = Get_F(f_name)

        best_values = np.zeros(NUM_RUNS)
        all_conv_curves = np.zeros((NUM_RUNS, MAX_ITER))

        start_time = time.time()

        for run in range(NUM_RUNS):
            optimal_val, best_pos, conv_curve = EAO(
                ENZYME_COUNT, MAX_ITER, lb, ub, dim, fobj
            )
            best_values[run] = optimal_val
            all_conv_curves[run, :] = conv_curve

        elapsed = time.time() - start_time

        mean_val = np.mean(best_values)
        std_val = np.std(best_values)
        best_val = np.min(best_values)
        worst_val = np.max(best_values)
        median_val = np.median(best_values)

        all_results[f_name] = {
            'best_values': best_values,
            'conv_curves': all_conv_curves,
            'mean': mean_val,
            'std': std_val,
            'best': best_val,
            'worst': worst_val,
            'median': median_val,
            'dim': dim,
            'time': elapsed
        }

        print(f"{f_name} (dim={dim:>2d}) | Mean: {mean_val:>14.6e} | "
              f"Std: {std_val:>14.6e} | Best: {best_val:>14.6e} | "
              f"Time: {elapsed:.1f}s")

    # Сохраняем результаты
    np.savez(os.path.join(RESULTS_DIR, 'eao_results.npz'), **{
        f'{f_name}_best_values': all_results[f_name]['best_values'] for f_name in FUNCTIONS
    }, **{
        f'{f_name}_conv_curves': all_results[f_name]['conv_curves'] for f_name in FUNCTIONS
    })

    # Печатаем итоговую таблицу
    print("\n")
    print("=" * 70)
    print("ИТОГОВАЯ ТАБЛИЦА РЕЗУЛЬТАТОВ (формат как в статье)")
    print("=" * 70)
    print(f"{'Func':<6} {'Dim':>4} {'Mean':>16} {'Std':>16}")
    print("-" * 46)
    for f_name in FUNCTIONS:
        r = all_results[f_name]
        print(f"{f_name:<6} {r['dim']:>4d} {r['mean']:>16.6e} {r['std']:>16.6e}")

    print("\n")
    print("=" * 70)
    print("РАСШИРЕННАЯ СТАТИСТИКА")
    print("=" * 70)
    print(f"{'Func':<6} {'Best':>16} {'Worst':>16} {'Median':>16} {'Time(s)':>8}")
    print("-" * 66)
    for f_name in FUNCTIONS:
        r = all_results[f_name]
        print(f"{f_name:<6} {r['best']:>16.6e} {r['worst']:>16.6e} "
              f"{r['median']:>16.6e} {r['time']:>8.1f}")

    return all_results


if __name__ == "__main__":
    results = run_all_experiments()
    print("\nРезультаты сохранены в папку results/")
    print("Теперь запустите plot_results.py для построения графиков.")
