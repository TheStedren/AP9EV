import os

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_var, "1")

import argparse
import multiprocessing as mp
import time
from collections import namedtuple

import numpy as np

from algorithms import ALGORITHMS
from gnbg import THRESHOLD, Objective, StopRun, check_fast_fitness, load_gnbg_instance
from results_io import ResultStore, plot_convergence, print_stats, save_stats

SELECTED_INSTANCES = [9, 19, 21]
N_RUNS = 31
SEED = 42

GROUPS = {
    "GA": ["GA: Real Gauss Mut."],
    "DE": ["DE/rand/1/bin", "DE/best/1/bin", "jDE"],
    "PSO": ["PSO: w 0.8->0.3, c=2, star", "PSO: w=0.7, c=1.496, star", "PSO: w=0.7, c=1.496, ring"],
    "SOMA": ["SOMA: All-To-Random", "SOMA: All-To-Best", "SOMA: All-To-All"],
}
COMPARED = [alg for algs in GROUPS.values() for alg in algs]
FAMILY_OF = {alg: fam for fam, algs in GROUPS.items() for alg in algs}

FOLDER_NAMES = {
    "PSO: w 0.8->0.3, c=2, star": "pso_star_1",
    "PSO: w=0.7, c=1.496, star": "pso_star_2",
    "PSO: w=0.7, c=1.496, ring": "pso_ring",
}

_missing = [a for a in COMPARED if a not in ALGORITHMS]
if _missing:
    raise SystemExit(f"V algorithms.py chybí algoritmy: {_missing}")

Task = namedtuple("Task", "idx alg run maxfes deadline")

_instance_cache = {}


def run_task(task):
    if time.time() > task.deadline:
        return None
    t0 = time.time()
    if task.idx not in _instance_cache:
        _instance_cache[task.idx] = load_gnbg_instance(task.idx)
    gnbg = _instance_cache[task.idx]
    obj = Objective(gnbg, task.maxfes)
    alg_index = list(ALGORITHMS).index(task.alg)
    rng = np.random.default_rng([SEED, task.idx, task.run, alg_index + 1])
    try:
        ALGORITHMS[task.alg](obj, gnbg.MinCoordinate, gnbg.MaxCoordinate, gnbg.Dimension, rng, obj.maxfes)
    except StopRun:
        pass
    result = obj.result()
    result["seconds"] = time.time() - t0
    return task, result


def instance_budgets(instances, maxfes):
    budgets = {}
    for idx in instances:
        g = load_gnbg_instance(idx)
        budgets[idx] = int(maxfes) if maxfes else int(g.MaxEvals)
        print(f"  f{idx}: D = {g.Dimension}, komponent {g.CompNum}, rozpočet {budgets[idx]}, "
              f"optimum {float(g.OptimumValue):.6g}, shoda rychlé a oficiální funkce: {check_fast_fitness(g):.1e}",
              flush=True)
    return budgets


def pending_tasks(completed, instances, n_runs, budgets, deadline):
    return [Task(idx, alg, run, budgets[idx], deadline)
            for idx in instances for alg in COMPARED for run in range(n_runs)
            if run not in completed[(idx, alg)]]


def run_tasks(tasks, jobs, store):
    tasks.sort(key=lambda t: -t.maxfes)
    start, done = time.time(), 0
    pool = mp.Pool(jobs)
    try:
        for res in pool.imap_unordered(run_task, tasks):
            if res is None:
                continue
            task, r = res
            store.save(task.idx, task.alg, task.run, r)
            done += 1
            eta = (time.time() - start) / done * (len(tasks) - done)
            print(f"[{done}/{len(tasks)}] f{task.idx} {task.alg:<28} běh {task.run:2d}: chyba {r['err']:.4g}, "
                  f"ohodnocení {r['fes']}, {r['seconds']:.0f} s, zbývá cca {eta / 60:.0f} min", flush=True)
        pool.close()
    except KeyboardInterrupt:
        pool.terminate()
        print("\nPřerušeno. Hotové běhy jsou uložené, po novém spuštění se naváže.", flush=True)
        raise SystemExit(1)
    pool.join()


def collect_results(store, instances, n_runs, budgets):
    results = {}
    for idx in instances:
        results[f"f{idx}"] = {}
        for alg in COMPARED:
            if len(store.completed_runs(idx, alg, n_runs, budgets[idx])) < n_runs:
                return None
            results[f"f{idx}"][alg] = [store.load(idx, alg, run) for run in range(n_runs)]
    return results


def run_experiment(instances, n_runs, maxfes, out_dir, jobs, max_seconds):
    deadline = time.time() + max_seconds if max_seconds else float("inf")
    budgets = instance_budgets(instances, maxfes)
    store = ResultStore(out_dir, FOLDER_NAMES)
    completed = {(idx, alg): store.completed_runs(idx, alg, n_runs, budgets[idx])
                 for idx in instances for alg in COMPARED}

    tasks = pending_tasks(completed, instances, n_runs, budgets, deadline)
    total = len(instances) * len(COMPARED) * n_runs
    print(f"Hotovo {total - len(tasks)} z {total} běhů, zbývá {len(tasks)}. Počet procesů: {jobs}", flush=True)
    if tasks:
        run_tasks(tasks, jobs, store)
    return collect_results(store, instances, n_runs, budgets)


def main():
    parser = argparse.ArgumentParser(description="Porovnání 10 algoritmů na instancích GNBG")
    parser.add_argument("--runs", type=int, default=N_RUNS, help="počet běhů na kombinaci algoritmus-instance")
    parser.add_argument("--maxfes", type=int, default=None, help="vlastní rozpočet (výchozí je MaxEvals z instance)")
    parser.add_argument("--out-dir", default="results", help="složka pro výsledky")
    parser.add_argument("--jobs", type=int, default=os.cpu_count(), help="počet paralelních procesů")
    parser.add_argument("--max-seconds", type=float, default=None,
                        help="po uplynutí tohoto času se nezačínají nové běhy (po novém spuštění se naváže)")
    args = parser.parse_args()

    os.makedirs(args.out_dir, exist_ok=True)
    print(f"Spouštím srovnání na GNBG instancích {SELECTED_INSTANCES}: {len(COMPARED)} algoritmů, "
          f"{args.runs} běhů, práh {THRESHOLD:g}")
    results = run_experiment(SELECTED_INSTANCES, args.runs, args.maxfes, args.out_dir, max(1, args.jobs),
                             args.max_seconds)
    if results is None:
        print("\nVýpočet ještě není dokončen. Spusťte program znovu, naváže se.")
        return
    print_stats(results, COMPARED)
    save_stats(results, args.out_dir, COMPARED, THRESHOLD)
    plot_convergence(results, args.out_dir, COMPARED, FAMILY_OF)
    print(f"\nHotovo. Výsledky a grafy byly uloženy do složky '{args.out_dir}/'.")


if __name__ == "__main__":
    main()
