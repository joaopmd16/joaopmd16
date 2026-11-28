# Gera as evidencias da Sprint 4 (figuras 2 a 5 + teste do autoencoder).
# Uso: python gerar_evidencias.py <pasta que contem o clone do FORZY-PRINCIPAL>
import json, re, glob, os, sys
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
SRC=sys.argv[1] if len(sys.argv)>1 else ".."  # pasta com o clone do FORZY-PRINCIPAL
OUT=os.path.dirname(os.path.abspath(__file__))
FZ=f"{SRC}/FORZY-PRINCIPAL"
def jsobj(p):
    s=open(p,encoding="utf-8").read(); s=s[s.index("{"):].rstrip().rstrip(";")
    return s
# dataset forzy
d=json.loads(jsobj(f"{FZ}/data/forzy-data.js"))
t=np.array(d["t"])/60
X=np.array([d["m1"]["vel"],d["m1"]["acel"],d["m1"]["temp"],d["m2"]["vel"],d["m2"]["acel"],d["m2"]["temp"]]).T
# modelo (js -> json)
s=jsobj(f"{FZ}/data/forzy-model.js")
s=s.replace("'",'"'); s=re.sub(r"([{,]\s*)(\w+):",r'\1"\2":',s)
s=re.sub(r",\s*([\]}])",r"\1",s)
M=json.loads(s)
lo,hi=np.array(M["norm"]["lo"]),np.array(M["norm"]["hi"])
def score(X):
    a=np.clip((X-lo)/(hi-lo),0,1); x=a
    for i,(W,b) in enumerate(zip(M["W"],M["b"])):
        z=a@np.array(W)+np.array(b); a=1/(1+np.exp(-z)) if i==len(M["W"])-1 else np.tanh(z)
    return ((a-x)**2).mean(1)
e=score(X); p2,p1=M["alarme"]["p2"],M["alarme"]["p1"]
fig,ax=plt.subplots(3,1,figsize=(11,8),sharex=True)
ax[0].plot(t,X[:,0],lw=.7,label="Eixo 1"); ax[0].plot(t,X[:,3],lw=.7,label="Eixo 2"); ax[0].set_ylabel("Velocidade RMS (mm/s)"); ax[0].axhline(4.5,c="r",ls="--",lw=.8,label="ISO 10816 alarme"); ax[0].legend(fontsize=8)
ax[1].plot(t,X[:,2],lw=.7,label="Eixo 1"); ax[1].plot(t,X[:,5],lw=.7,label="Eixo 2"); ax[1].set_ylabel("Temperatura (°C)"); ax[1].legend(fontsize=8)
ax[2].semilogy(t,e,lw=.6,c="k"); ax[2].axhline(p2,c="orange",ls="--",label="limiar P2"); ax[2].axhline(p1,c="r",ls="--",label="limiar P1"); ax[2].set_ylabel("Erro reconstrução"); ax[2].set_xlabel("minutos desde o início (19/05/2026)"); ax[2].legend(fontsize=8)
fig.suptitle("Dataset Forzy (bancada real, 7.183 leituras) + índice de anomalia do autoencoder"); fig.tight_layout(); fig.savefig(f"{OUT}/fig2_forzy_serie_autoencoder.png",dpi=130)
# teste com anomalias injetadas
rng=np.random.default_rng(42); idx=rng.choice(len(X),600,replace=False); N=X[idx]
A=[]
k=N[:200].copy(); k[:,3]=0.03; k[:,4]=0; k[:,0]=rng.uniform(3,7,200); k[:,1]=k[:,0]*0.077; A.append(k)  # eixo1 vibra, eixo2 parado
k=N[200:400].copy(); k[:,0]=rng.uniform(3,7,200); k[:,1]=0; A.append(k)  # sensor acel travado
k=N[400:].copy(); k[:,2]+=rng.uniform(8,15,200); A.append(k)  # temp so eixo1 sobe
A=np.vstack(A); y=np.r_[np.zeros(600),np.ones(600)]; sc=np.r_[score(N),score(A)]
pred=(sc>=p2).astype(int)
tp=int(((pred==1)&(y==1)).sum()); tn=int(((pred==0)&(y==0)).sum()); fp=int(((pred==1)&(y==0)).sum()); fn=int(((pred==0)&(y==1)).sum())
acc=(tp+tn)/len(y); prec=tp/max(tp+fp,1); rec=tp/max(tp+fn,1); f1=2*prec*rec/max(prec+rec,1e-9)
tipos=["eixo 1 vibrando / eixo 2 parado","vibração sem aceleração (sensor)","aquecimento só no eixo 1"]
det=[float((score(a)>=p2).mean()) for a in np.split(A,3)]
res=dict(alarmes_historico_p2=int((e>=p2).sum()),alarmes_historico_p1=int((e>=p1).sum()),n=len(X),tp=tp,tn=tn,fp=fp,fn=fn,acuracia=acc,precisao=prec,recall=rec,f1=f1,deteccao_por_tipo=dict(zip(tipos,det)))
json.dump(res,open(f"{OUT}/resultado_teste_autoencoder.json","w"),indent=2,ensure_ascii=False)
fig,ax=plt.subplots(1,2,figsize=(11,4))
ax[0].hist(np.log10(score(N)),40,alpha=.7,label="normal (real)"); ax[0].hist(np.log10(score(A)),40,alpha=.7,label="anômala (injetada)"); ax[0].axvline(np.log10(p2),c="orange",ls="--",label="limiar P2"); ax[0].set_xlabel("log10(erro de reconstrução)"); ax[0].legend(fontsize=8); ax[0].set_title("Separação normal x anômala")
cm=np.array([[tn,fp],[fn,tp]]); ax[1].imshow(cm,cmap="Blues")
for i in range(2):
    for j in range(2): ax[1].text(j,i,cm[i,j],ha="center",va="center",fontsize=14)
ax[1].set_xticks([0,1],["prev. normal","prev. anômala"]); ax[1].set_yticks([0,1],["real normal","real anômala"]); ax[1].set_title("Matriz de confusão (limiar P2)")
fig.tight_layout(); fig.savefig(f"{OUT}/fig3_teste_anomalias.png",dpi=130)
# ESP32 real captures
fig,ax=plt.subplots(figsize=(11,3.5))
for f in sorted(glob.glob(f"{FZ}/dados/dados_2026-*.csv")):
    c=pd.read_csv(f); m=np.sqrt(c.AX_g**2+c.AY_g**2+c.AZ_g**2); ax.plot((m-m.mean()).values,lw=.6,label=os.path.basename(f)[6:-4])
ax.set_ylabel("|a| - média (g)"); ax.set_xlabel("amostra (~5 Hz)"); ax.legend(fontsize=7); ax.set_title("Capturas reais ESP32 + MPU6050 (bancada, maio/junho 2026)")
fig.tight_layout(); fig.savefig(f"{OUT}/fig4_capturas_esp32.png",dpi=130)
# forzy cloud
c=pd.read_csv(f"{FZ}/dados/forzy_cloud_log.csv",parse_dates=["timestamp"])
fig,ax=plt.subplots(2,1,figsize=(11,5),sharex=True)
for sname,g in c.groupby("sensor"):
    ax[0].plot(g.timestamp,g.velocidade,".-",ms=3,lw=.6,label=sname.upper()); ax[1].plot(g.timestamp,g.temperatura,".-",ms=3,lw=.6,label=sname.upper())
ax[0].set_ylabel("Velocidade (mm/s)"); ax[1].set_ylabel("Temperatura (°C)"); ax[0].legend(); ax[0].set_title(f"Forzy Cloud (S1/S2) coletado por daily_bridge.py — {len(c)} registros")
fig.autofmt_xdate(); fig.tight_layout(); fig.savefig(f"{OUT}/fig5_forzy_cloud.png",dpi=130)
res["cloud"]=dict(registros=len(c),inicio=str(c.timestamp.min()),fim=str(c.timestamp.max()),erros=int(c.erro.notna().sum()),vel_max=float(c.velocidade.max()),temp_range=[float(c.temperatura.min()),float(c.temperatura.max())])
res["forzy"]=dict(vel_max_m1=float(X[:,0].max()),vel_med_m1=float(X[:,0].mean()),temp_range=[float(X[:,2].min()),float(X[:,2].max())],t0=d["meta"]["t0"],t_end=d["meta"]["t_end"])
json.dump(res,open(f"{OUT}/resultado_teste_autoencoder.json","w"),indent=2,ensure_ascii=False)
print(json.dumps(res,indent=1,ensure_ascii=False))
