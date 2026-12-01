"""F-I1 amendment A1: median beta2 and P(beta2>0) on the null cells (see FI1/PLAN.md). Same cell function as run_fi1.py, returns quantiles."""
import os, sys, json, math
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np
import run_fi1 as R
from multiprocessing import Pool
from topj_common import metr, epoch_all


def cell(args):
    idx, name, t, c0, r, sig, scen = args
    tc = t - t.mean(); sg = sig * (0.5 if scen == 2 else 1.0); out = []
    for blk in range(R.REPS // R.BATCH):
        if scen == 0: rng = np.random.default_rng(np.random.SeedSequence([41, 10000 + idx, blk]))
        else: rng = np.random.default_rng(np.random.SeedSequence([42, scen, 10000 + idx, blk, 0]))
        y = c0 + r * t[None, :] + sg * R.noise(rng, scen, (R.BATCH, len(t)))
        cm = np.maximum.accumulate(y, 1); rec = np.ones_like(y, bool); rec[:, 1:] = y[:, 1:] > cm[:, :-1]
        be, ok, p = R.fit_F(y, rec, np.broadcast_to(tc, y.shape)); out.append(be[ok])
    be = np.concatenate(out)
    return dict(idx=idx, name=name, scen=scen, mean=float(be.mean()), median=float(np.median(be)), p_pos=float((be > 0).mean()),
                q05=float(np.quantile(be, .05)), q95=float(np.quantile(be, .95)), n=len(be))


if __name__ == '__main__':
    series = [metr('1.0'), metr('1.1')] + epoch_all(); jobs = []
    for idx, s in enumerate(series):
        t, y = s['t'], s['y']; n = len(y); X = np.stack([np.ones(n), t], 1); c = np.linalg.lstsq(X, y, rcond=None)[0]
        sig = float(math.sqrt(((y - X @ c) ** 2).sum() / (n - 2)))
        for sc in (0, 1, 2): jobs.append((idx, s['name'], t, float(c[0]), float(c[1]), sig, sc))
    with Pool(4) as P: res = P.map(cell, jobs, chunksize=1)
    json.dump(res, open(os.path.join(sys.argv[1], 'fi1_median.json'), 'w'), indent=1); print('done')
