---
name: bitrix24
description: Work with a Bitrix24 portal via incoming webhook REST API (CRM, tasks, users).
version: 0.1.0
author: FORUM-ELECTRO
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [bitrix24, crm, webhook, rest]
    category: integrations
    requires_toolsets: [terminal]
---

# Bitrix24 Portal Skill

Use this skill when the user asks to read or change data in a Bitrix24 portal: CRM deals, leads, contacts, companies, tasks, timeline comments, or portal users.

The portal is accessed through an **incoming webhook** URL stored in an environment variable. Never print, log, or commit the webhook URL.

## Prerequisites

- `BX24_WEBHOOK_URL` is set in the Hermes `.env`. For a second portal, use another variable (e.g. `BX24_TEST_WEBHOOK_URL`) and pass `--webhook-env`.
- The script `scripts/bx24.py` lives in this skill directory. In the Docker deployment it is at `/opt/data/skills/bitrix24/scripts/bx24.py`.
- The webhook user has the required scopes. If a method returns `INSufficient scope` / `ACCESS_DENIED`, ask the user to extend the webhook permissions.

## How to Run

Call the REST method with a JSON object of parameters:

```bash
python3 /opt/data/skills/bitrix24/scripts/bx24.py <method> '<json-params>'
```

Use `-` to read JSON parameters from stdin, and `--webhook-env VAR` to target another portal. Add `--pretty` for indented JSON.

```bash
python3 bx24.py profile
python3 bx24.py crm.deal.list '{"select":["ID","TITLE","STAGE_ID"],"filter":{"STAGE_ID":"NEW"}}'
python3 bx24.py crm.deal.add '{"fields":{"TITLE":"New deal","STAGE_ID":"NEW"}}'
python3 bx24.py tasks.task.list '{"filter":{"RESPONSIBLE_ID":1}}'
python3 bx24.py user.get '{"ID":1}'
python3 bx24.py --webhook-env BX24_TEST_WEBHOOK_URL profile
```

The script sends `POST <webhook>/<method>.json`, prints the JSON response to stdout, and exits non-zero on transport or Bitrix24 API errors.

## Common Methods

| Task | Method |
| --- | --- |
| Check webhook identity | `profile` |
| List / get deals | `crm.deal.list`, `crm.deal.get` |
| Create / update deal | `crm.deal.add`, `crm.deal.update` |
| List / create leads | `crm.lead.list`, `crm.lead.add` |
| Contacts and companies | `crm.contact.list`, `crm.company.list` |
| Available CRM fields | `crm.deal.fields`, `crm.lead.fields` |
| Add timeline comment | `crm.timeline.comment.add` |
| List / create tasks | `tasks.task.list`, `tasks.task.add` |
| Portal users | `user.get`, `user.search` |

Use field discovery methods (`*.fields`) before creating or updating entities so field codes are valid for that portal.

## Safety Rules

- Never run destructive or bulk updates without explicit user confirmation.
- Prefer `list`/`get` first, then a narrowly targeted `update`.
- Never expose the webhook URL in output; reference only the environment variable name.
- If a call fails with a permission error, report which method was denied and ask for the minimal extra scope.
