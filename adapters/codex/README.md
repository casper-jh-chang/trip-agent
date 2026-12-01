# Codex (and other single-agent CLIs: OpenCode, Cline, Aider…)

- Codex reads `AGENTS.md` in the repo root automatically. That file is the whole entry point.
- If your Codex build supports skills, `scripts/install_skills.sh codex` links `skills/*` into `~/.codex/skills/`; otherwise the agent reads `skills/<name>/SKILL.md` directly as instructed by `AGENTS.md`.
- No sub-agents needed: the single agent plays the roles in `agents/` one after another, following the state machine in `agents/trip-orchestrator.md`, and resumes from `trips/<slug>/state.json`.
- For parallel research, open several sessions, give each one shard (a platform or district), and point them all at the same `trips/<slug>/`.
