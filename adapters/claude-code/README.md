# Claude Code

- `CLAUDE.md` in the repo root points to `AGENTS.md`; Claude Code loads it automatically.
- Skills: `scripts/install_skills.sh claude` links every `skills/*` into `~/.claude/skills/` (or use them in place from the repo).
- Sub-agents: copy or link `adapters/claude-code/agents/*.md` into `.claude/agents/` (project) or `~/.claude/agents/` (user). The main session plays `trip-orchestrator`; research shards and the builder run as sub-agents in parallel.
- Browser: Ego Lite (`ego-browser` CLI) recommended; the built-in browser or Claude in Chrome also work (see `browser/README.md`).
