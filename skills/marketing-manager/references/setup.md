# First-time setup

Setup works like an installer wizard. It creates the team's `marketing/` workspace, fills the connector slots, and starts the brand kit. It takes about 10 minutes. Ask one group of questions at a time and offer a sensible default for each.

## 1. Create the workspace

Run:

`python3 <marketing-manager skill directory>/scripts/campaign.py setup`

This copies the templates into `./marketing/` and leaves any existing file alone:

```
marketing/
  factory.md          # company basics, approval rules, settings
  connectors.md       # which tool fills each slot
  brand/
    voice.md          # tone, words we use and avoid, examples
    audiences.md      # personas and what they care about
    products.md       # products, features, proof points, links
    banned-terms.txt  # one term per line; checked by script
    characters/       # AI brand character sheets (optional)
  campaigns/          # one folder per campaign
```

## 2. Company basics (fills `factory.md`)

Ask for: company name, website, one-line description, main markets and languages, and who approves marketing output (name, or the tracker user). Offer to draft the rest by reading the website, if a web tool is available. Mark anything drafted that way as "draft, please confirm".

## 3. Connector slots (fills `connectors.md`)

Go through the slots in `references/connectors-catalog.md`, in this order: work tracker, automation, design, email campaigns, mail merge, CRM, analytics, social scheduling, community, second-opinion model, CMS, and then the optional ones.

For each slot:

1. Ask which tool the team uses. Show the examples from the catalog, with "none" as an option.
2. Check whether a matching tool is available in this session (an MCP tool whose name or description fits). If it is, make one harmless read call, such as listing projects or getting the account, to prove it works.
3. Record the slot in `connectors.md` as `connected`, `configured-not-verified`, or `none`, with the tool name and any settings. For the work tracker, record the project and the state names (see `references/work-tracker.md`).
4. If the tool isn't connected, tell the user how to add it: as a claude.ai connector, with `claude mcp add` in Claude Code, or in `opencode.json` under `mcp` for OpenCode. They can carry on without it.

Never ask for or store API keys or passwords in these files. Keys belong in the tool's own connector setup or in environment variables.

## 4. Brand kit

Ask the user to paste or point to existing brand material: a style guide, the website, good past posts. Draft `voice.md`, `audiences.md` and `products.md` from it, show a short summary, and ask for corrections. Seed `banned-terms.txt` with the user's list, plus generic claims the team wants to avoid, such as "best-in-class", "revolutionary" or "guaranteed".

## 5. Finish

Write the date and a summary of the setup into `factory.md`, and show the user:

- the slots that are connected, and the ones that are missing
- what still works without the missing slots (file deliverables)
- an example request to try, such as "Plan a launch for <product>, with a blog post, a newsletter and 3 LinkedIn posts"
