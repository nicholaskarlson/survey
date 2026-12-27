"""F11 independent NumPy route using finite-frame moments and matrix cells."""
import csv
from pathlib import Path
import numpy as np

def compute(root):
    with (Path(root)/'data/toy/nonprobability_eight.csv').open(newline='') as stream:
        data=list(csv.DictReader(stream))
    if [r['id'] for r in data]!=[f'{group}{i}' for group in 'AB' for i in range(1,5)] or \
       [r['group'] for r in data]!=list('AAAABBBB') or len(data)!=8:
        raise ValueError('F11 key order changed')
    y=np.asarray([int(r['y']) for r in data],dtype=float)
    g=np.asarray([r['group'] for r in data]);N=len(y)
    matrix=np.asarray([[int(r['high']),int(r['balanced'])] for r in data],dtype=float)
    if not np.array_equal(matrix.sum(axis=0),[4,4]):raise ValueError('F11 selection size changed')
    mu=float(y.mean());sigma=float(np.std(y,ddof=0));cases=[]
    for name,k in (('high',0),('balanced',1)):
        R=matrix[:,k];n=int(R.sum());f=n/N
        selected=R==1;ave=float(np.mean(y[selected]))
        cov=float(np.mean((R-f)*(y-mu)))
        rho=cov/(np.std(R,ddof=0)*sigma)
        counts=[int(np.dot(R,g==group)) for group in ('A','B')]
        if min(counts)==0:raise ValueError('F11 empty group')
        factors=[int(sum(g==group))/count for group,count in zip(('A','B'),counts)]
        calibrated=float(sum(np.dot(R*(g==group),y)*v for group,v in zip(('A','B'),factors))/N)
        low=float((sum(y[selected])+(N-n)*min(y))/N)
        high=float((sum(y[selected])+(N-n)*max(y))/N)
        cases.append(dict(case=name,n=n,group_a=counts[0],group_b=counts[1],
            factor_a=factors[0],factor_b=factors[1],observed_sum=float(sum(y[selected])),
            observed_mean=ave,calibrated_mean=calibrated,actual_error=ave-mu,
            finite_cov=cov,ddc=float(rho),identity_error=float(rho*np.sqrt((N-n)/n)*sigma),
            conditional_lower=low,conditional_upper=high))
    high_R=matrix[:,0];balanced_R=matrix[:,1]
    vals=dict(frame=N,group_a=int(sum(g=='A')),group_b=int(sum(g=='B')),
        frame_mean=mu,frame_sd=sigma,y_min=float(min(y)),y_max=float(max(y)),
        observed_fraction=float(sum(high_R)/N),high_missing_mean=float(np.mean(y[high_R==0])),
        balanced_missing_mean=float(np.mean(y[balanced_R==0])),
        high_missing_delta=float(np.mean(y[high_R==0])-cases[0]['observed_mean']),
        high_neutral_assignment=cases[0]['observed_mean'],
        high_delta_recovery=mu-cases[0]['observed_mean'],
        bound_width=cases[0]['conditional_upper']-cases[0]['conditional_lower'],
        data_defect_formula_factor=float(np.sqrt((N-sum(high_R))/sum(high_R))),
        naive_iid_se=float(np.std(y[high_R==1],ddof=1)/np.sqrt(sum(high_R))))
    return vals,cases
