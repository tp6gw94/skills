# Report data

Write one JSON document. Supply `topics` and `unverified` arrays even when empty, and include only topics with findings. Array order is the display order.

```json
{
  "scope": "Worker implementation compared with the approved plan",
  "topics": [
    {
      "title": "Timeouts and limits",
      "findings": [
        {
          "title": "Request timeout · 30 seconds",
          "effect": "The worker aborts requests that are still running at 30 seconds.",
          "evidence": ["src/client.ts:42 (introduced in e7d31cf)"],
          "observed": "The worker log recorded an abort at the deadline."
        }
      ]
    }
  ],
  "unverified": [
    {
      "title": "Log retention",
      "missing": "The active deployment configuration is missing, so the retention period cannot be confirmed.",
      "evidence": ["deploy/service.conf:18"]
    }
  ]
}
```

Put the exact setting or policy in each finding's `title`, its practical effect in `effect`, and evidence of attribution in `evidence`. Add `proposed: true` for plan-only choices. Omit `observed` unless there is runtime evidence, and omit `rationale` unless it was recorded. For unverified candidates, `evidence` is optional; describe what is missing in `missing`.

Run from the skill directory, using absolute input and output paths:

```sh
node render.mjs /path/to/report.json /path/to/decision-audit.html
```

The HTML embeds the data and works without the JSON file, an internet connection, or a server. Deliver the HTML, not the intermediate JSON.
