"""New experimental CLI; original DB and scripts remain available."""
import argparse, csv, hashlib, json, os, time
from pathlib import Path
ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data/pdfs"
OUT = ROOT / "evaluation/results_v2"
CONFIGS = {"E1": (300,50), "E2": (500,50), "E3": (800,50), "E4": (1000,100)}

def dump(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")

def csvout(path, rows):
    if not rows: return
    path.parent.mkdir(parents=True, exist_ok=True)
    keys = list(dict.fromkeys(k for row in rows for k in row))
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)

def db():
    import chromadb
    return chromadb.PersistentClient(path=str(ROOT / "chroma_db_v2"))

def build(config, ocr):
    from src.chunking_pipeline import document_to_chunks
    from src.embedding import create_embeddings, EMBEDDING_MODEL
    os.environ["RAG_OCR"] = str(int(ocr))
    size, overlap = CONFIGS[config]
    files = sorted(p for p in DATA.iterdir() if p.is_file())
    chunks, audit = [], []
    for p in files:
        if p.suffix.lower() not in {".pdf",".docx",".doc",".txt"}:
            audit.append({"source":p.name,"status":"UNSUPPORTED"}); continue
        try:
            doc, cc = document_to_chunks(p,size,overlap)
            chunks.extend(cc)
            audit.append({"source":p.name,"status":"OK" if cc else "EMPTY",
                          "chunks":len(cc),"pages":len(doc.content_units),
                          "empty_pages":sum(not u.text.strip() for u in doc.content_units),
                          "ocr_pages":sum(u.metadata.get("extraction_method")=="ocr" for u in doc.content_units)})
        except Exception as exc:
            audit.append({"source":p.name,"status":"ERROR","error":str(exc)})
    tag = config + ("_ocr" if ocr else "_native")
    dump(OUT / f"audit_{tag}.json",audit)
    if not chunks: raise RuntimeError("No chunks extracted")
    digest = hashlib.sha256()
    for c in chunks:
        digest.update(json.dumps([c.text,c.metadata],ensure_ascii=False,sort_keys=True).encode())
    digest.update(EMBEDDING_MODEL.encode())
    name = f"rag_{tag.lower()}_{digest.hexdigest()[:16]}"
    client = db()
    col = client.get_or_create_collection(name=name, metadata={"hnsw:space":"cosine"})
    for i in range(0,len(chunks),32):
        batch=chunks[i:i+32]
        ids=[hashlib.sha256((c.metadata["source"]+":"+str(c.chunk_index)).encode()).hexdigest() for c in batch]
        existing=set(col.get(ids=ids,include=[])["ids"])
        missing=[(cid,c) for cid,c in zip(ids,batch) if cid not in existing]
        if missing:
            texts=[c.text for _,c in missing]
            vectors=create_embeddings(texts)
            if len(vectors)!=len(texts): raise RuntimeError("Embedding count mismatch")
            col.upsert(ids=[cid for cid,_ in missing],documents=texts,embeddings=vectors,
                       metadatas=[{k:v for k,v in c.metadata.items() if v is not None} for _,c in missing])
        print(tag, min(i+32,len(chunks)), "/",len(chunks))
    if col.count()!=len(chunks): raise RuntimeError("Index count mismatch")
    dump(OUT/f"index_{tag}.json",{"collection":name,"chunks":len(chunks),"model":EMBEDDING_MODEL,
         "sources":sorted({c.metadata["source"] for c in chunks})})
    return tag

def retrieve(col, vector, k):
    if not col.count(): return []
    res=col.query(query_embeddings=[vector],n_results=min(k,col.count()),
                  include=["documents","metadatas","distances"])
    return [{"text":t,"source":m["source"],"page":m.get("page",m.get("location_number",1)),
             "distance":dist} for t,m,dist in zip(res["documents"][0],res["metadatas"][0],res["distances"][0])]

def metrics(hits, source):
    ranks=[i for i,h in enumerate(hits,1) if h["source"]==source]
    return {**{f"hit_at_{k}":int(any(i<=k for i in ranks)) for k in (1,3,5)},
            "rr_at_5":1/ranks[0] if ranks and ranks[0]<=5 else 0}

def evaluate(tags, generation=False, gen_k=3):
    from src.embedding import create_query_embedding
    dataset=json.loads((ROOT/"evaluation/dataset_v2.json").read_text(encoding="utf-8"))
    indexes={tag:json.loads((OUT/f"index_{tag}.json").read_text(encoding="utf-8")) for tag in tags}
    client=db()
    cols={tag:client.get_collection(idx["collection"]) for tag,idx in indexes.items()}
    rows=[]; answers=[]
    for q in dataset:
        started=time.perf_counter()
        try:
            vector=create_query_embedding(q["question"]); embed_ms=(time.perf_counter()-started)*1000
        except Exception as exc:
            for tag in tags: rows.append({"config":tag,"question_id":q["question_id"],"status":"ERROR","error":str(exc)})
            continue
        for tag,col in cols.items():
            row={"config":tag,"question_id":q["question_id"],"expected_source":q["source_file"],"embedding_ms":embed_ms}
            try:
                t=time.perf_counter(); hits=retrieve(col,vector,max(5,gen_k)); row["retrieval_ms"]=(time.perf_counter()-t)*1000
                row.update(metrics(hits,q["source_file"]))
                row["status"]="OK" if q["source_file"] in indexes[tag]["sources"] else "NOT_INDEXED"
                row["retrieved_sources"]=json.dumps([h["source"] for h in hits[:5]],ensure_ascii=False)
                if generation:
                    ans={"config":tag,"question_id":q["question_id"],"question":q["question"],
                         "expected_answer":q.get("expected_answer",""),"context":hits[:gen_k],
                         "correctness_0_2":"","faithfulness_0_2":"","relevance_0_2":"","citation_0_2":"","review_notes":""}
                    try:
                        from src.generation import generate_answer
                        t=time.perf_counter(); ans["answer"]=generate_answer(q["question"],hits[:gen_k])
                        ans["generation_ms"]=(time.perf_counter()-t)*1000; ans["status"]="NEEDS_REVIEW"
                    except Exception as exc: ans.update(status="ERROR",error=str(exc))
                    answers.append(ans)
            except Exception as exc: row.update(status="ERROR",error=str(exc))
            rows.append(row)
        print(q["question_id"],"evaluated")
        dump(OUT/"retrieval_details.json",rows)
        if generation: dump(OUT/"generation_review.json",answers)
    csvout(OUT/"retrieval.csv",rows)
    summary=[]
    for tag in tags:
        subset=[r for r in rows if r["config"]==tag]
        valid=[r for r in subset if r["status"]=="OK"]
        # Also count missing source as failure for full dataset; API errors separately.
        summary.append({"config":tag,"total":len(subset),"indexed":len(valid),
          "not_indexed":sum(r["status"]=="NOT_INDEXED" for r in subset),
          "errors":sum(r["status"]=="ERROR" for r in subset),
          **{f"{m}_indexed":sum(r[m] for r in valid)/len(valid) if valid else None for m in ("hit_at_1","hit_at_3","hit_at_5","rr_at_5")},
          **{f"{m}_all":sum(r[m] for r in valid)/len(subset) if subset else None for m in ("hit_at_1","hit_at_3","hit_at_5","rr_at_5")},
          "mean_retrieval_ms":sum(r["retrieval_ms"] for r in valid)/len(valid) if valid else None})
    csvout(OUT/"summary.csv",summary); dump(OUT/"summary.json",summary)
    if generation:
        csvout(OUT/"generation_review.csv",[{**a,"context":json.dumps(a["context"],ensure_ascii=False)} for a in answers])
    print(json.dumps(summary,ensure_ascii=False,indent=2))

def main():
    p=argparse.ArgumentParser(); sub=p.add_subparsers(dest="cmd",required=True)
    b=sub.add_parser("build"); b.add_argument("--config",choices=[*CONFIGS,"all"],default="E2"); b.add_argument("--ocr",action="store_true")
    e=sub.add_parser("evaluate"); e.add_argument("--tags",nargs="+",required=True); e.add_argument("--generation",action="store_true"); e.add_argument("--top-k",type=int,default=3)
    args=p.parse_args()
    if args.cmd=="build":
        for c in CONFIGS if args.config=="all" else [args.config]: build(c,args.ocr)
    else:
        if args.top_k<1: p.error("--top-k must be positive")
        evaluate(args.tags,args.generation,args.top_k)
if __name__=="__main__": main()
