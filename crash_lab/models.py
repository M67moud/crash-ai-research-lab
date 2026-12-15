import numpy as np, pandas as pd
def make_features(df, lags=10):
    m=df["multiplier"].to_numpy(dtype=float); logm=np.log(m)
    t=pd.to_datetime(df["occurred_at_cairo"])
    rows=[]; y=[]; cls=[]
    for i in range(lags,len(m)):
        window=logm[i-lags:i]
        rows.append(list(window[::-1])+[window.mean(),window.std(),
          np.sin(2*np.pi*t.dt.hour.iloc[i]/24),np.cos(2*np.pi*t.dt.hour.iloc[i]/24),
          t.dt.dayofweek.iloc[i]/6])
        y.append(logm[i]); cls.append(int(m[i]>=2.0))
    return np.array(rows),np.array(y),np.array(cls)
def _ridge(X,y,alpha=1.0):
    mu,sd=X.mean(0),X.std(0)+1e-9; Xs=(X-mu)/sd
    A=np.column_stack([np.ones(len(Xs)),Xs])
    w=np.linalg.solve(A.T@A+alpha*np.eye(A.shape[1]),A.T@y)
    return lambda Z: np.column_stack([np.ones(len(Z)),(Z-mu)/sd])@w
def _logistic(X,y,epochs=300,lr=0.1):
    mu,sd=X.mean(0),X.std(0)+1e-9; Xs=(X-mu)/sd
    A=np.column_stack([np.ones(len(Xs)),Xs]); w=np.zeros(A.shape[1])
    for _ in range(epochs):
        p=1/(1+np.exp(-A@w)); w-=lr*(A.T@(p-y)/len(y)+0.001*w)
    return lambda Z: 1/(1+np.exp(-np.column_stack([np.ones(len(Z)),(Z-mu)/sd])@w))
def _reg_metrics(y,pred_log):
    yv,pv=np.exp(y),np.exp(pred_log)
    return {"mae_multiplier":float(np.mean(np.abs(yv-pv))),
            "rmse_multiplier":float(np.sqrt(np.mean((yv-pv)**2))),
            "mae_log":float(np.mean(np.abs(y-pred_log)))}
def _cls_metrics(y,p):
    pred=(p>=0.5).astype(int)
    tp=int(np.sum((pred==1)&(y==1))); fp=int(np.sum((pred==1)&(y==0))); fn=int(np.sum((pred==0)&(y==1)))
    prec=tp/(tp+fp) if tp+fp else 0.0; rec=tp/(tp+fn) if tp+fn else 0.0
    bins=np.quantile(p,np.linspace(0,1,6)); cal=[]
    for i in range(5):
        mask=(p>=bins[i])&(p<=bins[i+1] if i==4 else p<bins[i+1])
        if mask.sum(): cal.append({"bin":i,"n":int(mask.sum()),"mean_pred":float(p[mask].mean()),"actual_rate":float(y[mask].mean())})
    return {"precision":prec,"recall":rec,"f1":2*prec*rec/(prec+rec) if prec+rec else 0.0,
            "brier":float(np.mean((p-y)**2)),"calibration":cal}
def compare(df):
    """Temporal split only: first 80% train, last 20% test. No future leakage."""
    X,y,cls=make_features(df); split=int(len(X)*0.8)
    Xtr,Xte,ytr,yte,ctr,cte=X[:split],X[split:],y[:split],y[split:],cls[:split],cls[split:]
    ridge=_ridge(Xtr,ytr); logistic=_logistic(Xtr,ctr)
    base_rate=float(ctr.mean())
    return {"n_train":int(split),"n_test":int(len(X)-split),
      "regression_log_multiplier":{
        "train_median_baseline":_reg_metrics(yte,np.full(len(yte),np.median(ytr))),
        "last_value_baseline":_reg_metrics(yte,Xte[:,0]),
        "ridge_lags":_reg_metrics(yte,ridge(Xte))},
      "classification_ge_2x":{
        "base_rate":base_rate,
        "constant_baseline":_cls_metrics(cte,np.full(len(cte),base_rate)),
        "logistic_lags":_cls_metrics(cte,logistic(Xte))},
      "note":"Compare against baselines on the untouched temporal test split; training accuracy proves nothing."}
