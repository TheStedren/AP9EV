import csv
import os

import matplotlib.pyplot as plt
import numpy as np

# Nastavení experimentu
D = 10
MAX_EVALS = 10000
N_RUNS = 10
NP = 30

# Parametry klasické DE (Rand/1, Best/1)
F_DE = 0.5
CR_DE = 0.8

# Parametry jDE
F_INIT = 0.5
CR_INIT = 0.9
F_LOW, F_UP = 0.1, 0.9
TAU1 = 0.1
TAU2 = 0.1

NP_GRID = [10, 20, 30, 50, 100]
CR_GRID = [0.2, 0.5, 0.8]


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

ALGORITHMS = ["DE/rand/1/bin", "DE/best/1/bin", "jDE"]


# Pomocné funkce DE
def pick_distinct(rng, n, np_size, k, targets):
    r = rng.random((n, np_size))
    r[np.arange(n), targets] = np.inf
    return np.argsort(r, axis=1)[:, :k]


def de(func, lb, ub, strategy, pop0, rng, np_size=NP, max_evals=MAX_EVALS, cr_const=CR_DE):
    dim = pop0.shape[1]
    pop = pop0.copy()
    fit = func(pop)
    evals = np_size

    F = np.full(np_size, F_INIT if strategy == "jde" else F_DE)
    CR = np.full(np_size, CR_INIT if strategy == "jde" else cr_const)

    hist_evals = [evals]
    hist_best = [fit.min()]
    hist_F = [F.mean()]
    hist_CR = [CR.mean()]

    while evals < max_evals:
        n = min(np_size, max_evals - evals)
        targets = np.arange(np_size) if n == np_size else rng.permutation(np_size)[:n]

        if strategy == "jde":
            F_try = np.where(rng.random(n) < TAU1,
                             F_LOW + rng.random(n) * (F_UP - F_LOW), F[targets])
            CR_try = np.where(rng.random(n) < TAU2, rng.random(n), CR[targets])
        else:
            F_try, CR_try = F[targets], CR[targets]

        if strategy == "best1":
            r = pick_distinct(rng, n, np_size, 2, targets)
            best = np.argmin(fit)
            v = pop[best] + F_try[:, None] * (pop[r[:, 0]] - pop[r[:, 1]])
        else:
            r = pick_distinct(rng, n, np_size, 3, targets)
            v = pop[r[:, 0]] + F_try[:, None] * (pop[r[:, 1]] - pop[r[:, 2]])

        mask = rng.random((n, dim)) < CR_try[:, None]
        mask[np.arange(n), rng.integers(0, dim, n)] = True
        u = np.where(mask, v, pop[targets])

        out = (u < lb) | (u > ub)
        u = np.where(out, lb + rng.random(u.shape) * (ub - lb), u)

        fu = func(u)
        evals += n
        better = fu <= fit[targets]
        win = targets[better]
        pop[win] = u[better]
        fit[win] = fu[better]
        if strategy == "jde":
            F[win] = F_try[better]
            CR[win] = CR_try[better]

        hist_evals.append(evals)
        hist_best.append(fit.min())
        hist_F.append(F.mean())
        hist_CR.append(CR.mean())

    return {
        "evals": np.array(hist_evals),
        "best": np.array(hist_best),
        "F": np.array(hist_F),
        "CR": np.array(hist_CR),
    }


STRATEGY_OF = {"DE/rand/1/bin": "rand1", "DE/best/1/bin": "best1", "jDE": "jde"}

def run_experiment(np_size=NP):
    results = {}
    for fi, (fname, (func, lb, ub)) in enumerate(FUNCTIONS.items()):
        results[fname] = {a: [] for a in ALGORITHMS}
        for run in range(N_RUNS):
            pop0 = np.random.default_rng([fi, run, 0]).uniform(lb, ub, (np_size, D))
            for ai, alg in enumerate(ALGORITHMS):
                rng = np.random.default_rng([fi, run, ai + 1])
                results[fname][alg].append(
                    de(func, lb, ub, STRATEGY_OF[alg], pop0, rng, np_size=np_size))
    return results


# Statistiky, tabulky a grafy
def final_values(runs):
    return np.array([r["best"][-1] for r in runs])

def stats_row(values):
    return [values.min(), values.max(), values.mean(), np.median(values), values.std(ddof=1)]

def fmt(x):
    return f"{x:.4g}"

def save_stats(results):
    filename = "results/statistiky_de.csv"
    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Problém", "Algoritmus", "Nejlepší", "Nejhorší", "Průměr",
                    "Medián", "Směrodatná odchylka"])
        for fname in FUNCTIONS:
            for alg in ALGORITHMS:
                w.writerow([fname, alg] + [fmt(v) for v in stats_row(final_values(results[fname][alg]))])


def print_stats(results):
    print(f"\n{'Problém':<10} {'Algoritmus':<15} {'Nejlepší':>11} {'Nejhorší':>11} "
          f"{'Průměr':>11} {'Medián':>11} {'Sm. odch.':>11}")
    for fname in FUNCTIONS:
        for alg in ALGORITHMS:
            s = stats_row(final_values(results[fname][alg]))
            print(f"{fname:<10} {alg:<15} " + " ".join(f"{fmt(v):>11}" for v in s))

def plot_convergence(results):
    for fname in FUNCTIONS:
        fig, ax = plt.subplots(figsize=(8, 5))
        for alg in ALGORITHMS:
            runs = results[fname][alg]
            x = runs[0]["evals"]
            y = np.array([r["best"] for r in runs])
            mean = np.maximum(y.mean(axis=0), 1e-300)
            ax.plot(x, mean, label=alg, lw=2)
        ax.set_yscale("log")
        ax.set_xlabel("Počet ohodnocení účelové funkce")
        ax.set_ylabel("Nejlepší nalezená hodnota f(x)")
        ax.set_title(f"Konvergence DE na funkci {fname} (D = {D}, NP = {NP})")
        ax.grid(True, which="major", alpha=0.3)
        ax.grid(True, which="minor", alpha=0.08)
        ax.legend()
        fig.tight_layout()
        
        filename = f"results/{fname.lower()}_graf.png"
        fig.savefig(filename, dpi=150)
        plt.close(fig)

def plot_jde_params(results):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharex=True)
    for fname in FUNCTIONS:
        runs = results[fname]["jDE"]
        x = runs[0]["evals"]
        axes[0].plot(x, np.mean([r["F"] for r in runs], axis=0), lw=2, label=fname)
        axes[1].plot(x, np.mean([r["CR"] for r in runs], axis=0), lw=2, label=fname)
    axes[0].set_ylabel("Průměrné F v populaci")
    axes[1].set_ylabel("Průměrné CR v populaci")
    for ax in axes:
        ax.set_xlabel("Počet ohodnocení účelové funkce")
        ax.grid(True, alpha=0.3)
        ax.legend()
    fig.suptitle("jDE: vývoj průměrných řídicích parametrů (průměr z 10 běhů)")
    fig.tight_layout()
    filename = "results/jde_parametry.png"
    fig.savefig(filename, dpi=150)
    plt.close(fig)

def tune_np():
    filename = "results/ladeni_np.csv"
    rows = []
    for np_size in NP_GRID:
        res = run_experiment(np_size)
        for fname in FUNCTIONS:
            for alg in ALGORITHMS:
                rows.append([fname, alg, np_size, fmt(final_values(res[fname][alg]).mean())])
    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Problém", "Algoritmus", "NP", "Průměr"])
        w.writerows(rows)

    print("\nVliv NP (průměr z 10 běhů):")
    print(f"{'Problém':<10} {'Algoritmus':<15} " + " ".join(f"NP={n:<9}" for n in NP_GRID))
    for fname in FUNCTIONS:
        for alg in ALGORITHMS:
            vals = [r[3] for r in rows if r[0] == fname and r[1] == alg]
            print(f"{fname:<10} {alg:<15} " + " ".join(f"{v:<12}" for v in vals))

def tune_cr():
    filename = "results/ladeni_cr.csv"
    rows = []
    for fi, (fname, (func, lb, ub)) in enumerate(FUNCTIONS.items()):
        for alg in ["DE/rand/1/bin", "DE/best/1/bin"]:
            for cr in CR_GRID:
                vals = []
                for run in range(N_RUNS):
                    pop0 = np.random.default_rng([fi, run, 0]).uniform(lb, ub, (NP, D))
                    rng = np.random.default_rng([fi, run, ALGORITHMS.index(alg) + 1])
                    vals.append(de(func, lb, ub, STRATEGY_OF[alg], pop0, rng, cr_const=cr)["best"][-1])
                vals = np.array(vals)
                rows.append([fname, alg, cr, fmt(vals.mean()), fmt(np.median(vals))])
    with open(filename, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Problém", "Algoritmus", "CR", "Průměr", "Medián"])
        w.writerows(rows)

    print("\nVliv CR (průměr / medián z 10 běhů):")
    print(f"{'Problém':<10} {'Algoritmus':<15} " + " ".join(f"CR={c:<15}" for c in CR_GRID))
    for fname in FUNCTIONS:
        for alg in ["DE/rand/1/bin", "DE/best/1/bin"]:
            vals = [f"{r[3]} / {r[4]}" for r in rows if r[0] == fname and r[1] == alg]
            print(f"{fname:<10} {alg:<15} " + " ".join(f"{v:<18}" for v in vals))


def main():
    os.makedirs("results", exist_ok=True)
    
    print(f"DE: D = {D}, NP = {NP}, {MAX_EVALS} ohodnocení, {N_RUNS} běhů")
    results = run_experiment(NP)
    print_stats(results)
    save_stats(results)
    plot_convergence(results)
    plot_jde_params(results)
    tune_np()
    tune_cr()

if __name__ == "__main__":
    main()