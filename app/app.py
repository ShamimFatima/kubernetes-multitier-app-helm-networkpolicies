import os
import socket
import sys
import time
import redis
from flask import Flask, jsonify, request

app = Flask(__name__)

r = redis.Redis(
    host=os.environ.get("REDIS_HOST", "redis"),
    port=int(os.environ.get("REDIS_PORT", "6379")),
    password=os.environ.get("REDIS_PASSWORD") or None,
    socket_connect_timeout=1,
    socket_timeout=1,
)

@app.get("/healthz")
def healthz():
    return "ok\n", 200

@app.get("/readyz")
def readyz():
    try:
        r.ping()
        return "ready\n", 200
    except Exception as exc:
        print(f"readiness failed: {exc}", file=sys.stderr, flush=True)
        return f"not ready: {exc}\n", 503

@app.get("/api/info")
def info():
    return jsonify(
        hostname=socket.gethostname(),
        version=os.environ.get("APP_VERSION", "unknown"),
        greeting=os.environ.get("GREETING", "hello"),
    )

@app.get("/api/visits")
def visits():
    return jsonify(visits=r.incr("visits"), hostname=socket.gethostname())

@app.get("/api/burn")
def burn():
    ms = min(int(request.args.get("ms", "100")), 500)
    end = time.monotonic() + ms / 1000.0
    x = 0
    while time.monotonic() < end:
        x += 1
    return jsonify(burned_ms=ms, hostname=socket.gethostname())
