import numpy as np
import struct
import pandas as pd
import matplotlib.pyplot as plt


# Optimalizační funkce
def sphere(x):
    return np.sum(x**2)

def schwefel(x):
    return 418.9829 * len(x) - np.sum(x * np.sin(np.sqrt(np.abs(x))))

def rastrigin(x):
    A = 10
    return A * len(x) + np.sum(x**2 - A * np.cos(2 * np.pi * x))

# Dekódovací funkce pro převod do binární reprezentace
def decode_ieee754(bits, bounds):
    lb, ub = bounds
    bit_str = "".join(str(b) for b in bits)
    int_val = int(bit_str, 2)
    val = struct.unpack('!f', struct.pack('!I', int_val))[0]
    val = np.nan_to_num(val, nan=0.0, posinf=ub, neginf=lb)
    return float(np.clip(val, lb, ub))

def decode_fixed_point(bits, bounds):
    lb, ub = bounds
    sign = -1 if bits[0] == 1 else 1
    int_val = int("".join(str(b) for b in bits[1:11]), 2)
    frac_val = int("".join(str(b) for b in bits[11:]), 2) / (2**21)
    val = sign * (int_val + frac_val)
    return np.clip(val, lb, ub)

def decode_bcd(bits, bounds):
    lb, ub = bounds
    val = 0
    for i in range(8):
        digit_bits = bits[i*4 : (i+1)*4]
        digit = int("".join(str(b) for b in digit_bits), 2)
        digit = min(digit, 9)
        val = val * 10 + digit
    mapped_val = lb + (val / 99999999.0) * (ub - lb)
    return mapped_val

# Selekční metody
def rank_selection_min(pop, fitnesses):
    ranks = np.argsort(np.argsort(fitnesses)[::-1]) + 1
    probs = ranks / np.sum(ranks)
    idx = np.random.choice(len(pop), p=probs)
    return pop[idx]

# Genetické operátory
def crossover(p1, p2):
    if len(p1) < 2:
        return p1.copy(), p2.copy()
    pt = np.random.randint(1, len(p1))
    c1 = np.concatenate([p1[:pt], p2[pt:]])
    c2 = np.concatenate([p2[:pt], p1[pt:]])
    return c1, c2

def mutate_binary(ind, mut_prob):
    mask = np.random.rand(len(ind)) < mut_prob
    ind[mask] = 1 - ind[mask]
    return ind

def mutate_real(ind, mut_prob, bounds, mut_type='gaussian', sigma=0.1):
    lb, ub = bounds
    for i in range(len(ind)):
        if np.random.rand() < mut_prob:
            if mut_type == 'gaussian':
                ind[i] += np.random.normal(0, sigma)
            elif mut_type == 'uniform':
                ind[i] = np.random.uniform(lb, ub)
    return np.clip(ind, lb, ub)

# Genetický algoritmus
def genetic_algorithm(D, obj_func, bounds, variant_info, pop_size=50, elitism_ratio=0.1, max_evals=10000):
    v_type = variant_info['type']
    kwargs = variant_info['kwargs']
    
    if v_type == 'binary':
        bits_per_dim = 32
        pop = np.random.randint(2, size=(pop_size, D * bits_per_dim))
        mut_prob = 1.0 / (D * bits_per_dim)
    else:
        lb, ub = bounds
        pop = np.random.uniform(lb, ub, size=(pop_size, D))
        mut_prob = kwargs.get('mut_prob', 1.0 / D)
        sigma = (ub - lb) * kwargs.get('sigma_rel', 0.1)

    def evaluate(population):
        res = []
        for ind in population:
            if v_type == 'binary':
                real_ind = np.zeros(D)
                for d in range(D):
                    bits = ind[d*32 : (d+1)*32]
                    if kwargs['encoding'] == 'ieee': real_ind[d] = decode_ieee754(bits, bounds)
                    elif kwargs['encoding'] == 'fixed': real_ind[d] = decode_fixed_point(bits, bounds)
                    elif kwargs['encoding'] == 'bcd': real_ind[d] = decode_bcd(bits, bounds)
                res.append(obj_func(real_ind))
            else:
                res.append(obj_func(ind))
        return np.array(res)

    fitnesses = evaluate(pop)
    evals = pop_size
    num_elite = max(1, int(pop_size * elitism_ratio))
    
    history_evals = [evals]
    history_best = [np.min(fitnesses)]
    best_overall = np.min(fitnesses)

    while evals < max_evals:
        sort_idx = np.argsort(fitnesses)
        pop = pop[sort_idx]
        fitnesses = fitnesses[sort_idx]
        
        new_pop = [pop[i].copy() for i in range(num_elite)]
            
        while len(new_pop) < pop_size:
            p1 = rank_selection_min(pop, fitnesses)
            p2 = rank_selection_min(pop, fitnesses)
                
            c1, c2 = crossover(p1, p2)
            
            if v_type == 'binary':
                c1 = mutate_binary(c1, mut_prob)
                c2 = mutate_binary(c2, mut_prob)
            else:
                c1 = mutate_real(c1, mut_prob, bounds, kwargs['mut_type'], sigma)
                c2 = mutate_real(c2, mut_prob, bounds, kwargs['mut_type'], sigma)
            
            new_pop.append(c1)
            if len(new_pop) < pop_size:
                new_pop.append(c2)
                
        pop = np.array(new_pop)
        
        num_to_eval = min(pop_size - num_elite, max_evals - evals)
        new_fitnesses = evaluate(pop[num_elite:num_elite + num_to_eval])
        fitnesses[num_elite:num_elite + num_to_eval] = new_fitnesses
            
        evals += num_to_eval
        
        current_best = np.min(fitnesses[:num_elite + num_to_eval])
        if current_best < best_overall:
            best_overall = current_best
            
        history_evals.append(evals)
        history_best.append(best_overall)
        
    return history_evals, history_best, best_overall

def tune_gauss(D, problems, runs, max_evals, sigma_grid, pm_grid):
    rows = []
    for p_name, p_info in problems.items():
        for s in sigma_grid:
            for pm in pm_grid:
                v_info = {'type': 'real',
                          'kwargs': {'mut_type': 'gaussian', 'sigma_rel': s, 'mut_prob': pm}}
                finals = [genetic_algorithm(D, p_info['func'], p_info['bounds'], v_info,
                                            pop_size=50, elitism_ratio=0.1,
                                            max_evals=max_evals)[2]
                          for _ in range(runs)]
                rows.append({'Problém': p_name, 'σ (rel.)': s, 'p_m': pm,
                             'Průměr': np.mean(finals), 'Medián': np.median(finals)})

    df_all = pd.DataFrame(rows)

    def cell(r):
        return f"σ = {r['σ (rel.)']:g}, p_m = {r['p_m']:g}, průměr = {r['Průměr']:.4g}"

    selected = []
    best_cfg = {}
    for p_name in problems:
        sub = df_all[df_all['Problém'] == p_name].sort_values(['Průměr', 'Medián'])
        best, worst = sub.iloc[0], sub.iloc[-1]
        best_cfg[p_name] = {'sigma_rel': float(best['σ (rel.)']), 'mut_prob': float(best['p_m'])}
        selected.append({'Problém': p_name, 'Nejlepší': cell(best), 'Nejhorší': cell(worst)})
    return pd.DataFrame(selected), best_cfg

def summarize(values):
    return {
        'Nejlepší': np.min(values),
        'Nejhorší': np.max(values),
        'Průměr': np.mean(values),
        'Medián': np.median(values),
        'Směrodatná odchylka': np.std(values)
    }

def main():
    np.random.seed(42)

    runs = 10
    D = 10
    max_evals = 10000

    sigma_grid = [0.01, 0.05, 0.1, 0.3]
    pm_grid = [0.1, 0.3, 0.5, 1.0]

    problems = {
        'Sphere': {'func': sphere, 'bounds': (-5.12, 5.12)},
        'Schwefel': {'func': schwefel, 'bounds': (-500.0, 500.0)},
        'Rastrigin': {'func': rastrigin, 'bounds': (-5.12, 5.12)}
    }

    df_tune, best_gauss = tune_gauss(D, problems, runs, max_evals, sigma_grid, pm_grid)
    df_tune.to_csv("ladeni_gauss.csv", index=False, encoding='utf-8-sig', sep=';')
    print("\nLadění Gaussovské mutace - nejlepší a nejhorší kombinace sigma a p_m (dle průměru)")
    print(df_tune.to_markdown(index=False))


    stats = []

    for p_name, p_info in problems.items():
        plt.figure(figsize=(10, 6))

        eval_grid = np.linspace(0, max_evals, 200)

        variants = {
            'Binary: IEEE 754': {'type': 'binary', 'kwargs': {'encoding': 'ieee'}},
            'Binary: Fixed-Point': {'type': 'binary', 'kwargs': {'encoding': 'fixed'}},
            'Binary: BCD': {'type': 'binary', 'kwargs': {'encoding': 'bcd'}},
            'Real: Gauss Mut.': {'type': 'real',
                                 'kwargs': {'mut_type': 'gaussian', **best_gauss[p_name]}},
            'Real: Uniform Mut.': {'type': 'real', 'kwargs': {'mut_type': 'uniform'}}
        }

        for v_name, v_info in variants.items():
            all_interp_best = []
            final_bests = []

            for r in range(runs):
                h_evals, h_best, final_b = genetic_algorithm(
                    D, p_info['func'], p_info['bounds'], v_info,
                    pop_size=50, elitism_ratio=0.1, max_evals=max_evals
                )
                final_bests.append(final_b)
                all_interp_best.append(np.interp(eval_grid, h_evals, h_best))

            mean_bests = np.mean(all_interp_best, axis=0)
            plt.plot(eval_grid, mean_bests, label=f'{v_name}')

            stats.append({'Problém': p_name, 'Algoritmus': v_name, **summarize(final_bests)})

        plt.title(f'Průměrný konvergenční graf ({runs} běhů) - {p_name} (10D)')
        plt.xlabel('Počet ohodnocení účelové funkce')
        plt.ylabel('Průměrná nejlepší hodnota fitness (log)')
        plt.yscale('log')
        plt.legend()
        plt.grid(True)

        filename = f"{p_name.lower()}_graf.png"
        plt.savefig(filename, dpi=300, bbox_inches='tight')

    df_stats = pd.DataFrame(stats)

    csv_filename = "statistiky_ga.csv"
    df_stats.to_csv(csv_filename, index=False, encoding='utf-8-sig', sep=';')
    print("\n" + df_stats.to_markdown(index=False))

if __name__ == "__main__":
    main()
 