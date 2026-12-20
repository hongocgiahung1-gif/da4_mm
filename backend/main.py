from contextlib import closing
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from .db import connect

app = FastAPI(title="MovieMatch DA4")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET"])

def query(sql, args=()):
    with closing(connect()) as db:
        c = db.cursor()
        if db.__class__.__module__ != 'sqlite3':
            sql = sql.replace('?', '%s')
        c.execute(sql,args)
        return [dict(zip([col[0] for col in c.description],row)) for row in c]

@app.get("/movies")
def movies():
    return query("SELECT * FROM da4_movies ORDER BY votes DESC,id")

@app.get("/movies/{movie_id}/similar")
def similar(movie_id:int):
    if not query("SELECT id FROM da4_movies WHERE id=?", (movie_id,)):
        raise HTTPException(404,"Không tìm thấy phim")
    return query("SELECT m.*,e.score,e.shared FROM da4_edges e JOIN da4_movies m ON m.id=e.dst WHERE e.src=? ORDER BY e.score DESC,m.id",(movie_id,))
