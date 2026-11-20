import csv
import os

import matplotlib.pyplot as plt
import numpy as np

# Nastavení experimentu
D = 10
MAXFES = 10000
N_RUNS = 30
NP = 30
NP_GRID = [20, 30, 50, 100]
SEED = 42

VMAX_RATIO = 0.2
RING_N = 3

# Varianty PSO
VARIANTS = {
    "PSO: w 0.8→0.3, c=2, hvězda": dict(w_start=0.8, w_end=0.3, c1=2.0, c2=2.0, topology="global"),
    "PSO: w=0.7, c=1.496, hvězda": dict(w_start=0.7, w_end=0.7, c1=1.49618, c2=1.49618, topology="global"),
    "PSO: w=0.7, c=1.496, kruh (N=3)": dict(w_start=0.7, w_end=0.7, c1=1.49618, c2=1.49618, topology="ring"),
}

ALGORITHMS = list(VARIANTS)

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

# PSO
def ring_neighbors(np_size, n):
    offsets = np.arange(-n, n + 1)
    return (np.arange(np_size)[:, None] + offsets[None, :]) % np_size


def pso(func, lb, ub, cfg, pop0, rng, np_size=NP, maxfes=MAXFES):
    dim = pop0.shape[1]
    vmax = VMAX_RATIO * (ub - lb)

    x = pop0.copy()
    v = np.zeros_like(x)
    pbest_x = x.copy()
    pbest_f = func(x)
    fes = np_size
    nbr = ring_neighbors(np_size, RING_N) if cfg["topology"] == "ring" else None

    hist_fes = [fes]
    hist_best = [pbest_f.min()]
    n_iter = 0
    n_outside = 0
    max_iter = 50 * int(np.ceil(maxfes / np_size))

    while fes < maxfes and n_iter < max_iter:
        n_iter += 1

        w = cfg["w_start"] - (cfg["w_start"] - cfg["w_end"]) * fes / maxfes

        if nbr is None:
            social = pbest_x[np.argmin(pbest_f)][None, :]
        else:
            social = pbest_x[nbr[np.arange(np_size), np.argmin(pbest_f[nbr], axis=1)]]

        r1 = rng.random((np_size, dim))
        r2 = rng.random((np_size, dim))
        v = w * v + cfg["c1"] * r1 * (pbest_x - x) + cfg["c2"] * r2 * (social - x)
        v = np.clip(v, -vmax, vmax)
        x = x + v

        inside = np.all((x >= lb) & (x <= ub), axis=1)
        n_outside += np_size - int(inside.sum())
        idx = np.flatnonzero(inside)[: maxfes - fes]
        if idx.size:
            f = func(x[idx])
            fes += idx.size
            better = f < pbest_f[idx]
            win = idx[better]
            pbest_x[win] = x[win]
            pbest_f[win] = f[better]

        hist_fes.append(fes)
        hist_best.append(pbest_f.min())

    return {
        "fes": np.array(hist_fes),
        "best": np.array(hist_best),
        "iters": n_iter,
        "outside": n_outside / (n_iter * np_size)
    }


def run_experiment(np_size=NP, seed=SEED):
    results = {}
    for fi, (fname, (func, lb, ub)) in enumerate(FUNCTIONS.items()):
        results[fname] = {a: [] for a in ALGORITHMS}
        for run in range(N_RUNS):
            pop0 = np.random.default_rng([seed, fi, run, 0]).uniform(lb, ub, (np_size, D))
            for ai, alg in enumerate(ALGORITHMS):
                rng = np.random.default_rng([seed, fi, run, ai + 1])
                results[fname][alg].append(pso(func, lb, ub, VARIANTS[alg], pop0, rng, np_size=np_size))
    return results


# Statistiky, tabulky a grafy
def final_values(runs):
    return np.array([r["best"][-1] for r in runs])

def stats_row(values):
    return [values.min(), values.max(), values.mean(), np.median(values), values.std(ddof=1)]

def fmt(x):
    return f"{x:.4g}"

def save_stats(results):
    filename = "results/statistiky_pso.csv"
    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Problém", "Algoritmus", "Nejlepší", "Nejhorší", "Průměr",
                    "Medián", "Směrodatná odchylka"])
        for fname in FUNCTIONS:
            for alg in ALGORITHMS:
                w.writerow([fname, alg] + [fmt(v) for v in stats_row(final_values(results[fname][alg]))])

def save_diagnostics(results):
    filename = "results/diagnostika_pso.csv"
    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Problém", "Algoritmus", "Iterace (průměr)", "Podíl pozic mimo oblast [%]"])
        for fname in FUNCTIONS:
            for alg in ALGORITHMS:
                runs = results[fname][alg]
                w.writerow([fname, alg,
                            f"{np.mean([r['iters'] for r in runs]):.0f}",
                            f"{100 * np.mean([r['outside'] for r in runs]):.1f}"])

def print_stats(results):
    print(f"\n{'Problém':<10} {'Algoritmus':<32} {'Nejlepší':>11} {'Nejhorší':>11} "
          f"{'Průměr':>11} {'Medián':>11} {'Sm. odch.':>11}")
    for fname in FUNCTIONS:
        for alg in ALGORITHMS:
            s = stats_row(final_values(results[fname][alg]))
            print(f"{fname:<10} {alg:<32} " + " ".join(f"{fmt(v):>11}" for v in s))

def plot_convergence(results):
    grid = np.unique(np.append(np.arange(NP, MAXFES, 25), MAXFES))
    for fname in FUNCTIONS:
        fig, ax = plt.subplots(figsize=(8, 5))
        for alg in ALGORITHMS:
            runs = results[fname][alg]
            y = np.array([r["best"][np.searchsorted(r["fes"], grid, side="right") - 1] for r in runs])
            mean = np.maximum(y.mean(axis=0), 1e-300)
            ax.plot(grid, mean, label=alg, lw=2)
        ax.set_yscale("log")
        ax.set_xlabel("Počet ohodnocení účelové funkce")
        ax.set_ylabel("Nejlepší nalezená hodnota f(x)")
        ax.set_title(f"Konvergence PSO na funkci {fname} (D = {D}, NP = {NP})")
        ax.grid(True, which="major", alpha=0.3)
        ax.grid(True, which="minor", alpha=0.08)
        ax.legend()
        fig.tight_layout()

        filename = f"results/{fname.lower()}_graf.png"
        fig.savefig(filename, dpi=150)
        plt.close(fig)

# Ladění parametru NP
def tune_np(base_results):
    filename = "results/ladeni_np.csv"
    rows = []
    for np_size in NP_GRID:
        res = base_results if np_size == NP else run_experiment(np_size, seed=SEED)
        for fname in FUNCTIONS:
            for alg in ALGORITHMS:
                vals = final_values(res[fname][alg])
                rows.append([fname, alg, np_size, fmt(vals.mean()), fmt(np.median(vals))])
    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Problém", "Algoritmus", "NP", "Průměr", "Medián"])
        w.writerows(rows)

    print(f"\nVliv NP (průměr / medián z {N_RUNS} běhů):")
    print(f"{'Problém':<10} {'Algoritmus':<32} " + " ".join(f"NP={n:<17}" for n in NP_GRID))
    for fname in FUNCTIONS:
        for alg in ALGORITHMS:
            vals = [f"{r[3]} / {r[4]}" for r in rows if r[0] == fname and r[1] == alg]
            print(f"{fname:<10} {alg:<32} " + " ".join(f"{v:<21}" for v in vals))


def main():
    os.makedirs("results", exist_ok=True)

    print(f"PSO: D = {D}, NP = {NP}, {MAXFES} ohodnocení, {N_RUNS} běhů")
    results = run_experiment(NP, seed=SEED)
    print_stats(results)
    save_stats(results)
    save_diagnostics(results)
    plot_convergence(results)
    tune_np(results)

if __name__ == "__main__":
    main()