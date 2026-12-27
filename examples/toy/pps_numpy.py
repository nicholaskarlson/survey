"""Separate NumPy array calculation of the F7 exact design distributions."""
import csv
from pathlib import Path
import numpy as np

def compute(root):
    with (Path(root)/"data/toy/pps_four.csv").open(newline="") as stream:
        reader=csv.DictReader(stream)
        if reader.fieldnames!=["unit","size","y","certainty","marked"]:
            raise ValueError("PPS NumPy source fields changed")
        records=list(reader)
    if len(records)!=4 or [r["unit"] for r in records]!=list("ABCD"):
        raise ValueError("PPS NumPy roster changed")
    sizes=np.array([int(r["size"]) for r in records],dtype=float)
    y=np.array([int(r["y"]) for r in records],dtype=float)
    if not (np.array_equal(sizes,[5,2,3,4]) and np.array_equal(y,[4,2,1,3]) and
            [int(r["certainty"]) for r in records]==[1,0,0,0] and
            [int(r["marked"]) for r in records]==[1,1,0,1]):
        raise ValueError("PPS NumPy outcomes, size or marked draw changed")
    p=sizes[1:]/np.sum(sizes[1:])
    inclusion=2*p
    ij=np.array([[0,1],[0,2],[1,2]],dtype=int)
    probability=np.array([1,3,5],dtype=float)/9
    expansion=y[1:]/inclusion
    estimate=y[0]+np.sum(expansion[ij],axis=1)
    coeff=(np.prod(inclusion[ij],axis=1)-probability)/probability
    vhat=coeff*(expansion[ij[:,0]]-expansion[ij[:,1]])**2
    truth=float(np.sum(y))
    wor=[dict(pair="BCD"[i]+"BCD"[j],prob=float(probability[k]),
              estimate=float(estimate[k]),syg_vhat=float(vhat[k]))
         for k,(i,j) in enumerate(ij)]
    a,b=np.meshgrid(np.arange(3),np.arange(3),indexing="ij")
    i=a.ravel();j=b.ravel()
    wr_probability=p[i]*p[j]
    wr_estimate=y[0]+(y[1:][i]/p[i]+y[1:][j]/p[j])/2
    wr=[dict(draw="BCD"[int(i[k])]+"BCD"[int(j[k])],prob=float(wr_probability[k]),
             estimate=float(wr_estimate[k])) for k in range(9)]
    s={"truth":truth,"size_sum":float(np.sum(sizes[1:])),
       "pi_A":1.0,"pi_B":float(inclusion[0]),"pi_C":float(inclusion[1]),
       "pi_D":float(inclusion[2]),"q_BC":float(probability[0]),
       "q_BD":float(probability[1]),"q_CD":float(probability[2]),
       "wor_draws":len(wor),"wor_mean":float(np.dot(probability,estimate)),
       "wor_variance":float(np.dot(probability,(estimate-truth)**2)),
       "wor_mean_vhat":float(np.dot(probability,vhat)),
       "marked_estimate":float(estimate[1]),"marked_vhat":float(vhat[1]),
       "wr_draws":len(wr),"wr_mean":float(np.dot(wr_probability,wr_estimate)),
       "wr_variance":float(np.dot(wr_probability,(wr_estimate-truth)**2)),
       "wr_repeat_prob":float(np.dot(p,p)),
       "wr_B_inclusion":float(1-(1-p[0])**2),
       "wr_BB_estimate":float(wr_estimate[0]),
       "B_row_sum":float(inclusion[0]+probability[0]+probability[1]),
       "wrong_independent_BD":float(inclusion[0]*inclusion[2]),
       "q_A_BD_coefficient":0.0}
    return s,wor,wr
