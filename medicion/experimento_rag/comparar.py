"""Compara formas de trocear y de buscar sobre las 62 preguntas anotadas (acierto@k), sin usar el modelo de chat.
V0 = troceo antiguo (índice de data/indice tal como estaba al ejecutar embeber.py), V1 = mismo troceo con el título
del documento y del apartado, V2 = troceo por apartados (lo que usa ahora la app). Métodos: denso (coseno),
bm25 (palabras) e híbrido (RRF, c = 60). Necesita los .npy que genera embeber.py.
Uso, desde app/:  python ../medicion/experimento_rag/comparar.py"""
import json, re, math, numpy as np, unicodedata
from pathlib import Path
B=str(Path(__file__).resolve().parents[2])+'/'
d=json.load(open(B+'medicion/experimento_rag/textos.json'))
Q=np.load(B+'medicion/experimento_rag/preguntas.npy'); Q/=np.linalg.norm(Q,axis=1,keepdims=True)
qs=d['preguntas']
V0f=json.load(open(B+'data/indice/fragmentos.json')); V0=np.load(B+'data/indice/vectores.npy')
var={'V0':( [f['texto'] for f in V0f], [f['doc'] for f in V0f], V0),
     'V1':([f['texto'] for f in d['V1']],[f['doc'] for f in d['V1']],np.load(B+'medicion/experimento_rag/V1.npy')),
     'V2':([f['texto'] for f in d['V2']],[f['doc'] for f in d['V2']],np.load(B+'medicion/experimento_rag/V2.npy'))}
def norm(s): return re.sub(r'\s+',' ',s).strip().lower()
STOP=set("de la el en y a los las del que se un una por con para es al lo como su sus o no si le les me mi tu te qué cuál cuánto cuántos cuándo cómo dónde hay ha he este esta eso esa ser son está están puede pueden tiene tienen hacer".split())
def tok(s):
    s=''.join(c for c in unicodedata.normalize('NFD',s.lower()) if unicodedata.category(c)!='Mn')
    w=re.findall(r'[a-z0-9]+',s); return [x[:6] for x in w if x not in STOP and len(x)>1]  # recorte a 6 letras = "raíz" simple
class BM25:
    def __init__(s,docs,k1=1.5,b=0.75):
        s.d=[tok(x) for x in docs]; s.N=len(docs); s.avg=sum(map(len,s.d))/s.N; s.k1,s.b=k1,b
        s.df={}
        for t in s.d:
            for w in set(t): s.df[w]=s.df.get(w,0)+1
        s.tf=[{} for _ in s.d]
        for i,t in enumerate(s.d):
            for w in t: s.tf[i][w]=s.tf[i].get(w,0)+1
    def score(s,q):
        out=np.zeros(s.N)
        for w in set(tok(q)):
            if w not in s.df: continue
            idf=math.log(1+(s.N-s.df[w]+.5)/(s.df[w]+.5))
            for i in range(s.N):
                f=s.tf[i].get(w,0)
                if f: out[i]+=idf*f*(s.k1+1)/(f+s.k1*(1-s.b+s.b*len(s.d[i])/s.avg))
        return out
def rrf(*rankings,k=60):
    sc={}
    for r in rankings:
        for pos,i in enumerate(r): sc[i]=sc.get(i,0)+1/(k+pos+1)
    return sorted(sc,key=lambda i:-sc[i])
res={}
for vn,(textos,docs,M) in var.items():
    M=M/np.linalg.norm(M,axis=1,keepdims=True); bm=BM25(textos)
    for metodo in ('denso','bm25','hibrido'):
        for K in (3,5):
            ok=[]; detalle=[]
            for qi,q in enumerate(qs):
                if not q['esperado']: continue
                dense=list(np.argsort(-(M@Q[qi])))
                bms=list(np.argsort(-bm.score(q['pregunta'])))
                r = dense if metodo=='denso' else bms if metodo=='bm25' else rrf(dense[:50],bms[:50])
                top=r[:K]; es=q['esperado'] if isinstance(q['esperado'],list) else [q['esperado']]
                a=any(norm(e) in norm(textos[i]) for e in es for i in top); ok.append(a)
                if not a: detalle.append(q['pregunta'][:60])
            res[(vn,metodo,K)]=(sum(ok)/len(ok),sum(ok),len(ok),detalle)
            print(vn,metodo,K,round(sum(ok)/len(ok),3), f'({sum(ok)}/{len(ok)})', 'orig30:',sum(ok[:24]),'/24 nuevas:',sum(ok[24:]),'/26')

