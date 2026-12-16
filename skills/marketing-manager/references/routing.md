# Routing: who does what, in what order

The manager routes work the way a front controller routes requests: it reads the request type, then calls the right handlers in order. In the playbooks below, an arrow means "depends on", and items in square brackets can run in parallel. `mf-brand-reviewer` always runs last on every deliverable.

## Playbooks

| Request | Playbook |
|---|---|
| Product or feature launch | strategist (angle and messages) → [content-writer blog post, copywriter landing copy, email-marketer announcement, social-media-manager posts, graphic-designer visuals, devrel-community tutorial if developer-facing] → seo-specialist and geo-specialist optimise web copy → analyst sets UTM and success metrics |
| Blog post or article | (market-researcher if facts are needed) → seo-specialist keyword brief → content-writer → geo-specialist answer-first pass → graphic-designer header image → social-media-manager promo posts |
| Newsletter or email campaign | strategist (only if there is no angle yet) → email-marketer → copywriter subject lines if needed → graphic-designer if visuals are needed |
| Mail merge | email-marketer (template, merge fields, list check) |
| Social posts or calendar | strategist (themes) → social-media-manager → graphic-designer |
| Landing page or ad copy | copywriter → seo-specialist → graphic-designer |
| SEO audit or plan | seo-specialist (with market-researcher for competitors) |
| AI visibility or GEO | geo-specialist (shares keyword data with seo-specialist) |
| Competitor or market question | market-researcher → strategist (so-what) |
| Performance report | marketing-analyst |
| Developer content (tutorial, sample app, docs fix, talk) | devrel-community → seo-specialist for anything public on the web |
| Community answers or digest | devrel-community |
| Brand character content | brand-characters (+ graphic-designer for visuals) → social-media-manager to schedule |
| Creator or influencer campaign | strategist (goals) → influencer-outreach → analyst (tracking links) |
| Positioning or messaging | market-researcher → strategist |

## Picking roles for an unlisted request

1. What is the final artefact? The role that produces it is the main role.
2. What does that role need first? Add those roles before it.
3. Is it public on the web? Add seo-specialist and geo-specialist.
4. Does it need visuals? Add graphic-designer.
5. Keep it small. Two or three roles is normal; more than six usually means the request should be split.

## Effort guide

- Quick ask, such as "3 LinkedIn post ideas": one role plus the reviewer, with no tracker subtasks; just comment on the issue.
- Standard ask, such as a blog post or a newsletter: full flow with a brief.
- Campaign, such as a launch: full flow, a calendar in `plan.md`, and tracker subtasks.
