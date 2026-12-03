# trip-agent

English · [中文](./README.md)

**Plan a trip in mainland China the way a local friend would, with any coding agent.**

It researches real recommendations on Xiaohongshu, Dianping and Ctrip, filters out paid posts and tourist traps, helps you pick hotels, writes a day-by-day roadbook, and builds a page-flip map site: routes along real streets, landmark cards, an offline single-file copy, and optional deployment.

Example: **[Xiamen, 5 days](https://xiamen-5days.netlify.app)** (sources in [`examples/xiamen-2026/`](./examples/xiamen-2026/)). The roadbook and the site are in Chinese, because the research happens on Chinese platforms.

**Agent-agnostic.** Claude Code, Codex, Cursor, Gemini CLI, DeepSeek, Cline, OpenCode: any agent that can read files and run commands gets the same result.
- Know-how lives in Markdown (`skills/`, `agents/`).
- Deterministic steps run as scripts (`bin/trip`).
- Progress lives in files (`trips/<slug>/state.json`), so another session or another agent can resume.

## What makes it different
- **Your needs become explicit search criteria, and searching starts only after you confirm them.** Each criterion says whether it came from you, from a default rule, or from the agent's own proposal. The agent does not judge for you with its own standards, such as rankings, "not trendy", or "close to the sights".
- **It uses your own logged-in browser** to read posts and their comments, like a person would.
- **Two sources must agree**: a genuine Xiaohongshu recommendation and a Dianping listing that shows the place is open.
- **Every rule comes from a real correction** by a traveller. They are listed in [`docs/RULES.md`](./docs/RULES.md) (Chinese) and checked by `trip validate` and `trip qa`.

## Get started

You need a computer (Windows or Mac) and an AI tool that can work on it: Claude Code, Codex, Cursor, Gemini CLI, or a DeepSeek-based harness. No technical setup on your side: the AI installs everything.

Paste this to your AI tool, with your own trip at the end:

> Download https://github.com/casper-jh-chang/trip-agent to my computer, set it up as its AGENTS.md says, then plan my trip: 4 days in Quanzhou in March for two; we like old streets and street food; I want the web page and an offline copy.

The first setup takes about 5–15 minutes. Then answer its questions; it stops at every decision:

```mermaid
flowchart LR
  A[Your preferences] --> B[Search criteria<br/>you confirm]
  B --> C[Day skeleton]
  C --> D[Research and hotels]
  D --> E[Automatic checks]
  E --> F[Map site]
```

## Install (for developers)

One command: `./bin/setup` on macOS / Linux, `bin\setup.cmd` on Windows. It finds or installs Python, creates `.venv`, installs the dependencies (switching to a domestic mirror when PyPI or npm is slow), sets up browser QA with the Chrome or Edge already on the computer, and ends with `trip doctor`. Add `--dev` (`-Dev` on Windows) for the test tools. Safe to re-run. Manual steps and troubleshooting: [docs/guide/01-install.md](./docs/guide/01-install.md) (Chinese).

On Windows, read every `./bin/trip` in the docs as `bin\trip.cmd`. Agent notes are in [`docs/harness/`](./docs/harness/). Research needs a browser with your logins; Ego Lite is recommended, see [`skills/trip-browser`](./skills/trip-browser/SKILL.md).

## What is in the repo

| | |
|---|---|
| [`skills/`](./skills/) | 11 skills: intake · criteria · research · hotel · planner · map · art · web · qa · deploy · browser |
| [`agents/`](./agents/) | 4 roles: orchestrator · researcher · hotel-scout · builder |
| [`tripkit/`](./tripkit/) · [`bin/trip`](./bin/trip) | Map rendering (maptoposter style), street routes, page template, single-file bundle, art post-processing, weather, validation, browser QA, comparison against the golden example |
| [`tests/`](./tests/) | Offline tests on two real trips (Xiamen golden example, Jinan test run); run in CI on every push |
| [`examples/`](./examples/) | The Xiamen golden example |
| [`docs/`](./docs/) | Tutorial, agent setup, rules, design notes (mostly Chinese) |

## Responsible use
- It drives only your own logged-in browser accounts. It has no way around logins, captchas or anti-bot checks, and hands those to you.
- It never likes, comments, posts or orders. Quotes are kept to 15 characters plus a link.
- A public deployment exposes your travel dates and hotels, so it asks before deploying.

## Contributing and license
- Issues and pull requests are welcome: see [CONTRIBUTING.md](./CONTRIBUTING.md) and [CHANGELOG.md](./CHANGELOG.md).
- License: MIT. Map themes and road styles come from [maptoposter](https://github.com/originalankur/maptoposter) (MIT); map data © OpenStreetMap contributors (ODbL).
