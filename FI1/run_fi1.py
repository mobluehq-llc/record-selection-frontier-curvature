"""F-I1 runner (see FI1/PLAN.md). Usage: TOPJ_STAGE=<stage dir> python run_fi1.py OUTDIR"""
import os, sys, json, math, time
os.environ.setdefault('OMP_NUM_THREADS', '1'); os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'topj'))
import numpy as np
from scipy import stats
from multiprocessing import Pool
from topj_common import metr, epoch_all, quad_w
REPS = 20000; BATCH = 2000; NPROC = 4
ARM1 = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'topj', 'results', 'arm1_results.json')
FLAG = {'TriviaQA', 'Winogrande'}


def fit_F(y, rec, tc):
    w = rec.astype(float); n = w.sum(1)
    S = [(w * tc ** k).sum(1) for k in range(5)]; T = [(w * y * tc ** k).sum(1) for k in range(3)]
    A = np.stack([np.stack([S[0], S[1], S[2]], 1), np.stack([S[1], S[2], S[3]], 1), np.stack([S[2], S[3], S[4]], 1)], 1)
    b = np.stack(T, 1); det = np.linalg.det(A); ok = (n >= 4) & (np.abs(det) > 1e-9)
    Ai = np.where(ok[:, None, None], A, np.eye(3)); beta = np.linalg.solve(Ai, b[..., None])[..., 0]
    X = np.stack([np.ones_like(tc), tc, tc * tc], -1)
    res = y - (X * beta[:, None, :]).sum(-1); ssr = (w * res * res).sum(1)
    df = np.maximum(n - 3, 1); s2 = ssr / df
    v22 = np.linalg.inv(Ai)[:, 2, 2]; t2 = beta[:, 2] ** 2 / np.maximum(s2 * v22, 1e-300)
    p = stats.f.sf(t2, 1, df)
    return beta[:, 2], ok, p


def noise(rng, scen, shape):
    z = rng.standard_normal(shape)
    if scen == 1:
        z = rng.standard_t(4, shape) / math.sqrt(2.0)
    return z


def run_cell(args):
    idx, name, t, c0, r, sig, scen, kind = args   # kind 0 null, 1 planted rr=2
    T = float(t.max() - t.min()); tc = t - t.mean(); q = r / (3 * T)
    sg = sig * (0.5 if scen == 2 else 1.0); out = []
    for blk in range(REPS // BATCH):
        if scen == 0 and kind == 0: rng = np.random.default_rng(np.random.SeedSequence([41, 10000 + idx, blk]))
        else: rng = np.random.default_rng(np.random.SeedSequence([42, scen, 10000 + idx, blk, kind]))
        mean = c0 + r * t[None, :] + (q * (tc[None, :] ** 2 + 0 * t[None, :]) if kind == 1 else 0.0)
        e = noise(rng, scen, (BATCH, len(t)))
        y = mean + sg * e
        cm = np.maximum.accumulate(y, 1); rec = np.ones_like(y, bool); rec[:, 1:] = y[:, 1:] > cm[:, :-1]
        be, ok, p = fit_F(y, rec, np.broadcast_to(tc, y.shape))
        out.append((be[ok], p[ok], int((~ok).sum())))
    be = np.concatenate([o[0] for o in out]); p = np.concatenate([o[1] for o in out]); bad = sum(o[2] for o in out)
    m = float(be.mean()); se = float(be.std(ddof=1) / math.sqrt(len(be)))
    return dict(idx=idx, name=name, scen=scen, kind=kind, mean=m, se=se, nvalid=len(be), ninvalid=bad,
                up=float(((be > 0) & (p < .05)).mean()), down=float(((be < 0) & (p < .05)).mean()), q_true=q if kind else 0.0,
                recovered=(m / q) if kind else None,
                sign='TIE' if abs(m) <= 2 * se else ('+' if m > 0 else '-'))


def main(outdir):
    os.makedirs(outdir, exist_ok=True); t0 = time.time()
    series = [metr('1.0'), metr('1.1')] + epoch_all()
    A1 = {p['name']: p for p in json.load(open(ARM1))['placement']}
    meta = []; jobs = []
    for idx, s in enumerate(series):
        t, y = s['t'], s['y']; n = len(y); T = float(t.max() - t.min())
        Xm = np.stack([np.ones(n), t], 1); coef = np.linalg.lstsq(Xm, y, rcond=None)[0]
        sig = float(math.sqrt(((y - Xm @ coef) ** 2).sum() / (n - 2))); r = float(coef[1])
        a = A1[s['name']]
        assert n == a['n'] and abs(r - a['r']) < 1e-6 and abs(sig - a['sigma']) < 1e-6, f"G0 MISMATCH {s['name']}"
        w = quad_w(t); cse = sig * float(np.sqrt((w ** 2).sum()))
        meta.append(dict(idx=idx, name=s['name'], n=n, T=T, r=r, sigma=sig, x=r * T / sig, allmodel_curv_se=cse, flagged=s['name'] in FLAG, arm1_sim_mean=a['sim_mean'], arm1_sim_se=a['sim_se']))
        for scen in (0, 1, 2):
            for kind in (0, 1): jobs.append((idx, s['name'], t, float(coef[0]), r, sig, scen, kind))
    print('G0 ok, 24 series', flush=True)
    with Pool(NPROC) as P: res = P.map(run_cell, jobs, chunksize=1)
    json.dump(dict(meta=meta, cells=res, runtime_s=time.time() - t0), open(os.path.join(outdir, 'fi1_results.json'), 'w'), indent=1)
    print('done', time.time() - t0)


if __name__ == '__main__':
    main(sys.argv[1])
