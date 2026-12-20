from contextlib import closing
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .db import connect

app = FastAPI(title="MovieMatch DA4")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"], allow_headers=["Authorization"])

def query(sql, args=()):
    with closing(connect()) as db:
        c = db.cursor()
        if db.__class__.__module__ != 'sqlite3':
            sql = sql.replace('?', '%s')
        c.execute(sql,args)
        return [dict(zip([col[0] for col in c.description],row)) for row in c]

import os
import json
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
from fastapi import Header, Depends

url = os.getenv("SUPABASE_URL", "https://usxggdgltgyjfszedyzl.supabase.co").rstrip("/")
key = os.getenv("SUPABASE_PUBLISHABLE_KEY", "sb_publishable_VV8lu_4dX8CRRxPM5lDDDw_YEqzR_Om")

@app.get("/health")
def health():
    return {"ready": bool(query("SELECT id FROM da4_movies LIMIT 1"))}

@app.get("/config")
def config():
    if not url.startswith("https://") or not key.startswith("sb_publishable_"):
        raise HTTPException(503, "Supabase chưa được cấu hình")
    return {"url":url, "key":key}

def user(authorization: str = Header(default="")):
    if not authorization.startswith("Bearer "):
        raise HTTPException(401)
    config()
    req = Request(url + "/auth/v1/user", headers={"apikey": key, "Authorization": authorization})
    try:
        with urlopen(req, timeout=10) as response:
            identity = json.load(response)
    except HTTPError as exc:
        raise HTTPException(401 if exc.code in (400,401,403) else 503) from exc
    except (URLError, TimeoutError, ValueError) as exc:
        raise HTTPException(503) from exc
    if not identity.get("id") or identity.get("is_anonymous"):
        raise HTTPException(401)
    return identity["id"]


@app.get("/movies", dependencies=[Depends(user)])
@app.get("/guest/movies")
def movies():
    return query("SELECT * FROM da4_movies ORDER BY votes DESC,id")

@app.get("/movies/{movie_id}/similar", dependencies=[Depends(user)])
@app.get("/guest/movies/{movie_id}/similar")
def similar(movie_id:int):
    if not query("SELECT id FROM da4_movies WHERE id=?", (movie_id,)):
        raise HTTPException(404,"Không tìm thấy phim")
    return query("SELECT m.*,e.score,e.shared FROM da4_edges e JOIN da4_movies m ON m.id=e.dst WHERE e.src=? ORDER BY e.score DESC,m.id",(movie_id,))
