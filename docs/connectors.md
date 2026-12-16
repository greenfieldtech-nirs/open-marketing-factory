# Connector slots

The factory names capabilities, not vendors. Each slot is filled at setup by whichever tool the team uses. Roles must look up the slot in `marketing/connectors.md` before calling a tool, and fall back to a file deliverable when the slot is `none`.

Prefer MCP connectors, because they work in claude.ai, Claude Code and OpenCode. Any tool that has an API but no MCP server can be wrapped in an automation-slot workflow, such as n8n, and called through that.

Availability notes were checked in December 2026. Check again before relying on them.

| Slot | Used for | Example tools | Required |
|---|---|---|---|
| work-tracker | Campaign issues, subtasks, progress, journal, approval gate | YouTrack (MCP), Jira, Linear, GitHub Issues | Strongly recommended |
| automation | Adapter layer for API-only tools; scheduled jobs | n8n (directory connector), Zapier, Make | Recommended |
| design | Visuals, brand kit, resizing, export | Canva (MCP), Figma (MCP, read) | Recommended |
| email-campaigns | Newsletters, campaign drafts, segments, results | Brevo, Mailchimp, Klaviyo, HubSpot Email (all MCP) | Optional |
| mail-merge | Personalised and transactional sends from a list | Mailgun (official local MCP), Gmail plus Sheets | Optional |
| crm | Contacts, segments, creator records | HubSpot, Salesforce (MCP) | Optional |
| analytics | Traffic, conversions, campaign results | Google Analytics 4 (official MCP, read-only by default) | Optional |
| search-console | Search queries, indexing | Google Search Console (community MCP or API via automation) | Optional |
| seo-data | Keywords, backlinks, competitors, AI visibility | Semrush, Ahrefs incl. Brand Radar (MCP) | Optional |
| social-scheduling | Drafting and scheduling posts, post metrics | Buffer (MCP), Metricool | Optional |
| social-native | Reading a network directly | X (official XMCP), LinkedIn/Meta via APIs or automation | Optional |
| community | Forum and chat | Discourse (official MCP), Discord (bot via automation) | Optional |
| community-intelligence | Who is active across channels | Common Room (MCP) | Optional |
| code-host | Sample apps, docs PRs, developer issues | GitHub (official MCP) | Optional (DevRel) |
| video-research | Creator and topic research | vidIQ (MCP) | Optional |
| second-opinion-model | Independent reviewer from another model family | Kimi, GPT, Gemini via API through the automation slot | Optional |
| cms | Read existing pages, push drafts | WordPress (MCP), headless CMS via automation | Optional |
| ads | Read-only spend reports | Google Ads, Meta Ads (official MCP) | Optional, read-only |
| content-generator | External social content tools | Holo and similar (often no API: hand-off brief) | Optional |
| messaging | Approval pings and notifications | Slack (MCP) | Optional |
| storage | Shared brand assets and deliverables | Google Drive (MCP) | Optional |

## Write actions by slot

Write actions only run after the approval gate is met:

- email-campaigns and mail-merge: create a draft freely; send only after approval.
- social-scheduling: create drafts or paused posts freely; publish or schedule only after approval.
- cms: create drafts freely; publish only after approval.
- ads: never write. Changes to ads are made by a person.
- community: draft answers freely; posting is done by a person.
