import numpy as np, pandas as pd
from scipy import stats
def load_rounds(con, game_slug, synthetic=None):
    sql="""SELECT r.*, g.slug game_slug, s.is_synthetic FROM rounds r
      JOIN games g ON g.id=r.game_id JOIN data_sources s ON s.id=r.source_id
      WHERE g.slug=?"""
    if synthetic is not None: sql += f" AND s.is_synthetic={int(synthetic)}"
    sql += " ORDER BY r.occurred_at_utc"
    return pd.read_sql_query(sql, con, params=(game_slug,))
def _runs_test(x):
    med=np.median(x); signs=np.sign(x-med); signs=signs[signs!=0]
    if len(signs)<2: return {"runs":None,"p_value":None}
    runs=1+int(np.sum(signs[1:]!=signs[:-1])); n1=int(np.sum(signs>0)); n2=int(np.sum(signs<0))
    if n1==0 or n2==0: return {"runs":runs,"p_value":None}
    mu=2*n1*n2/(n1+n2)+1; var=(2*n1*n2*(2*n1*n2-n1-n2))/((n1+n2)**2*(n1+n2-1))
    z=(runs-mu)/np.sqrt(var) if var>0 else 0.0
    return {"runs":runs,"z":float(z),"p_value":float(2*stats.norm.sf(abs(z)))}
def summarize(df, survival=0.97):
    m=df["multiplier"].to_numpy(dtype=float); logm=np.log(m)
    out={"n":int(len(m)),"synthetic_share":float(df["is_synthetic"].mean()) if len(df) else None,
      "mean":float(np.mean(m)),"median":float(np.median(m)),
      "quantiles":{str(q):float(np.quantile(m,q)) for q in [0.5,0.75,0.9,0.95,0.99]},
      "share_ge":{str(x):float(np.mean(m>=x)) for x in [1.5,2,5,10]},
      "autocorr_log":{str(l):float(np.corrcoef(logm[:-l],logm[l:])[0,1]) if len(m)>l+2 else None for l in range(1,6)},
      "runs_test":_runs_test(logm)}
    # KS against the synthetic/theoretical CDF F(x)=1-survival/x (x>=1); interpret cautiously.
    cdf=lambda x: np.where(x<1,0.0,1-survival/np.maximum(x,1e-9))
    ks=stats.kstest(m,cdf); out["ks_vs_theoretical"]={"statistic":float(ks.statistic),"p_value":float(ks.pvalue)}
    # Chi-square on fixed bins vs theoretical probabilities.
    edges=[1,1.5,2,3,5,10,np.inf]; obs,_=np.histogram(m,bins=edges)
    surv=lambda x: 1.0 if x<=1 else survival/x
    probs=np.array([surv(edges[i])-surv(edges[i+1]) if np.isfinite(edges[i+1]) else surv(edges[i]) for i in range(len(edges)-1)])
    probs=probs/probs.sum(); exp=probs*len(m)
    chi=stats.chisquare(obs,exp); out["chi_square_bins"]={"observed":obs.tolist(),
      "expected":[float(v) for v in exp],"statistic":float(chi.statistic),"p_value":float(chi.pvalue)}
    if len(df):
        t=pd.to_datetime(df["occurred_at_cairo"])
        out["by_hour_cairo"]=df.assign(hour=t.dt.hour).groupby("hour")["multiplier"].agg(["count","median"]).round(3).to_dict("index")
        out["by_weekday_cairo"]=df.assign(dow=t.dt.dayofweek).groupby("dow")["multiplier"].agg(["count","median"]).round(3).to_dict("index")
    out["multiple_testing_note"]="Many tests inflate false positives; apply Bonferroni/FDR before claiming any pattern."
    return out
