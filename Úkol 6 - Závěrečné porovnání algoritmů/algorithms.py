import struct
import numpy as np

# Výchozí nastavení
MAXFES = 10000
N_RUNS = 10
SEED = 42


# GENETICKÝ ALGORITMUS
def _decode_ieee754(bits, lb, ub):
    if len(bits) < 32:
        return float(0.5 * (lb + ub))
    bit_str = "".join(str(int(b)) for b in bits[:32])
    int_val = int(bit_str, 2)
    val = struct.unpack("!f", struct.pack("!I", int_val))[0]
    val = np.nan_to_num(val, nan=0.0, posinf=ub, neginf=lb)
    return float(np.clip(val, lb, ub))


def _decode_fixed_point(bits, lb, ub):
    if len(bits) < 32:
        return float(0.5 * (lb + ub))
    b = [int(x) for x in bits[:32]]
    sign = -1 if b[0] == 1 else 1
    int_val = int("".join(str(x) for x in b[1:11]), 2)
    frac_val = int("".join(str(x) for x in b[11:32]), 2) / (2 ** 21)
    return float(np.clip(sign * (int_val + frac_val), lb, ub))


def _decode_bcd(bits, lb, ub):
    if len(bits) < 32:
        return float(0.5 * (lb + ub))
    b = [int(x) for x in bits[:32]]
    val = 0
    for i in range(8):
        digit_bits = b[i * 4 : (i + 1) * 4]
        digit = min(int("".join(str(x) for x in digit_bits), 2), 9)
        val = val * 10 + digit
    return float(lb + (val / 99999999.0) * (ub - lb))


def _rank_selection_min(pop, fitnesses, rng):
    ranks = np.argsort(np.argsort(fitnesses)[::-1]) + 1
    probs = ranks / np.sum(ranks)
    idx = rng.choice(len(pop), p=probs)
    return pop[idx]


def _crossover(p1, p2, rng):
    if len(p1) < 2:
        return p1.copy(), p2.copy()
    pt = int(rng.integers(1, len(p1)))
    c1 = np.concatenate([p1[:pt], p2[pt:]])
    c2 = np.concatenate([p2[:pt], p1[pt:]])
    return c1, c2


def _mutate_binary(ind, mut_prob, rng):
    mask = rng.random(len(ind)) < mut_prob
    ind = ind.copy()
    ind[mask] = 1 - ind[mask]
    return ind


def _mutate_real(ind, mut_prob, lb, ub, mut_type, sigma, rng):
    ind = ind.copy()
    for i in range(len(ind)):
        if rng.random() < mut_prob:
            if mut_type == "gaussian":
                ind[i] += rng.normal(0.0, sigma)
            elif mut_type == "uniform":
                ind[i] = rng.uniform(lb, ub)
    return np.clip(ind, lb, ub)


def ga_run(func, lb, ub, dim, rng, maxfes=MAXFES, pop_size=50, elitism_ratio=0.1,
           v_type="real", encoding="ieee", mut_type="gaussian", sigma_rel=0.1, mut_prob=None):
    dim = int(dim)
    maxfes = int(maxfes)
    pop_size = int(pop_size)

    lb_arr = np.asarray(lb, dtype=float)
    ub_arr = np.asarray(ub, dtype=float)
    lb_s = float(np.min(lb_arr))
    ub_s = float(np.max(ub_arr))

    if v_type == "binary":
        bits_per_dim = 32
        total_bits = dim * bits_per_dim
        pop = rng.integers(0, 2, size=(pop_size, total_bits))
        pm = (1.0 / total_bits) if mut_prob is None else float(mut_prob)
        sigma = 0.0
    else:
        pop = rng.uniform(lb_arr, ub_arr, size=(pop_size, dim))
        pm = (1.0 / dim) if mut_prob is None else float(mut_prob)
        sigma = (ub_s - lb_s) * sigma_rel

    def evaluate_batch(population):
        if v_type == "binary":
            real_pop = np.zeros((len(population), dim), dtype=float)
            for r_idx, ind in enumerate(population):
                for d in range(dim):
                    bits = ind[d * 32 : (d + 1) * 32]
                    if encoding == "ieee":
                        real_pop[r_idx, d] = _decode_ieee754(bits, lb_s, ub_s)
                    elif encoding == "fixed":
                        real_pop[r_idx, d] = _decode_fixed_point(bits, lb_s, ub_s)
                    elif encoding == "bcd":
                        real_pop[r_idx, d] = _decode_bcd(bits, lb_s, ub_s)
            return np.asarray(func(real_pop), dtype=float)
        return np.asarray(func(population), dtype=float)

    init_n = min(pop_size, maxfes)
    fitnesses = evaluate_batch(pop[:init_n])
    fes = init_n
    num_elite = max(1, int(pop_size * elitism_ratio))

    best_overall = float(np.min(fitnesses))
    hist_evals = [fes]
    hist_best = [best_overall]

    while fes < maxfes:
        sort_idx = np.argsort(fitnesses)
        pop = pop[sort_idx]
        fitnesses = fitnesses[sort_idx]

        new_pop = [pop[i].copy() for i in range(min(num_elite, len(pop)))]
        while len(new_pop) < pop_size:
            p1 = _rank_selection_min(pop, fitnesses, rng)
            p2 = _rank_selection_min(pop, fitnesses, rng)
            c1, c2 = _crossover(p1, p2, rng)
            if v_type == "binary":
                c1 = _mutate_binary(c1, pm, rng)
                c2 = _mutate_binary(c2, pm, rng)
            else:
                c1 = _mutate_real(c1, pm, lb_arr, ub_arr, mut_type, sigma, rng)
                c2 = _mutate_real(c2, pm, lb_arr, ub_arr, mut_type, sigma, rng)
            new_pop.append(c1)
            if len(new_pop) < pop_size:
                new_pop.append(c2)

        pop = np.asarray(new_pop)
        num_to_eval = min(pop_size - num_elite, maxfes - fes)
        if num_to_eval <= 0:
            break

        new_fit = evaluate_batch(pop[num_elite : num_elite + num_to_eval])
        fitnesses = np.concatenate([fitnesses[:num_elite], new_fit])
        fes += num_to_eval

        current_best = float(np.min(fitnesses))
        if current_best < best_overall:
            best_overall = current_best

        hist_evals.append(fes)
        hist_best.append(best_overall)

    return {"evals": np.asarray(hist_evals), "best": np.asarray(hist_best)}


# DIFERENCIÁLNÍ EVOLUCE
def _pick_distinct(rng, n, np_size, k, targets):
    r = rng.random((n, np_size))
    r[np.arange(n), targets] = np.inf
    return np.argsort(r, axis=1)[:, :k]


def de_run(func, lb, ub, dim, rng, maxfes=MAXFES, strategy="rand1", np_size=30,
           f_de=0.5, cr_const=0.8, f_init=0.5, cr_init=0.9,
           f_low=0.1, f_up=0.9, tau1=0.1, tau2=0.1, pop0=None):
    dim = int(dim)
    maxfes = int(maxfes)
    np_size = int(np_size)

    lb_arr = np.asarray(lb, dtype=float)
    ub_arr = np.asarray(ub, dtype=float)
    pop = rng.uniform(lb_arr, ub_arr, (np_size, dim)) if pop0 is None else pop0.copy()

    init_n = min(np_size, maxfes)
    fit = np.asarray(func(pop[:init_n]), dtype=float)
    fes = init_n

    F = np.full(np_size, f_init if strategy == "jde" else f_de)
    CR = np.full(np_size, cr_init if strategy == "jde" else cr_const)

    best_overall = float(np.min(fit))
    hist_evals = [fes]
    hist_best = [best_overall]

    while fes < maxfes:
        n = min(np_size, maxfes - fes)
        targets = np.arange(np_size) if n == np_size else rng.permutation(np_size)[:n]

        if strategy == "jde":
            F_try = np.where(rng.random(n) < tau1, f_low + rng.random(n) * (f_up - f_low), F[targets])
            CR_try = np.where(rng.random(n) < tau2, rng.random(n), CR[targets])
        else:
            F_try, CR_try = F[targets], CR[targets]

        if strategy == "best1":
            r = _pick_distinct(rng, n, np_size, 2, targets)
            best_idx = int(np.argmin(fit))
            v = pop[best_idx] + F_try[:, None] * (pop[r[:, 0]] - pop[r[:, 1]])
        else:
            r = _pick_distinct(rng, n, np_size, 3, targets)
            v = pop[r[:, 0]] + F_try[:, None] * (pop[r[:, 1]] - pop[r[:, 2]])

        mask = rng.random((n, dim)) < CR_try[:, None]
        mask[np.arange(n), rng.integers(0, dim, n)] = True
        u = np.where(mask, v, pop[targets])

        out = (u < lb_arr) | (u > ub_arr)
        u = np.where(out, lb_arr + rng.random(u.shape) * (ub_arr - lb_arr), u)

        fu = np.asarray(func(u), dtype=float)
        fes += n

        better = fu <= fit[targets]
        win = targets[better]
        pop[win] = u[better]
        fit[win] = fu[better]
        if strategy == "jde":
            F[win] = F_try[better]
            CR[win] = CR_try[better]

        best_overall = min(best_overall, float(np.min(fit)))
        hist_evals.append(fes)
        hist_best.append(best_overall)

    return {"evals": np.asarray(hist_evals), "best": np.asarray(hist_best)}


# PARTICLE SWARM OPTIMIZATION
def _ring_neighbors(np_size, n):
    offsets = np.arange(-n, n + 1)
    return (np.arange(np_size)[:, None] + offsets[None, :]) % np_size


def pso_run(func, lb, ub, dim, rng, maxfes=MAXFES, np_size=30, w_start=0.7, w_end=0.7,
            c1=1.49618, c2=1.49618, topology="global", vmax_ratio=0.2, ring_n=3, pop0=None):
    dim = int(dim)
    maxfes = int(maxfes)
    np_size = int(np_size)

    lb_arr = np.asarray(lb, dtype=float)
    ub_arr = np.asarray(ub, dtype=float)
    vmax = vmax_ratio * (ub_arr - lb_arr)

    x = rng.uniform(lb_arr, ub_arr, (np_size, dim)) if pop0 is None else pop0.copy()
    v = np.zeros_like(x)
    pbest_x = x.copy()

    init_n = min(np_size, maxfes)
    pbest_f = np.asarray(func(x[:init_n]), dtype=float)
    fes = init_n

    nbr = _ring_neighbors(np_size, ring_n) if topology == "ring" else None
    best_overall = float(np.min(pbest_f))
    hist_evals = [fes]
    hist_best = [best_overall]

    n_iter = 0
    max_iter = 50 * int(np.ceil(maxfes / max(1, np_size)))

    while fes < maxfes and n_iter < max_iter:
        n_iter += 1
        w = w_start - (w_start - w_end) * (fes / maxfes)

        if nbr is None:
            social = pbest_x[int(np.argmin(pbest_f))][None, :]
        else:
            social = pbest_x[nbr[np.arange(np_size), np.argmin(pbest_f[nbr], axis=1)]]

        r1 = rng.random((np_size, dim))
        r2 = rng.random((np_size, dim))
        v = w * v + c1 * r1 * (pbest_x - x) + c2 * r2 * (social - x)
        v = np.clip(v, -vmax, vmax)
        x = x + v

        inside = np.all((x >= lb_arr) & (x <= ub_arr), axis=1)
        idx = np.flatnonzero(inside)[: maxfes - fes]
        if idx.size:
            f = np.asarray(func(x[idx]), dtype=float)
            fes += idx.size
            better = f < pbest_f[idx]
            win = idx[better]
            pbest_x[win] = x[win]
            pbest_f[win] = f[better]

        best_overall = min(best_overall, float(np.min(pbest_f)))
        hist_evals.append(fes)
        hist_best.append(best_overall)

    return {"evals": np.asarray(hist_evals), "best": np.asarray(hist_best)}


# SOMA
def _migration_pairs(strategy, fit, np_size, rng):
    idx = np.arange(np_size)
    if strategy == "atb":
        leader = int(np.argmin(fit))
        ind = idx[idx != leader]
        return ind, np.full(len(ind), leader)
    if strategy == "atr":
        return idx, (idx + rng.integers(1, np_size, np_size)) % np_size
    ind = np.repeat(idx, np_size - 1)
    return ind, (ind + np.tile(np.arange(1, np_size), np_size)) % np_size


def soma_run(func, lb, ub, dim, rng, maxfes=MAXFES, strategy="atb", np_size=10,
             path_length=3.0, step=0.11, prt=0.1, pop0=None):
    dim = int(dim)
    maxfes = int(maxfes)
    np_size = int(np_size)

    lb_arr = np.asarray(lb, dtype=float)
    ub_arr = np.asarray(ub, dtype=float)
    pop = rng.uniform(lb_arr, ub_arr, (np_size, dim)) if pop0 is None else pop0.copy()

    t = np.arange(step, path_length + 1e-9, step)
    n_steps = len(t)

    init_n = min(np_size, maxfes)
    fit = np.asarray(func(pop[:init_n]), dtype=float)
    fes = init_n

    hist_best = np.empty(maxfes, dtype=float)
    hist_best[:init_n] = np.minimum.accumulate(fit)

    while fes < maxfes:
        ind, tgt = _migration_pairs(strategy, fit, np_size, rng)
        budget = maxfes - fes
        n_pairs = min(len(ind), -(-budget // n_steps))
        ind, tgt = ind[:n_pairs], tgt[:n_pairs]

        mask = rng.random((n_pairs, dim)) < prt
        mask[np.arange(n_pairs), rng.integers(0, dim, n_pairs)] = True

        start, target = pop[ind], pop[tgt]
        cand = start[:, None, :] + (target - start)[:, None, :] * t[None, :, None] * mask[:, None, :]
        out = (cand < lb_arr) | (cand > ub_arr)
        cand = np.where(out, lb_arr + rng.random(cand.shape) * (ub_arr - lb_arr), cand)

        flat = cand.reshape(-1, dim)[:budget]
        f_flat = np.asarray(func(flat), dtype=float)
        prev_best = hist_best[fes - 1]
        hist_best[fes : fes + len(flat)] = np.minimum.accumulate(np.minimum(f_flat, prev_best))
        fes += len(flat)

        f = np.full(n_pairs * n_steps, np.inf)
        f[: len(flat)] = f_flat
        f = f.reshape(n_pairs, n_steps)

        k = f.argmin(axis=1)
        pair_f = f[np.arange(n_pairs), k]
        pair_x = cand[np.arange(n_pairs), k]
        best_f = np.full(np_size, np.inf)
        np.minimum.at(best_f, ind, pair_f)
        improved = (pair_f == best_f[ind]) & (pair_f < fit[ind])
        pop[ind[improved]] = pair_x[improved]
        fit[ind[improved]] = pair_f[improved]

    return {"evals": np.arange(1, fes + 1), "best": hist_best[:fes]}


# REGISTRY ALGORITMŮ PRO SROVNÁNÍ
ALGORITHMS = {
    "GA: Binary IEEE 754": lambda f, lb, ub, d, rng, maxfes: ga_run(
        f, lb, ub, d, rng, maxfes=maxfes, v_type="binary", encoding="ieee"
    ),
    "GA: Binary Fixed-Point": lambda f, lb, ub, d, rng, maxfes: ga_run(
        f, lb, ub, d, rng, maxfes=maxfes, v_type="binary", encoding="fixed"
    ),
    "GA: Binary BCD": lambda f, lb, ub, d, rng, maxfes: ga_run(
        f, lb, ub, d, rng, maxfes=maxfes, v_type="binary", encoding="bcd"
    ),
    "GA: Real Gauss Mut.": lambda f, lb, ub, d, rng, maxfes: ga_run(
        f, lb, ub, d, rng, maxfes=maxfes, v_type="real", mut_type="gaussian"
    ),
    "GA: Real Uniform Mut.": lambda f, lb, ub, d, rng, maxfes: ga_run(
        f, lb, ub, d, rng, maxfes=maxfes, v_type="real", mut_type="uniform"
    ),
    "DE/rand/1/bin": lambda f, lb, ub, d, rng, maxfes: de_run(
        f, lb, ub, d, rng, maxfes=maxfes, strategy="rand1"
    ),
    "DE/best/1/bin": lambda f, lb, ub, d, rng, maxfes: de_run(
        f, lb, ub, d, rng, maxfes=maxfes, strategy="best1"
    ),
    "jDE": lambda f, lb, ub, d, rng, maxfes: de_run(
        f, lb, ub, d, rng, maxfes=maxfes, strategy="jde"
    ),
    "PSO: w 0.8->0.3, c=2, star": lambda f, lb, ub, d, rng, maxfes: pso_run(
        f, lb, ub, d, rng, maxfes=maxfes, w_start=0.8, w_end=0.3, c1=2.0, c2=2.0, topology="global"
    ),
    "PSO: w=0.7, c=1.496, star": lambda f, lb, ub, d, rng, maxfes: pso_run(
        f, lb, ub, d, rng, maxfes=maxfes, w_start=0.7, w_end=0.7, c1=1.49618, c2=1.49618, topology="global"
    ),
    "PSO: w=0.7, c=1.496, ring": lambda f, lb, ub, d, rng, maxfes: pso_run(
        f, lb, ub, d, rng, maxfes=maxfes, w_start=0.7, w_end=0.7, c1=1.49618, c2=1.49618, topology="ring"
    ),
    "SOMA: All-To-Random": lambda f, lb, ub, d, rng, maxfes: soma_run(
        f, lb, ub, d, rng, maxfes=maxfes, strategy="atr"
    ),
    "SOMA: All-To-Best": lambda f, lb, ub, d, rng, maxfes: soma_run(
        f, lb, ub, d, rng, maxfes=maxfes, strategy="atb"
    ),
    "SOMA: All-To-All": lambda f, lb, ub, d, rng, maxfes: soma_run(
        f, lb, ub, d, rng, maxfes=maxfes, strategy="ata"
    ),
}