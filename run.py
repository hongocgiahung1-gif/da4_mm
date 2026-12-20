from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
import uvicorn

if __name__ == "__main__":
    handler = partial(SimpleHTTPRequestHandler, directory="frontend")
    with ThreadingHTTPServer(("127.0.0.1",8405),handler) as server:
        Thread(target=server.serve_forever,daemon=True).start()
        uvicorn.run("backend.main:app",port=8404)
