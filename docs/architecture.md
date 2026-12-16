# Architecture

## The parts

| Part | Owns | Where |
|---|---|---|
| Marketing manager skill | Intake, brief, routing, review loop, approval package, setup | `skills/marketing-manager/` |
| Role skills | Work that needs judgement, one role each | `skills/mf-*/` |
| Scripts | Fixed, repeatable steps: workspace, campaign IDs, journal, copy checks | `skills/marketing-manager/scripts/`, `skills/mf-brand-reviewer/scripts/` |
| Connector slots | Contact with outside tools, chosen per install | `marketing/connectors.md` (in the team's project) |
| Brand kit | The house rules: voice, audiences, products, banned terms, characters | `marketing/brand/` |
| Workspace | Campaigns: brief, plan, journal, deliverables | `marketing/campaigns/<id>/` |
| Work tracker | The team's view: issues, states, comments, the approval gate | The tracker in the work-tracker slot |

The plugin folder holds no team data, so updating the plugin never touches a team's brand kit or campaigns.

## Who calls whom

- The user talks only to `marketing-manager`.
- The manager loads role skills, and runs them in subagents when the agent supports that.
- Roles call tools only through their slots, and call scripts for the fixed steps.
- `mf-brand-reviewer` runs `check_copy.py` on every text deliverable. A failed check is always must-fix.
- Every event is written to `journal.md` and, when a tracker is connected, as an issue comment.

## A request, end to end

```
user -> marketing-manager
          | setup done? (marketing/factory.md)
          | brief.md + tracker issue (state: Brief)
          | plan.md + subtasks (routing.md)
          v
        role skill(s) -> deliverables/ -> mf-brand-reviewer (checks + lenses, up to 3 rounds)
          v
        approval package -> tracker: Awaiting Approval
          v  (person sets Approved)
        manager performs only the approved actions -> tracker: Published
```

## The approval gate

Before any action that leaves the factory (publish, send, post, schedule, spend, outreach), the manager re-reads the tracker issue and goes ahead only if it is **Approved**, or if the user approves in their own words in the conversation. Comments on an issue never count as approval. Drafts, paused posts and test sends to the approver are allowed before approval.

## Design choices

- **Capabilities, not vendors.** Roles name slots ("email-campaigns"), and `connectors.md` maps each slot to a tool. It's an interface with interchangeable adapters behind it.
- **Portable skills.** Plain `SKILL.md` folders, with no agent-specific features required, so the same files work in Claude Code, OpenCode and the Claude app.
- **Honest gaps.** A missing slot produces a file deliverable and a clear note, never a silent skip.
- **Real people stay real.** No invented testimonials, AI characters always disclosed, creator content always labelled, and a person posts in developer communities.
