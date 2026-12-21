from collections import Counter
from math import log,sqrt
from threading import RLock
from uuid import uuid4
import re
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,Field
def terms(text):return re.findall(r"[a-z0-9]+",text.lower())
class Document(BaseModel):
    title:str=Field(min_length=1,max_length=150)
    text:str=Field(min_length=10,max_length=100000)
class Question(BaseModel):
    question:str=Field(min_length=2,max_length=500)
    limit:int=Field(default=3,ge=1,le=10)
    document_ids:list[str]|None=Field(default=None,max_length=100)
def create_app(db=None):
    from repository import DocumentRepository,install_catalog
    repo=DocumentRepository(db)
    app=FastAPI(title="Document Evidence Assistant");docs=repo.docs;lock=RLock()
    @app.post("/documents",status_code=201)
    def ingest(doc:Document):
        words=doc.text.split();chunks=[" ".join(words[i:i+100]) for i in range(0,len(words),80)]
        with lock:
            if len(docs)>=100:raise HTTPException(409,"Document capacity reached")
            ident=uuid4().hex;repo.save(ident,doc.title,chunks)
        return {"id":ident,"chunks":len(chunks)}
    @app.get("/documents")
    def listing():
        with lock:return [{"id":i,"title":v[0],"chunks":len(v[1])} for i,v in docs.items()]
    @app.delete("/documents/{ident}")
    def delete(ident:str):
        with lock:
            if not repo.delete(ident):raise HTTPException(404,"Document not found")
        return {"deleted":True}
    @app.post("/ask")
    def ask(q:Question):
        with lock: chunks=[(ident,title,i+1,t) for ident,(title,cs) in docs.items() if q.document_ids is None or ident in q.document_ids for i,t in enumerate(cs)]
        if not chunks:return {"answer":"No documents indexed.","sources":[]}
        df=Counter(term for *_,t in chunks for term in set(terms(t)))
        weights={t:log((len(chunks)+1)/(n+1))+1 for t,n in df.items()}
        def vec(txt):return {t:n*weights[t] for t,n in Counter(terms(txt)).items() if t in weights}
        query=vec(q.question);norm=sqrt(sum(v*v for v in query.values()))
        def score(txt):
            v=vec(txt);mag=sqrt(sum(x*x for x in v.values()))
            return sum(n*v.get(t,0) for t,n in query.items())/(norm*mag) if norm and mag else 0
        ranked=sorted([(score(t),ident,title,n,t) for ident,title,n,t in chunks],reverse=True)
        sources=[{"document_id":ident,"title":title,"chunk":n,"excerpt":t,"score":round(s,4)} for s,ident,title,n,t in ranked[:q.limit] if s>0]
        return {"answer":sources[0]["excerpt"] if sources else "No matching evidence found.","sources":sources}
    install_catalog(app,repo,lock)
    from research import install_research
    install_research(app,repo,lock)
    return app
import os
app=create_app(os.getenv("EVIDENCE_DB","evidence.db"))
