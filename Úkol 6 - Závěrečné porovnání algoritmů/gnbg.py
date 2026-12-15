import os

import numpy as np
from scipy.io import loadmat

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
GNBG_DIR = os.path.join(SCRIPT_DIR, "GNBG-Python")

THRESHOLD = 1e-8
N_GRID = 1000


# GNBG (Generalized Numerical Benchmark Generator)
class GNBG:
    def __init__(self, MaxEvals, AcceptanceThreshold, Dimension, CompNum, MinCoordinate, MaxCoordinate,
                 CompMinPos, CompSigma, CompH, Mu, Omega, Lambda, RotationMatrix, OptimumValue, OptimumPosition):
        self.MaxEvals = MaxEvals
        self.AcceptanceThreshold = AcceptanceThreshold
        self.Dimension = Dimension
        self.CompNum = CompNum
        self.MinCoordinate = MinCoordinate
        self.MaxCoordinate = MaxCoordinate
        self.CompMinPos = CompMinPos
        self.CompSigma = CompSigma
        self.CompH = CompH
        self.Mu = Mu
        self.Omega = Omega
        self.Lambda = Lambda
        self.RotationMatrix = RotationMatrix
        self.OptimumValue = OptimumValue
        self.OptimumPosition = OptimumPosition
        self.FEhistory = []
        self.FE = 0
        self.AcceptanceReachPoint = np.inf
        self.BestFoundResult = np.inf

    def fitness(self, X):
        if len(X.shape) < 2:
            X = X.reshape(1, -1)
        SolutionNumber = X.shape[0]
        result = np.nan * np.ones(SolutionNumber)
        for jj in range(SolutionNumber):
            x = X[jj, :].reshape(-1, 1)
            f = np.nan * np.ones(self.CompNum)
            for k in range(self.CompNum):
                if len(self.RotationMatrix.shape) == 3:
                    rotation_matrix = self.RotationMatrix[:, :, k]
                else:
                    rotation_matrix = self.RotationMatrix

                a = self.transform((x - self.CompMinPos[k, :].reshape(-1, 1)).T @ rotation_matrix.T,
                                   self.Mu[k, :], self.Omega[k, :])
                b = self.transform(rotation_matrix @ (x - self.CompMinPos[k, :].reshape(-1, 1)),
                                   self.Mu[k, :], self.Omega[k, :])
                val = self.CompSigma[k] + (a @ np.diag(self.CompH[k, :]) @ b) ** self.Lambda[k]
                f[k] = val[0, 0]

            result[jj] = np.min(f)
            if self.FE > (self.MaxEvals - 1):
                return result
            self.FE += 1
            self.FEhistory = np.append(self.FEhistory, result[jj])
            if self.BestFoundResult > result[jj]:
                self.BestFoundResult = result[jj]
            if abs(self.FEhistory[self.FE - 1] - self.OptimumValue) < self.AcceptanceThreshold \
                    and np.isinf(self.AcceptanceReachPoint):
                self.AcceptanceReachPoint = self.FE
        return result

    def transform(self, X, Alpha, Beta):
        Y = X.copy()
        tmp = (X > 0)
        Y[tmp] = np.log(X[tmp])
        Y[tmp] = np.exp(Y[tmp] + Alpha[0] * (np.sin(Beta[0] * Y[tmp]) + np.sin(Beta[1] * Y[tmp])))
        tmp = (X < 0)
        Y[tmp] = np.log(-X[tmp])
        Y[tmp] = -np.exp(Y[tmp] + Alpha[1] * (np.sin(Beta[2] * Y[tmp]) + np.sin(Beta[3] * Y[tmp])))
        return Y


def find_mat(problem_index):
    for folder in (GNBG_DIR, SCRIPT_DIR):
        path = os.path.join(folder, f"f{problem_index}.mat")
        if os.path.isfile(path):
            return path
    raise SystemExit(f"Nenašel jsem f{problem_index}.mat ve složce {GNBG_DIR} ani vedle main.py. "
                     f"Stáhněte soubory .mat z GNBG-Python a dejte je do složky GNBG-Python.")


def load_gnbg_instance(problem_index):
    GNBG_tmp = loadmat(find_mat(problem_index))["GNBG"]

    MaxEvals = np.array([item[0] for item in GNBG_tmp["MaxEvals"].flatten()])[0, 0]
    AcceptanceThreshold = np.array([item[0] for item in GNBG_tmp["AcceptanceThreshold"].flatten()])[0, 0]
    Dimension = np.array([item[0] for item in GNBG_tmp["Dimension"].flatten()])[0, 0]
    CompNum = np.array([item[0] for item in GNBG_tmp["o"].flatten()])[0, 0]
    MinCoordinate = np.array([item[0] for item in GNBG_tmp["MinCoordinate"].flatten()])[0, 0]
    MaxCoordinate = np.array([item[0] for item in GNBG_tmp["MaxCoordinate"].flatten()])[0, 0]
    CompMinPos = np.array(GNBG_tmp["Component_MinimumPosition"][0, 0])
    CompSigma = np.array(GNBG_tmp["ComponentSigma"][0, 0], dtype=np.float64)
    CompH = np.array(GNBG_tmp["Component_H"][0, 0])
    Mu = np.array(GNBG_tmp["Mu"][0, 0])
    Omega = np.array(GNBG_tmp["Omega"][0, 0])
    Lambda = np.array(GNBG_tmp["lambda"][0, 0])
    RotationMatrix = np.array(GNBG_tmp["RotationMatrix"][0, 0])
    OptimumValue = np.array([item[0] for item in GNBG_tmp["OptimumValue"].flatten()])[0, 0]
    OptimumPosition = np.array(GNBG_tmp["OptimumPosition"][0, 0])

    return GNBG(
        MaxEvals, AcceptanceThreshold, Dimension, CompNum,
        MinCoordinate, MaxCoordinate, CompMinPos, CompSigma,
        CompH, Mu, Omega, Lambda, RotationMatrix,
        OptimumValue, OptimumPosition
    )


class FastGNBG:
    def __init__(self, gnbg):
        o, d = int(gnbg.CompNum), int(gnbg.Dimension)
        self.o = o
        self.m = np.asarray(gnbg.CompMinPos, dtype=float).reshape(o, d)
        self.sigma = np.ravel(gnbg.CompSigma).astype(float)
        self.H = np.asarray(gnbg.CompH, dtype=float).reshape(o, d)
        self.mu = np.asarray(gnbg.Mu, dtype=float).reshape(o, 2)
        self.omega = np.asarray(gnbg.Omega, dtype=float).reshape(o, 4)
        self.lam = np.ravel(gnbg.Lambda).astype(float)
        R = np.asarray(gnbg.RotationMatrix, dtype=float)
        self.R = np.broadcast_to(R, (o, d, d)).copy() if R.ndim == 2 else np.transpose(R, (2, 0, 1))

    @staticmethod
    def transform(z, mu, om):
        pos = z > 0
        a = np.abs(z)
        l = np.log(np.where(a > 0, a, 1.0))
        m = np.where(pos, mu[0], mu[1])
        o1 = np.where(pos, om[0], om[2])
        o2 = np.where(pos, om[1], om[3])
        t = np.exp(l + m * (np.sin(o1 * l) + np.sin(o2 * l)))
        return np.where(pos, t, np.where(z < 0, -t, 0.0))

    def fitness(self, X):
        best = np.full(X.shape[0], np.inf)
        for k in range(self.o):
            z = (X - self.m[k]) @ self.R[k].T
            t = self.transform(z, self.mu[k], self.omega[k])
            s = np.einsum("ij,j,ij->i", t, self.H[k], t)
            best = np.minimum(best, self.sigma[k] + s ** self.lam[k])
        return best


def check_fast_fitness(gnbg):
    fast = FastGNBG(gnbg)
    rng = np.random.default_rng(0)
    X = np.vstack([rng.uniform(gnbg.MinCoordinate, gnbg.MaxCoordinate, (30, gnbg.Dimension)),
                   np.asarray(gnbg.OptimumPosition).reshape(1, -1)])
    ref = gnbg.fitness(X.copy())
    rel = np.max(np.abs(fast.fitness(X) - ref) / np.maximum(1.0, np.abs(ref)))
    if rel > 1e-9:
        raise ValueError(f"rychlá funkce se liší od GNBG.fitness (relativní rozdíl {rel:.2e})")
    return rel


# Obálka účelové funkce pro algoritmy
class StopRun(Exception):
    pass

def eval_grid(maxfes):
    return np.linspace(0, maxfes, N_GRID + 1).astype(int)[1:]


class Objective:
    def __init__(self, gnbg, maxfes):
        self.fast = FastGNBG(gnbg)
        self.opt = float(gnbg.OptimumValue)
        self.maxfes = int(maxfes)
        self.fes = 0
        self.best = np.inf
        self.grid = eval_grid(self.maxfes)
        self.hist = np.full(N_GRID, np.nan)
        self.next_g = 0

    def __call__(self, x):
        X = np.atleast_2d(np.asarray(x, dtype=float))
        k = min(len(X), self.maxfes - self.fes)
        err = np.maximum(self.fast.fitness(X[:k]) - self.opt, 0.0)
        hit = np.flatnonzero(err < THRESHOLD)
        stop = bool(hit.size)
        if stop:
            k = hit[0] + 1
            err = err[:k]
        running = np.minimum.accumulate(np.minimum(err, self.best))
        fes0, fes1 = self.fes, self.fes + k
        g1 = np.searchsorted(self.grid, fes1, side="right")
        if g1 > self.next_g:
            self.hist[self.next_g:g1] = running[self.grid[self.next_g:g1] - fes0 - 1]
            self.next_g = g1
        self.best, self.fes = running[-1], fes1
        if stop or self.fes >= self.maxfes:
            raise StopRun
        return err

    def result(self):
        hist = self.hist.copy()
        hist[self.next_g:] = self.best
        return {"evals": self.grid, "best": hist, "err": float(self.best), "fes": int(self.fes)}
