# Open Marketing Factory

An AI marketing team, packaged as agent skills. You talk to one **marketing manager**. It writes the brief, routes the work to 14 specialist roles, runs the checks, sends everything through a brand review, and brings back one package for you to approve. Nothing is published, sent or spent until a person approves it.

It follows the model of [Open Software Factory](https://github.com/open-software-factory/software-factory), applied to marketing instead of code:

| Software factory | Marketing factory |
|---|---|
| Work item | Campaign brief, as a work-tracker issue |
| Builder agent following a skill | Role skills (copywriter, SEO, ...) |
| `osf` commands for fixed steps | `campaign.py` and `check_copy.py` |
| Deterministic checks gate the change | Length, banned-term, placeholder and disclosure checks gate the copy |
| Independent reviewer (another model family) | `mf-brand-reviewer`, optionally with a second-opinion model |
| Journal per work item | `journal.md` per campaign, mirrored to tracker comments |
| Opens a PR, never merges | Prepares drafts, never publishes without approval |

## The team

| Skill | Role |
|---|---|
| `marketing-manager` | **Entry point.** Intake, brief, routing, review loop, approval package, setup |
| `mf-strategist` | Positioning, messaging, angle, calendar |
| `mf-market-researcher` | Market, competitor and audience research with sources |
| `mf-copywriter` | Headlines, landing pages, ads, captions, CTAs |
| `mf-content-writer` | Blog posts, guides, case studies, whitepapers |
| `mf-seo-specialist` | Keyword briefs, on-page and technical SEO |
| `mf-geo-specialist` | Visibility in AI answers: answer-first content, schema, citations, monitoring |
| `mf-social-media-manager` | Native posts per network, calendars, scheduling drafts |
| `mf-email-marketer` | Newsletters, campaigns, sequences, mail merge |
| `mf-graphic-designer` | Visuals through the design tool |
| `mf-marketing-analyst` | Tracking plans, reports, experiments |
| `mf-devrel-community` | Tutorials, sample apps, docs fixes, community answers, talks |
| `mf-brand-characters` | AI brand characters, always disclosed as AI |
| `mf-influencer-outreach` | Find, brief and track real creators |
| `mf-brand-reviewer` | Reviews every deliverable and runs the checks |

## Install

### Claude Code (plugin)

```
/plugin marketplace add <owner>/open-marketing-factory
/plugin install open-marketing-factory@open-marketing-factory
```

The skills then appear as `/open-marketing-factory:marketing-manager` and so on.

### OpenCode

OpenCode reads skills from `~/.config/opencode/skills`, `~/.claude/skills` and `~/.agents/skills`. Clone the repo, then either:

```
scripts/install.sh opencode --link
```

or add the folder to `opencode.json`:

```json
{ "skills": ["/path/to/open-marketing-factory/skills"] }
```

### Claude app (claude.ai)

```
scripts/package-claude-ai.sh
```

Upload each zip from `dist/claude-ai/` under Settings > Capabilities > Skills. Code execution must be on for the scripts. In the app, the `marketing/` workspace lives in the conversation's sandbox, so keep your brand kit in a Project's knowledge and paste it in at setup.

### Without a plugin (any agent that reads `SKILL.md`)

```
scripts/install.sh claude     # or: agents, or any directory
```

## First run

Say: **"Marketing manager, set up the factory."** Setup creates a `marketing/` workspace in your project and walks through the connector slots. It asks which work tracker, automation server, design tool, email tools, CRM, analytics and so on you use, then checks each connection and starts your brand kit. See [docs/connectors.md](docs/connectors.md).

Then try: *"Plan a launch for our new SMS API: a blog post, a newsletter and three LinkedIn posts."*

## Requirements

- Python 3.8+ for the two helper scripts (standard library only).
- Connectors (MCP servers) for the tools you want the factory to use. Every slot is optional, and without one the factory delivers files instead.

## Docs

- [docs/architecture.md](docs/architecture.md): how the factory works
- [docs/connectors.md](docs/connectors.md): slots and tools
- [docs/contributing.md](docs/contributing.md): adding a role or a check

## Licence

MIT. See [LICENSE](LICENSE).
