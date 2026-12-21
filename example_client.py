"""Run against a locally started application; creates only demonstration data."""
import os,json,time
import httpx

def show(data):
    print(json.dumps(data,indent=2,ensure_ascii=False))

def main():
    base=os.getenv("APP_URL","http://127.0.0.1:8000")
    with httpx.Client(base_url=base,timeout=70,headers={}) as client:
        def get(path):
            r=client.get(path);r.raise_for_status();return r.json()
        def post(path,payload=None):
            r=client.post(path,json=payload);r.raise_for_status();return r.json()
        a=post("/documents",{"title":"Database basics","text":"Database transactions guarantee atomic updates and consistent data."})["id"]
        post("/documents",{"title":"Transactions","text":"Atomic database transactions make updates reliable."})
        show(post("/research/search",{"query":"database transactions","phrase":True}))
        show(get(f"/documents/{a}/keywords"))
        show(get(f"/research/related/{a}"))

if __name__=="__main__":
    main()
