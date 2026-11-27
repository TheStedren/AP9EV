import csv
import os

import matplotlib.pyplot as plt
import numpy as np

# Nastavení experimentu
D = 10
MAXFES = 10000
N_RUNS = 30
NP = 10
SEED = 42

# Parametry SOMA
PATH_LENGTH = 3.0
STEP = 0.11
PRT = 0.1

NP_GRID = [5, 10, 20, 30, 50]
PRT_GRID = [0.1, 0.3, 0.5, 0.9]
STEP_GRID = [0.11, 0.33, 0.55, 1.1]

# Laděný parametr
DEFAULTS = {"NP": NP, "PRT": PRT, "Step": STEP}
PARAM_KW = {"NP": "np_size", "PRT": "prt", "Step": "step"}

ALGORITHMS = ["SOMA: All-To-Random", "SOMA: All-To-Best", "SOMA: All-To-All"]
STRATEGY_OF = {"SOMA: All-To-Random": "atr", "SOMA: All-To-Best": "atb", "SOMA: All-To-All": "ata"}


# Testovací funkce
def sphere(x):
    return np.sum(x ** 2, axis=1)

def schwefel(x):
    d = x.shape[1]
    return 418.9829 * d - np.sum(x * np.sin(np.sqrt(np.abs(x))), axis=1)

def rastrigin(x):
    d = x.shape[1]
    return 10.0 * d + np.sum(x ** 2 - 10.0 * np.cos(2.0 * np.pi * x), axis=1)

FUNCTIONS = {
    "Sphere": (sphere, -5.12, 5.12),
    "Schwefel": (schwefel, -500.0, 500.0),
    "Rastrigin": (rastrigin, -5.12, 5.12),
}


# SOMA
def migration_pairs(strategy, fit, np_size, rng):
    idx = np.arange(np_size)
    if strategy == "atb":
        leader = np.argmin(fit)
        ind = idx[idx != leader]
        return ind, np.full(len(ind), leader)
    if strategy == "atr":
        return idx, (idx + rng.integers(1, np_size, np_size)) % np_size
    ind = np.repeat(idx, np_size - 1)
    return ind, (ind + np.tile(np.arange(1, np_size), np_size)) % np_size

def soma(func, lb, ub, strategy, pop0, rng, np_size=NP, prt=PRT, step=STEP, maxfes=MAXFES):
    dim = pop0.shape[1]
    t = np.arange(step, PATH_LENGTH + 1e-9, step)
    n_steps = len(t)

    pop = pop0.copy()
    fit = func(pop)
    fes = np_size
    hist = np.empty(maxfes)
    hist[:np_size] = np.minimum.accumulate(fit)
    cost = None

    while fes < maxfes:
        ind, tgt = migration_pairs(strategy, fit, np_size, rng)
        if cost is None:
            cost = len(ind) * n_steps

        budget = maxfes - fes
        n_pairs = min(len(ind), -(-budget // n_steps))
        ind, tgt = ind[:n_pairs], tgt[:n_pairs]

        mask = rng.random((n_pairs, dim)) < prt
        mask[np.arange(n_pairs), rng.integers(0, dim, n_pairs)] = True

        start, target = pop[ind], pop[tgt]
        cand = start[:, None, :] + (target - start)[:, None, :] * t[None, :, None] * mask[:, None, :]
        out = (cand < lb) | (cand > ub)
        cand = np.where(out, lb + rng.random(cand.shape) * (ub - lb), cand)

        flat = cand.reshape(-1, dim)[:budget]
        f_flat = func(flat)
        hist[fes:fes + len(flat)] = np.minimum.accumulate(np.minimum(f_flat, hist[fes - 1]))
        fes += len(flat)

        f = np.full(n_pairs * n_steps, np.inf)
        f[:len(flat)] = f_flat
        f = f.reshape(n_pairs, n_steps)

        k = f.argmin(axis=1)
        pair_f = f[np.arange(n_pairs), k]
        pair_x = cand[np.arange(n_pairs), k]
        best_f = np.full(np_size, np.inf)
        np.minimum.at(best_f, ind, pair_f)
        improved = (pair_f == best_f[ind]) & (pair_f < fit[ind])
        pop[ind[improved]] = pair_x[improved]
        fit[ind[improved]] = pair_f[improved]

    return {"best": hist, "cost": cost, "cycles": (fes - np_size) / cost}

def run_experiment(np_size=NP, prt=PRT, step=STEP):
    results = {}
    for fi, (fname, (func, lb, ub)) in enumerate(FUNCTIONS.items()):
        results[fname] = {a: [] for a in ALGORITHMS}
        for run in range(N_RUNS):
            pop0 = np.random.default_rng([SEED, fi, run, 0]).uniform(lb, ub, (np_size, D))
            for ai, alg in enumerate(ALGORITHMS):
                rng = np.random.default_rng([SEED, fi, run, ai + 1])
                results[fname][alg].append(
                    soma(func, lb, ub, STRATEGY_OF[alg], pop0, rng, np_size=np_size, prt=prt, step=step))
    return results


# Statistiky, tabulky a grafy
def final_values(runs):
    return np.array([r["best"][-1] for r in runs])

def stats_row(values):
    return [values.min(), values.max(), values.mean(), np.median(values), values.std(ddof=1)]

def fmt(x):
    return f"{x:.4g}"

def save_stats(results):
    filename = "results/statistiky_soma.csv"
    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Problém", "Algoritmus", "Nejlepší", "Nejhorší", "Průměr",
                    "Medián", "Směrodatná odchylka"])
        for fname in FUNCTIONS:
            for alg in ALGORITHMS:
                w.writerow([fname, alg] + [fmt(v) for v in stats_row(final_values(results[fname][alg]))])

def print_stats(results):
    print(f"\n{'Problém':<10} {'Algoritmus':<22} {'Nejlepší':>11} {'Nejhorší':>11} "
          f"{'Průměr':>11} {'Medián':>11} {'Sm. odch.':>11}")
    for fname in FUNCTIONS:
        for alg in ALGORITHMS:
            s = stats_row(final_values(results[fname][alg]))
            print(f"{fname:<10} {alg:<22} " + " ".join(f"{fmt(v):>11}" for v in s))

def plot_convergence(results):
    x = np.arange(NP, MAXFES + 1)
    for fname in FUNCTIONS:
        fig, ax = plt.subplots(figsize=(8, 5))
        for alg in ALGORITHMS:
            y = np.array([r["best"] for r in results[fname][alg]])
            mean = np.maximum(y.mean(axis=0), 1e-300)[NP - 1:]
            ax.plot(x, mean, label=alg, lw=2)
        ax.set_yscale("log")
        ax.set_xlabel("Počet ohodnocení účelové funkce")
        ax.set_ylabel("Nejlepší nalezená hodnota f(x)")
        ax.set_title(f"Konvergence SOMA na funkci {fname} (D = {D}, NP = {NP})")
        ax.grid(True, which="major", alpha=0.3)
        ax.grid(True, which="minor", alpha=0.08)
        ax.legend()
        fig.tight_layout()

        filename = f"results/{fname.lower()}_graf.png"
        fig.savefig(filename, dpi=150)
        plt.close(fig)


# Ladění parametrů (NP, PRT, Step)
def sweep(param, grid, base_results):
    filename = f"results/ladeni_{param.lower()}.csv"
    all_results = {}
    rows = []
    for value in grid:
        res = base_results if value == DEFAULTS[param] else run_experiment(**{PARAM_KW[param]: value})
        all_results[value] = res
        for fname in FUNCTIONS:
            for alg in ALGORITHMS:
                vals = final_values(res[fname][alg])
                rows.append([fname, alg, value, fmt(vals.mean()), fmt(np.median(vals))])
    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Problém", "Algoritmus", param, "Průměr", "Medián"])
        w.writerows(rows)

    print(f"\nVliv {param} (průměr / medián z {N_RUNS} běhů):")
    print(f"{'Problém':<10} {'Algoritmus':<22} " + " ".join(f"{param}={v:<18}" for v in grid))
    for fname in FUNCTIONS:
        for alg in ALGORITHMS:
            vals = [f"{r[3]} / {r[4]}" for r in rows if r[0] == fname and r[1] == alg]
            print(f"{fname:<10} {alg:<22} " + " ".join(f"{v:<23}" for v in vals))
    return all_results

def save_diagnostics(np_results):
    filename = "results/diagnostika_soma.csv"
    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Algoritmus", "NP", "Ohodnocení na cyklus", "Počet cyklů"])
        for alg in ALGORITHMS:
            for np_size, res in np_results.items():
                r = res["Sphere"][alg][0]
                w.writerow([alg, np_size, r["cost"], f"{r['cycles']:.1f}"])

def main():
    os.makedirs("results", exist_ok=True)

    print(f"SOMA: D = {D}, NP = {NP}, PathLength = {PATH_LENGTH}, Step = {STEP}, PRT = {PRT}, "
          f"{MAXFES} ohodnocení, {N_RUNS} běhů")
    results = run_experiment()
    print_stats(results)
    save_stats(results)
    plot_convergence(results)
    np_results = sweep("NP", NP_GRID, results)
    save_diagnostics(np_results)
    sweep("PRT", PRT_GRID, results)
    sweep("Step", STEP_GRID, results)

if __name__ == "__main__":
    main()