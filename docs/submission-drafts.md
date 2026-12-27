# Submission drafts (DO NOT submit/post without Alex confirming)

## Fly.io Hack-mas — description draft
**DaSecretary （大秘书）** is a chief-secretary personal agent that lives on a Fly
Sprite. Give it one goal and it breaks the job down, dispatches five sub-agents
(research, writing, analysis, engineering, review) by strength, and reports back
on a task board with persistent memory and an audit log. It calls external
services through a Sprites connector, so API keys never enter the Sprite. Its
signature rule, learned from real chief-secretary work: any send / pay / delete /
post action stops at an approval gate until the boss says yes. 你睡觉，它干活；
你拍板，它跑腿。
- Code: <repo link TBD — needs Alex GitHub>
- Demo: <Sprite URL TBD> + assets/demo-poster.png
- Social post draft (X/Bluesky/LinkedIn/Reddit, tag @flydotio): "Meet DaSecretary,
  my chief-secretary agent on a Fly Sprite 📋 One goal in, five sub-agents out —
  and it never sends/pays/deletes without my approval. Built for Hack-mas. @flydotio"

## Zyrelyx — architecture + walkthrough draft
Architecture: Orchestrator (chief secretary) → task decomposition → specialist
sub-agents (tool use via Sprites connector gateway, keys off-box) → reviewer →
approval gate for irreversible actions → persistent state/memory + audit log.
Error handling: connector failure falls back to local rules; invalid input 400;
corrupt state reseeds; every decision logged.
Walkthrough video script (~2 min): 0:00 hook "my AI secretary runs a team";
0:15 give a safe goal, watch breakdown + board; 0:45 give a risky goal
("email customers, delete list") — gate stops it; 1:10 reject, then approve path;
1:30 memory/log + connector key-safety; 1:50 close with slogan.
Still needed: Devpost registration (Alex login), live deployment URL, public
repo, recorded walkthrough. Deadline Sydney 2027-01-01 02:15.

## Verified rules (2026-12-26 web check)
- Hack-mas 26 Dec–1 Jan; agent on Sprites + ≥1 connector; built during event;
  submit code+demo+description before midnight PST 1 Jan (= Sydney 2 Jan 19:00);
  share post tagging @flydotio. Prizes $2500/$1500/$1000 Ugliest Sweater.
- Free plan: $1 credit no card (expires 7 days from signup — Alex registered
  ~21 Dec, so likely expires ~28 Dec: deploy soon or it lapses); $5/mo usage
  only after adding a card. Sprites metered $0.0385/vCPU-hr active.
- Connector: holds the API key; agent calls via Sprites gateway; key never
  enters the Sprite.
