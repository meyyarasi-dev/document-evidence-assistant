from fastapi import HTTPException
from pydantic import BaseModel,Field
from ranking import bm25,keywords

class Search(BaseModel):
    query:str=Field(min_length=1,max_length=500)
    limit:int=Field(default=8,ge=1,le=30)
    phrase:bool=False
    document_ids:list[str]|None=Field(default=None,max_length=100)

def install_research(app,repo,lock):
    @app.post("/research/search")
    def search(p:Search):
        with lock:
            chunks=[(i,title,j+1,text) for i,(title,cs) in repo.docs.items() if p.document_ids is None or i in p.document_ids for j,text in enumerate(cs)]
        if p.phrase:chunks=[c for c in chunks if p.query.casefold() in c[3].casefold()]
        ranked=bm25(p.query,[c[3] for c in chunks])[:p.limit]
        return {"results":[{"document_id":chunks[i][0],"title":chunks[i][1],"chunk":chunks[i][2],"excerpt":chunks[i][3],"score":round(score,4)} for i,score in ranked]}
    @app.get("/documents/{ident}/keywords")
    def document_keywords(ident:str,limit:int=10):
        with lock:
            if ident not in repo.docs:raise HTTPException(404,"Document not found")
            _,chunks=repo.docs[ident]
            # Remove the overlap used by the indexer before counting words.
            text=" ".join(c if i==0 else " ".join(c.split()[20:]) for i,c in enumerate(chunks))
        return {"keywords":keywords(text,max(1,min(limit,50)))}
    @app.get("/research/related/{ident}")
    def related(ident:str):
        with lock:
            if ident not in repo.docs:raise HTTPException(404,"Document not found")
            _,chunks=repo.docs[ident];query=" ".join(x["term"] for x in keywords(" ".join(chunks),15))
            documents=[(i,title," ".join(cs)) for i,(title,cs) in repo.docs.items() if i!=ident]
        return {"related":[{"id":documents[i][0],"title":documents[i][1],"score":round(s,4)} for i,s in bm25(query,[d[2] for d in documents])[:10]]}
