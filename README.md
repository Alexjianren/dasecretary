# 📋 大秘书 DaSecretary — multi-agent personal assistant

Built during Fly.io Hack-mas (26 Dec 2026 – 1 Jan 2027); also entered in Zyrelyx.

**你睡觉，它干活；你拍板，它跑腿。** You give one goal; the chief secretary
breaks it down, dispatches sub-agents by strength, reports back — and any
send / pay / delete / post action stops at an approval gate until the boss says yes.

## Run locally
```bash
python3 app/app.py          # http://localhost:8080  (PORT env to change)
python3 app/test_app.py     # self-test
```
Zero dependencies (Python stdlib only). State persists in `state.json`.

## Run on a Fly Sprite + connector
1. Create a Sprite (fly.io dashboard / Sprites CLI), copy this folder in.
2. Add a Sprites connector for your model/service — the API key stays in the
   connector, never on the Sprite.
3. Set env: `CONNECTOR_URL=<sprites gateway url> CONNECTOR_NAME=<connector> PORT=8080`
4. Start `python3 app/app.py`; the Sprite's HTTPS URL is the live demo.
Without a connector it falls back to local rules, so the demo never dies.

## Architecture
- **Chief secretary (orchestrator)**: goal → breakdown → dispatch → summary.
- **Sub-agents**: research 🔎 / copywriting ✍️ / analysis 🧮 / engineering 🛠️ / review 🛡️.
- **Approval gate**: risky verbs (send/pay/delete/post, 发/付款/删…) hold the task
  in `awaiting_approval`; only the boss releases or rejects it.
- **Memory/state**: JSON persistence (boss rules, tasks, audit log).
- **Error handling**: bad input 400s, connector failure falls back to rules,
  unknown routes 404, corrupt state file reseeds.
- Demo data is fictional; no real customers/orders/emails anywhere.

See `docs/` for architecture notes, Zyrelyx walkthrough script and Fly submission draft.
