import sqlite3
import json
from contextlib import closing
from hashlib import sha256
from fastapi import HTTPException
from pydantic import BaseModel, Field

class LabelInput(BaseModel):
    labels: list[str] = Field(default_factory=list,max_length=20)

class DocumentRepository:
    def __init__(self, db=None):
        self.db=db
        self.docs={}
        self.labels={}
        if db:
            with closing(sqlite3.connect(db)) as c:
                c.execute("CREATE TABLE IF NOT EXISTS documents(id TEXT PRIMARY KEY,title TEXT,chunks TEXT,labels TEXT)")
                for ident,title,chunks,labels in c.execute("SELECT * FROM documents"):
                    self.docs[ident]=(title,json.loads(chunks));self.labels[ident]=json.loads(labels)
    def save(self, ident, title, chunks):
        if self.db:
            with closing(sqlite3.connect(self.db)) as c:
                c.execute("INSERT INTO documents VALUES(?,?,?,?)",(ident,title,json.dumps(chunks),"[]"));c.commit()
        self.docs[ident]=(title,chunks)
    def delete(self,ident):
        if ident not in self.docs:return False
        if self.db:
            with closing(sqlite3.connect(self.db)) as c:
                c.execute("DELETE FROM documents WHERE id=?",(ident,));c.commit()
        self.docs.pop(ident);self.labels.pop(ident,None);return True
    def set_labels(self,ident,labels):
        if self.db:
            with closing(sqlite3.connect(self.db)) as c:
                c.execute("UPDATE documents SET labels=? WHERE id=?",(json.dumps(labels),ident));c.commit()
        self.labels[ident]=labels

def install_catalog(app,repo,lock):
    @app.get("/catalog")
    def catalog(query:str="",label:str|None=None,offset:int=0,limit:int=50):
        with lock:
            items=[{"id":i,"title":t,"chunks":len(cs),"labels":repo.labels.get(i,[])}
                for i,(t,cs) in repo.docs.items() if query.casefold() in t.casefold() and (label is None or label in repo.labels.get(i,[]))]
            return {"total":len(items),"items":items[max(0,offset):max(0,offset)+max(1,min(100,limit))]}
    @app.put("/documents/{ident}/labels")
    def set_labels(ident:str,p:LabelInput):
        labels=sorted({x.strip().lower() for x in p.labels if x.strip()})
        if any(len(x)>40 for x in labels):raise HTTPException(422,"Label too long")
        with lock:
            if ident not in repo.docs:raise HTTPException(404,"Document not found")
            repo.set_labels(ident,labels);return {"labels":labels}
    @app.get("/documents/{ident}/export")
    def export(ident:str):
        with lock:
            if ident not in repo.docs:raise HTTPException(404,"Document not found")
            title,chunks=repo.docs[ident]
            return {"id":ident,"title":title,"chunks":[{"number":n+1,"text":t,"sha256":sha256(t.encode()).hexdigest()} for n,t in enumerate(chunks)],"labels":repo.labels.get(ident,[])}
    @app.get("/index/stats")
    def stats():
        with lock:
            return {"documents":len(repo.docs),"chunks":sum(len(cs) for _,cs in repo.docs.values()),
                "labels":sorted({label for ls in repo.labels.values() for label in ls})}
