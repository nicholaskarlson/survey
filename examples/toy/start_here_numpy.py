"""Independent array route for the constructed foundations."""
from pathlib import Path
import numpy as np


def compute(root):
    root = Path(root)
    school = np.genfromtxt(root/"data/toy/school_cells.csv",
                           delimiter=",", names=True, dtype=None, encoding="utf-8")
    frame = np.genfromtxt(root/"data/toy/srs_six.csv",
                          delimiter=",", names=True, dtype=None, encoding="utf-8")
    p = school["population_count"].astype(float)
    m = school["invited_count"].astype(float)
    outcome = school["outcome"].astype(float)
    y = frame["outcome"].astype(float)
    N = y.size
    n = 2
    ix, jx = np.triu_indices(N, k=1)
    means = (y[ix] + y[jx])/2
    # For two values, sample variance with divisor 1 is squared difference / 2.
    vhat = (1 - n/N) * (y[ix]-y[jx])**2 / (2*n)
    wr = (y[:, None] + y[None, :])/2
    mu = np.average(y)
    S2 = np.sum((y-mu)**2)/(N-1)
    rows = [{"sample":f"{int(y[i])},{int(y[j])}",
             "mean":float(a), "vhat":float(b)}
            for i,j,a,b in zip(ix,jx,means,vhat)]
    summary = {
        "school_population": int(np.sum(p)), "school_invited": int(np.sum(m)),
        "school_total": float(np.dot(p,outcome)),
        "school_truth": float(np.average(outcome,weights=p)),
        "school_unweighted": float(np.average(outcome,weights=m)),
        "school_weighted": float(np.average(outcome,weights=m*(p/m))),
        "srs_N": N, "srs_n": n, "srs_samples": len(means), "srs_ordered_wr":wr.size,
        "srs_unit_appearances":int(np.count_nonzero((ix==0)|(jx==0))),
        "specific_pair_appearances":int(np.count_nonzero((ix==0)&(jx==1))),
        "srs_total":float(np.sum(y)), "srs_truth":float(mu), "srs_S2":float(S2),
        "srs_sigma2":float(np.var(y)),
        "pi":n/N, "pair_pi":n*(n-1)/(N*(N-1)),
        "pair_cov":n*(n-1)/(N*(N-1))-(n/N)**2,
        "mean_of_means":float(np.mean(means)),
        "design_var":float(np.var(means)),
        "formula_var":float((1-n/N)*S2/n),
        "mean_vhat":float(np.mean(vhat)),
        "design_sd":float(np.sqrt(np.var(means))),
        "mean_se":float(np.mean(np.sqrt(vhat))),
        "wr_mean":float(np.mean(wr)), "wr_var":float(np.var(wr)),
        "wr_formula_var":float(np.var(y)/n),
        "example_mean":float(means[4]), "example_vhat":float(vhat[4]),
        "example_s2":float((y[0]-y[-1])**2/2),
    }
    return summary, rows
