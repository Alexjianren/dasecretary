#!/usr/bin/env python3
import json, os, subprocess, sys, time, urllib.request
PORT = "18099"; base = f"http://127.0.0.1:{PORT}"
p = subprocess.Popen([sys.executable, "app/app.py"], env={**os.environ, "PORT": PORT},
                     cwd=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
def call(path, body=None):
    req = urllib.request.Request(base + path, data=json.dumps(body).encode() if body else None,
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=5) as r: return r.status, json.loads(r.read())
try:
    for _ in range(50):
        try: call("/health"); break
        except Exception: time.sleep(0.1)
    assert call("/health")[1]["ok"]
    _, t1 = call("/api/tasks", {"goal": "Research standing desks and compare prices"})
    assert t1["status"] == "done" and len(t1["subs"]) >= 4, t1
    _, t2 = call("/api/tasks", {"goal": "Email the fictional customers and delete old list"})
    assert t2["status"] == "awaiting_approval", t2
    _, t3 = call("/api/decide", {"id": t2["id"], "ok": False})
    assert t3["status"] == "rejected"
    _, s = call("/api/state"); assert len(s["agents"]) == 5 and s["memory"]
    print("ALL TESTS PASSED: health, dispatch, approval gate, reject, state/memory")
finally:
    p.terminate()
