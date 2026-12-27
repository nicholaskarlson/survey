"""F11 fixed nonprobability selections; population correlation is audit-only."""
import csv,math
from pathlib import Path
FIELDS=('id','group','y','high','balanced')
EXPECTED=[('A1','A',1,0,1),('A2','A',2,0,0),('A3','A',3,1,0),('A4','A',4,1,1),
          ('B1','B',5,0,1),('B2','B',6,0,0),('B3','B',7,1,0),('B4','B',8,1,1)]
def read_source(path):
    with Path(path).open(newline='') as stream:
        reader=csv.DictReader(stream)
        if tuple(reader.fieldnames or ())!=FIELDS:raise ValueError('F11 schema changed')
        values=[(r['id'],r['group'],int(r['y']),int(r['high']),int(r['balanced'])) for r in reader]
    if values!=EXPECTED:raise ValueError('F11 frame or construction changed')
    return values

def compute(root):
    people=read_source(Path(root)/'data/toy/nonprobability_eight.csv')
    N=len(people);mu=sum(r[2] for r in people)/N
    # Uniform-index finite-population SD: divisor N; not sample SD with N-1.
    sigma=math.sqrt(sum((r[2]-mu)**2 for r in people)/N)
    cases=[]
    for name,index in (('high',3),('balanced',4)):
        found=[r for r in people if r[index]==1];n=len(found);f=n/N
        if n in (0,N) or sigma==0:raise ValueError('F11 correlation undefined')
        ave=sum(r[2] for r in found)/n
        covariance=sum((r[index]-f)*(r[2]-mu) for r in people)/N
        rho=covariance/(math.sqrt(f*(1-f))*sigma)
        ident=rho*math.sqrt((N-n)/n)*sigma
        gcounts=[sum(r[index] for r in people if r[1]==g) for g in ('A','B')]
        if min(gcounts)==0:raise ValueError('F11 empty calibration cell')
        factors=[sum(r[1]==g for r in people)/c for g,c in zip(('A','B'),gcounts)]
        calibrated=sum(sum(r[2] for r in found if r[1]==g)*factor for g,factor in zip(('A','B'),factors))/N
        minvalue,maxvalue=min(r[2] for r in people),max(r[2] for r in people)
        lowsum=sum(r[2] for r in found)+(N-n)*minvalue
        highsum=sum(r[2] for r in found)+(N-n)*maxvalue
        cases.append(dict(case=name,n=n,group_a=gcounts[0],group_b=gcounts[1],
            factor_a=factors[0],factor_b=factors[1],observed_sum=sum(r[2] for r in found),
            observed_mean=ave,calibrated_mean=calibrated,actual_error=ave-mu,
            finite_cov=covariance,ddc=rho,identity_error=ident,
            conditional_lower=lowsum/N,conditional_upper=highsum/N))
    vals=dict(frame=N,group_a=4,group_b=4,frame_mean=mu,frame_sd=sigma,
        y_min=min(r[2] for r in people),y_max=max(r[2] for r in people),
        observed_fraction=cases[0]['n']/N,
        high_missing_mean=sum(r[2] for r in people if not r[3])/(N-cases[0]['n']),
        balanced_missing_mean=sum(r[2] for r in people if not r[4])/(N-cases[1]['n']),
        high_missing_delta=sum(r[2] for r in people if not r[3])/(N-cases[0]['n'])-cases[0]['observed_mean'],
        high_neutral_assignment=cases[0]['observed_mean'],
        high_delta_recovery=mu-cases[0]['observed_mean'],
        bound_width=cases[0]['conditional_upper']-cases[0]['conditional_lower'],
        data_defect_formula_factor=math.sqrt((N-cases[0]['n'])/cases[0]['n']),
        naive_iid_se=math.sqrt(sum((r[2]-cases[0]['observed_mean'])**2 for r in people if r[3])/(cases[0]['n']-1)/cases[0]['n']))
    return vals,cases
