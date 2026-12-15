import csv
import os
import re

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


def slug(name):
    return re.sub(r"[^A-Za-z0-9]+", "_", name).strip("_").lower()


# Ukládání výsledků
class ResultStore:
    def __init__(self, out_dir, folder_names=None):
        self.out_dir = out_dir
        self.folder_names = folder_names or {}

    def folder(self, alg):
        return self.folder_names.get(alg, slug(alg))

    def path(self, idx, alg, run):
        return os.path.join(self.out_dir, f"f{idx}", self.folder(alg), f"run{run:02d}.npz")

    def save(self, idx, alg, run, result):
        path = self.path(idx, alg, run)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path[:-4] + ".tmp.npz"
        np.savez_compressed(tmp, evals=result["evals"], best=result["best"], err=result["err"],
                            fes=result["fes"], seconds=result["seconds"])
        os.replace(tmp, path)

    def load(self, idx, alg, run):
        with np.load(self.path(idx, alg, run)) as d:
            return {"evals": d["evals"], "best": d["best"], "err": float(d["err"]),
                    "fes": int(d["fes"]), "seconds": float(d["seconds"])}

    def completed_runs(self, idx, alg, n_runs, maxfes):
        done = set()
        for run in range(n_runs):
            path = self.path(idx, alg, run)
            if os.path.isfile(path):
                with np.load(path) as d:
                    if int(d["evals"][-1]) != maxfes:
                        raise SystemExit(f"{path} vznikl s jiným rozpočtem ({int(d['evals'][-1])} ohodnocení, "
                                         f"teď {maxfes}). Použijte jinou složku (--out-dir) nebo tento výsledek smažte.")
                done.add(run)
        return done


# Statistiky a tabulky
def final_values(runs):
    return np.array([r["best"][-1] for r in runs])


def stats_row(values):
    return [values.min(), values.max(), values.mean(), np.median(values), values.std(ddof=1)]


def fmt(x):
    return f"{x:.4g}"


def save_stats(results, out_dir, algorithms, threshold):
    with open(os.path.join(out_dir, "statistiky_gnbg.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Instance", "Algoritmus", "Nejlepší", "Nejhorší", "Průměr",
                    "Medián", "Směrodatná odchylka"])
        for fname in results:
            for alg in algorithms:
                w.writerow([fname, alg] + [fmt(v) for v in stats_row(final_values(results[fname][alg]))])

    with open(os.path.join(out_dir, "uspesnost_gnbg.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Instance", "Algoritmus", "Úspěšné běhy", "Počet běhů", "Průměr ohodnocení"])
        for fname in results:
            for alg in algorithms:
                runs = results[fname][alg]
                w.writerow([fname, alg, sum(r["err"] < threshold for r in runs), len(runs),
                            f"{np.mean([r['fes'] for r in runs]):.0f}"])

    with open(os.path.join(out_dir, "vsechny_behy_gnbg.csv"), "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["Instance", "Algoritmus", "Běh", "Chyba", "Ohodnocení"])
        for fname in results:
            for alg in algorithms:
                for run, r in enumerate(results[fname][alg]):
                    w.writerow([fname, alg, run, f"{r['err']:.6e}", r["fes"]])

    _save_markdown(results, out_dir, algorithms, threshold)


def _save_markdown(results, out_dir, algorithms, threshold):
    lines = ["#### Srovnání algoritmů", "",
             "| Problém | Algoritmus | Nejlepší | Nejhorší | Průměr | Medián | Sm. odchylka |",
             "|---|---|---:|---:|---:|---:|---:|"]
    for fname in results:
        for alg in algorithms:
            values = [fmt(v) for v in stats_row(final_values(results[fname][alg]))]
            lines.append(f"| {fname} | {alg} | " + " | ".join(values) + " |")
    lines += ["", f"#### Úspěšnost (chyba < {threshold:g})", "",
              "| Problém | Algoritmus | Úspěšné běhy | Průměr ohodnocení |", "|---|---|---:|---:|"]
    for fname in results:
        for alg in algorithms:
            runs = results[fname][alg]
            lines.append(f"| {fname} | {alg} | {sum(r['err'] < threshold for r in runs)}/{len(runs)} "
                         f"| {np.mean([r['fes'] for r in runs]):.0f} |")
    with open(os.path.join(out_dir, "tabulky_gnbg.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def print_stats(results, algorithms):
    print(f"\n{'Instance':<10} {'Algoritmus':<28} {'Nejlepší':>11} {'Nejhorší':>11} "
          f"{'Průměr':>11} {'Medián':>11} {'Sm. odch.':>11}")
    for fname in results:
        for alg in algorithms:
            s = stats_row(final_values(results[fname][alg]))
            print(f"{fname:<10} {alg:<28} " + " ".join(f"{fmt(v):>11}" for v in s))


# Grafy
def plot_convergence(results, out_dir, algorithms, families):
    styles = {"GA": ":", "DE": "-", "PSO": "--", "SOMA": "-."}
    colors = plt.get_cmap("tab10")
    for fname in results:
        fig, ax = plt.subplots(figsize=(12, 6))
        n_runs = len(results[fname][algorithms[0]])
        for i, alg in enumerate(algorithms):
            runs = results[fname][alg]
            x = runs[0]["evals"]
            mean_curve = np.maximum(np.mean([r["best"] for r in runs], axis=0), 1e-12)
            ax.plot(x, mean_curve, label=alg, lw=1.8, color=colors(i), ls=styles[families[alg]])

        ax.set_yscale("log")
        ax.set_xlabel("Počet ohodnocení účelové funkce")
        ax.set_ylabel("Průměrná chyba |f(x) - f(x*)| (log)")
        ax.set_title(f"Srovnání algoritmů na instanci {fname} (průměr z {n_runs} běhů)")
        ax.grid(True, which="major", alpha=0.3)
        ax.grid(True, which="minor", alpha=0.08)
        ax.legend(fontsize=8, loc="center left", bbox_to_anchor=(1.01, 0.5))
        fig.tight_layout()
        fig.savefig(os.path.join(out_dir, f"{fname.lower()}_srovnani.png"), dpi=150)
        plt.close(fig)
