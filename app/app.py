#!/usr/bin/env python3
"""DaSecretary - multi-agent personal assistant MVP.
Stdlib only. Runs locally or on a Fly Sprite (PORT env).
Optional model via Sprites connector gateway: set CONNECTOR_URL + CONNECTOR_NAME
(keys stay in the connector, never in this code / Sprite). Falls back to rules.
"""
import json, os, re, threading, time, urllib.request, uuid
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE = ROOT / "state.json"
LOCK = threading.Lock()
RISKY = re.compile(r"(send|email|pay|buy|delete|transfer|post|发|寄|付款|买|删|转账|发布)", re.I)

AGENTS = [
    {"id": "research", "name": "情报员 Grok", "skill": "research & fact-check", "emoji": "🔎"},
    {"id": "writer", "name": "文案 豆包", "skill": "copywriting (colloquial)", "emoji": "✍️"},
    {"id": "analyst", "name": "分析师 Gemini", "skill": "analysis & long docs", "emoji": "🧮"},
    {"id": "coder", "name": "工程师 GPT", "skill": "code & engineering", "emoji": "🛠️"},
    {"id": "reviewer", "name": "复核 Claude", "skill": "review & risk check", "emoji": "🛡️"},
]

def load():
    if STATE.exists():
        try: return json.loads(STATE.read_text())
        except Exception: pass
    return {"tasks": [], "memory": [{"k": "boss_rule", "v": "Send / pay / delete always needs boss approval first."},
                                    {"k": "demo", "v": "All demo data is fictional."}], "log": []}

def save(s):
    STATE.write_text(json.dumps(s, ensure_ascii=False, indent=1))

def log(s, msg):
    s["log"].append({"t": time.strftime("%H:%M:%S"), "msg": msg}); s["log"] = s["log"][-80:]

def connector_call(prompt):
    """Use the GitHub Sprites connector (gateway injects OAuth, no key here).

    CONNECTOR_URL = gateway base, e.g.
    http://sprite.internal/v1/gateway/github/<connection-id>
    Research agent checks the boss's repos for related prior work.
    """
    url = os.environ.get("CONNECTOR_URL")
    if not url: return None
    try:
        req = urllib.request.Request(url.rstrip("/") + "/user/repos?sort=updated&per_page=5",
                                     headers={"Accept": "application/vnd.github+json"})
        with urllib.request.urlopen(req, timeout=20) as r:
            repos = json.loads(r.read())
        names = ", ".join(x.get("full_name", "?") for x in repos[:5])
        return f"[GitHub connector] recent repos checked for prior work: {names or 'none'}"
    except Exception as e:
        return f"[connector error: {e}] falling back to local rules"

def decompose(goal):
    """Chief-secretary breakdown: rule-based, model-enhanced when connector present."""
    steps = [
        ("research", f"Gather facts & options for: {goal}"),
        ("analyst", f"Compare options, cost / risk / payoff for: {goal}"),
        ("writer", f"Draft the boss-facing summary & message for: {goal}"),
        ("reviewer", f"Review plan for risks & missing approvals: {goal}"),
    ]
    if re.search(r"(code|app|website|bug|代码|网站|程序)", goal, re.I):
        steps.insert(2, ("coder", f"Build / fix the technical part of: {goal}"))
    return steps

def run_task(s, task):
    task["status"] = "running"
    for agent_id, desc in decompose(task["goal"]):
        sub = {"id": uuid.uuid4().hex[:8], "agent": agent_id, "desc": desc, "status": "done",
               "result": connector_call(desc) or f"[{agent_id}] done (local rules): {desc} → checked, summarised, ready for boss."}
        task["subs"].append(sub); log(s, f"{agent_id} finished: {desc[:60]}")
    if RISKY.search(task["goal"]):
        task["status"] = "awaiting_approval"
        task["approval"] = {"action": task["goal"], "reason": "Send/pay/delete/post class action — boss must approve."}
        log(s, "Approval gate: risky action held for boss")
    else:
        task["status"] = "done"
    task["summary"] = "Plan ready. " + ("Waiting for boss approval before any external action."
                                         if task["status"] == "awaiting_approval" else "All sub-agents reported back.")

HTML = """<!doctype html><html lang="zh"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>大秘书 DaSecretary</title><style>
body{font-family:system-ui,sans-serif;background:#7a1220;color:#2b1608;margin:0}
.wrap{max-width:980px;margin:auto;padding:24px}header{background:#fff8ec;border:3px solid #d4a017;
border-radius:16px;padding:20px;text-align:center}h1{margin:0;color:#7a1220}
.card{background:#fff8ec;border-radius:14px;padding:16px;margin:16px 0}
input{width:72%;padding:12px;border-radius:10px;border:1px solid #c9a}button{padding:12px 18px;
border:0;border-radius:10px;background:#7a1220;color:#ffd970;font-weight:700;cursor:pointer}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:10px}
.agent{background:#fff;border:1px solid #e5c;border-radius:12px;padding:10px}
.badge{display:inline-block;padding:2px 8px;border-radius:99px;background:#ffe9a8;font-size:12px}
.awaiting_approval{background:#ffd2d2}.done{background:#d8f3dc}li{margin:6px 0}
small{color:#775}</style></head><body><div class="wrap">
<header><h1>📋 大秘书 DaSecretary</h1><p>你睡觉，它干活；你拍板，它跑腿。<br>
<small>Chief-secretary multi-agent assistant · runs on a Fly Sprite · connector keeps keys off-box ·
send/pay/delete always waits for the boss</small></p></header>
<div class="card"><h2>给老大派活 / Give the team a goal</h2>
<input id="goal" placeholder="e.g. Plan a product launch and email the (fictional) customers">
<button onclick="go()">拆解派活</button>
<p><small>Try a risky one — it will stop at the approval gate. Demo data is fictional.</small></p></div>
<div class="card"><h2>小分队 The Team</h2><div class="grid" id="agents"></div></div>
<div class="card"><h2>任务看板 Task Board</h2><div id="tasks">Loading…</div></div>
<div class="card"><h2>记忆 Memory</h2><ul id="mem"></ul><h2>日志 Log</h2><ul id="log"></ul></div>
</div><script>
async function refresh(){let s=await(await fetch('/api/state')).json();
agents.innerHTML=s.agents.map(a=>`<div class="agent">${a.emoji} <b>${a.name}</b><br><small>${a.skill}</small></div>`).join('');
tasks.innerHTML=s.tasks.length?s.tasks.slice().reverse().map(t=>`<div class="card">
<b>${t.goal}</b> <span class="badge ${t.status}">${t.status}</span><p>${t.summary||''}</p>
<ul>${t.subs.map(x=>`<li>${x.agent}: ${x.result}</li>`).join('')}</ul>
${t.status=='awaiting_approval'?`<button onclick="decide('${t.id}',true)">✅ 老大批准 Approve</button>
<button onclick="decide('${t.id}',false)">⛔ 驳回 Reject</button>`:''}</div>`).join(''):'No tasks yet.';
mem.innerHTML=s.memory.map(m=>`<li><b>${m.k}</b>: ${m.v}</li>`).join('');
log.innerHTML=s.log.slice().reverse().slice(0,12).map(l=>`<li>${l.t} ${l.msg}</li>`).join('');}
async function go(){await fetch('/api/tasks',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify({goal:document.getElementById('goal').value})});refresh();}
async function decide(id,ok){await fetch('/api/decide',{method:'POST',headers:{'Content-Type':'application/json'},
body:JSON.stringify({id,ok})});refresh();}
refresh();setInterval(refresh,4000);</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def _json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_GET(self):
        if self.path == "/":
            b = HTML.encode(); self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
        elif self.path == "/api/state":
            with LOCK: s = load()
            self._json({**s, "agents": AGENTS})
        elif self.path == "/health": self._json({"ok": True})
        else: self._json({"error": "not found"}, 404)
    def do_POST(self):
        try: body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        except Exception: return self._json({"error": "bad json"}, 400)
        with LOCK:
            s = load()
            if self.path == "/api/tasks":
                goal = (body.get("goal") or "").strip()
                if not goal: return self._json({"error": "goal required"}, 400)
                t = {"id": uuid.uuid4().hex[:8], "goal": goal, "status": "queued", "subs": []}
                run_task(s, t); s["tasks"].append(t); log(s, f"New goal: {goal[:60]}"); save(s)
                return self._json(t, 201)
            if self.path == "/api/decide":
                for t in s["tasks"]:
                    if t["id"] == body.get("id") and t["status"] == "awaiting_approval":
                        t["status"] = "done" if body.get("ok") else "rejected"
                        t["summary"] = "Boss approved — external action released (demo: simulated, nothing sent)." \
                            if body.get("ok") else "Boss rejected — action cancelled, nothing sent."
                        log(s, f"Boss {'approved' if body.get('ok') else 'rejected'}: {t['goal'][:50]}")
                        save(s); return self._json(t)
                return self._json({"error": "no such pending task"}, 404)
            return self._json({"error": "not found"}, 404)
    def log_message(self, *a): pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    print(f"DaSecretary on http://0.0.0.0:{port}")
    ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()
