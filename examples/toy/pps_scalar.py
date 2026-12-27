"""Exact constructed PPS fixed-size and size-proportional WR designs."""
import csv
import itertools
import math
from pathlib import Path

def load(path):
    with Path(path).open(newline="") as stream:
        reader=csv.DictReader(stream)
        if reader.fieldnames!=["unit","size","y","certainty","marked"]:
            raise ValueError("PPS source columns changed")
        rows=list(reader)
    if [(r["unit"],int(r["size"]),int(r["y"]),int(r["certainty"]),int(r["marked"])) for r in rows]!=[
        ("A",5,4,1,1),("B",2,2,0,1),("C",3,1,0,0),("D",4,3,0,1)]:
        raise ValueError("constructed PPS source or marked pair changed")
    return rows

def compute(root):
    data=load(Path(root)/"data/toy/pps_four.csv")
    sizes={r["unit"]:int(r["size"]) for r in data}
    y={r["unit"]:int(r["y"]) for r in data}
    p={u:sizes[u]/9 for u in "BCD"}
    pi={"A":1,**{u:2*p[u] for u in "BCD"}}
    q={"BC":1/9,"BD":3/9,"CD":5/9}
    truth=math.fsum(y.values())
    wor=[]
    for pair in itertools.combinations("BCD",2):
        key="".join(pair)
        estimate=y["A"]+math.fsum(y[u]/pi[u] for u in pair)
        a,b=pair
        coefficient=(pi[a]*pi[b]-q[key])/q[key]
        vhat=coefficient*(y[a]/pi[a]-y[b]/pi[b])**2
        wor.append(dict(pair=key,prob=q[key],estimate=estimate,syg_vhat=vhat))
    wr=[]
    for a,b in itertools.product("BCD",repeat=2):
        wr.append(dict(draw=a+b,prob=p[a]*p[b],estimate=y["A"]+(y[a]/p[a]+y[b]/p[b])/2))
    mean=math.fsum(r["prob"]*r["estimate"] for r in wor)
    var=math.fsum(r["prob"]*(r["estimate"]-truth)**2 for r in wor)
    summary={
        "truth":truth,"size_sum":math.fsum(sizes[u] for u in "BCD"),
        "pi_A":pi["A"],"pi_B":pi["B"],"pi_C":pi["C"],"pi_D":pi["D"],
        "q_BC":q["BC"],"q_BD":q["BD"],"q_CD":q["CD"],
        "wor_draws":len(wor),"wor_mean":mean,"wor_variance":var,
        "wor_mean_vhat":math.fsum(r["prob"]*r["syg_vhat"] for r in wor),
        "marked_estimate":next(r["estimate"] for r in wor if r["pair"]=="BD"),
        "marked_vhat":next(r["syg_vhat"] for r in wor if r["pair"]=="BD"),
        "wr_draws":len(wr),
        "wr_mean":math.fsum(r["prob"]*r["estimate"] for r in wr),
        "wr_variance":math.fsum(r["prob"]*(r["estimate"]-truth)**2 for r in wr),
        "wr_repeat_prob":math.fsum(p[u]**2 for u in "BCD"),
        "wr_B_inclusion":1-(1-p["B"])**2,
        "wr_BB_estimate":next(r["estimate"] for r in wr if r["draw"]=="BB"),
        "B_row_sum":pi["B"]+q["BC"]+q["BD"],
        "wrong_independent_BD":pi["B"]*pi["D"],
        "q_A_BD_coefficient":0.0,
    }
    return summary,wor,wr
