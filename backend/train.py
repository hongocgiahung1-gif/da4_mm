import csv, io, zipfile, hashlib
from pathlib import Path
from urllib.request import urlretrieve
from collections import Counter, defaultdict
import numpy as np
from scipy.sparse import csr_matrix
from backend.db import connect

path = Path("data.zip")
if not path.exists():
    urlretrieve("https://files.grouplens.org/datasets/movielens/ml-latest-small.zip", path)
if hashlib.sha256(path.read_bytes()).hexdigest() != "696d65a3dfceac7c45750ad32df2c259311949efec81f0f144fdfb91ebc9e436":
    raise ValueError("Unexpected MovieLens archive")
archive = zipfile.ZipFile(path)
def rows(name):
    with archive.open("ml-latest-small/"+name+".csv") as f:
        yield from csv.reader(io.TextIOWrapper(f, encoding="utf8")).__iter__()

def records(name):
    data = rows(name)
    next(data)
    return data

links = {m:i for m,i,_ in records("links")}
tags = defaultdict(list)
for _,m,t,_ in records("tags"):
    tags[m].append(t)
ratings = [(int(u),m,float(r)) for u,m,r,_ in records("ratings")]
counts = Counter(m for u,m,r in ratings)
movies = [row for row in records("movies") if counts[row[0]] >= 10]
index = {m:i for i,(m,*_) in enumerate(movies)}
users = [u for u,m,r in ratings]
means = np.bincount(users, weights=[r for u,m,r in ratings])/np.maximum(np.bincount(users),1)
i,j,v = zip(*[(index[m],u,r-means[u]) for u,m,r in ratings if m in index])
x = csr_matrix((v,(i,j)))
mask = x.copy()
mask.data.fill(1)
norm = np.sqrt(x.multiply(x).sum(axis=1)).A1
x = x.multiply((1/np.maximum(norm,1e-12))[:,None]).tocsr()
totals = Counter()
for u,m,r in ratings:
    totals[m] += r
items = []
edges = []
for start in range(0,len(movies),128):
    scores = (x[start:start+128] @ x.T).toarray()
    common = (mask[start:start+128] @ mask.T).toarray()
    for k,s in enumerate(scores):
        a = start+k
        m,title,genres = movies[a]
        items.append((int(m),title,genres,links[m],counts[m],round(totals[m]/counts[m],2),", ".join(dict.fromkeys(tags[m][:6]))))
        s[a] = 0
        candidates = np.argsort(-s)[:60]
        weighted = s*np.minimum(common[k]/10,1)
        best = [b for b in candidates if common[k,b]>=3 and s[b]>0]
        for b in sorted(best,key=lambda b:-weighted[b])[:20]:
            edges.append((int(m),int(movies[b][0]),float(weighted[b]),int(common[k,b])))
with connect() as db:
    c = db.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS da4_movies(id integer primary key,title text,genres text,imdb text,votes integer,rating real,tags text)")
    c.execute("CREATE TABLE IF NOT EXISTS da4_edges(src integer,dst integer,score real,shared integer,primary key(src,dst))")
    for table,data in [('da4_movies',items),('da4_edges',edges)]:
        c.execute("DELETE FROM "+table)
        param = '?' if db.__class__.__module__=='sqlite3' else '%s'
        c.executemany("INSERT INTO "+table+" VALUES ("+','.join([param]*len(data[0]))+")",data)
print(len(ratings),len(items),len(edges))
