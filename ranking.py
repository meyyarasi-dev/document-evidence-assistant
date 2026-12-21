from collections import Counter
from math import log
import re

def tokenize(value):
    return re.findall(r"[^\W_]+",value.casefold(),re.UNICODE)

def bm25(query,chunks,k1=1.5,b=0.75):
    if not chunks:return []
    vectors=[Counter(tokenize(t)) for t in chunks]
    lengths=[sum(v.values()) for v in vectors];avg=sum(lengths)/len(lengths) or 1
    query_terms=set(tokenize(query))
    df={q:sum(q in v for v in vectors) for q in query_terms}
    scores=[]
    for i,vec in enumerate(vectors):
        score=0.0
        for q in query_terms:
            freq=vec[q]
            if not freq:continue
            idf=log(1+(len(vectors)-df[q]+0.5)/(df[q]+0.5))
            score+=idf*freq*(k1+1)/(freq+k1*(1-b+b*lengths[i]/avg))
        if score>0:scores.append((i,score))
    return sorted(scores,key=lambda p:(-p[1],p[0]))

def keywords(text,limit=10):
    stop={"the","a","an","and","of","in","to","is","for","with","on","it","by","as","at"}
    return [{"term":t,"count":c} for t,c in Counter(t for t in tokenize(text) if t not in stop and len(t)>2).most_common(limit)]
