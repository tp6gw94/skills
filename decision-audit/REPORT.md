# Report data

Write one JSON document. Supply `topics` and `unverified` arrays even when empty, and include only topics with findings. Array order is the display order.

```json
{
  "scope": "Report export compared with the approved plan",
  "topics": [
    {
      "title": "Report export",
      "findings": [
        {
          "title": "Exports are queued instead of generated during the request",
          "effect": "When someone clicks Export, the server confirms that the export is queued rather than returning a file. A background worker picks up the job and generates the file later.",
          "evidence": ["src/exports.ts:42 and src/worker.ts:18 (introduced in e7d31cf)"],
          "observed": "In the local test, the server returned HTTP 202 before the file existed."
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

## Write each finding to stand alone

The viewer shows one finding at a time. Assume the reader knows the task but has not read the code or the neighboring findings.

1. Name the chosen behavior in `title`, including the exact value or rule that distinguishes it from the alternatives. Lead with what the setting controls rather than its identifier.
2. Use the first sentence of `effect` for the trigger and the consequence the user, operator, or reviewer needs to know. Put API calls, field names, and storage details after the consequence. For a handoff, say who does what now and who does what next, as far as the evidence shows. For a limit, say what it applies to and what happens when it is reached. When extending an existing rule, distinguish the new scope from what stayed the same.
3. Introduce internal terms by their role in this finding: name what the ID identifies, what the status means, or what the component does. Keep exact values and any identifier that is itself part of the decision in `title` or `effect`; use `evidence` for source references.

Put attribution in `evidence`. Add `proposed: true` for plan-only choices. Keep expected behavior in `effect` and actual results in `observed` only when there is runtime evidence. Use `rationale` only for a recorded reason; a consequence is not evidence of intent. For unverified candidates, name the specific evidence missing in `missing`; `evidence` is optional.

## Open in a terminal

The JSON is the report. The two-pane terminal viewer is the default so the same file can be opened without a Herdr-specific mod or a browser. The HTML export is for sharing a standalone file or reading without a terminal.

Open the JSON in an interactive terminal with Python 3.9 or newer and its `curses` module (macOS, Linux, or WSL):

```sh
python3 /path/to/decision-audit/view.py /path/to/report.json
```

The left pane lists all findings by topic. The right pane opens on the first finding. Press `j` for the next finding, `k` for the previous one, `d` and `u` to scroll the detail, or `q` to quit. Arrow and Page keys also work. The viewer is read-only and works offline.

## Open in Herdr

Read `herdr-app --skill`, then use `herdr-app ls` and `herdr-app status` to locate the current or audited workspace's space on the machine that holds the report. Pass the absolute paths to the Python interpreter, bundled viewer, and JSON as separate arguments. Open a named, focused tab, then check `herdr-app status` to confirm it is shown and did not fail to launch. This opens the standalone TUI, not a mod.

```sh
argv=$(python3 -c 'import json, sys; print(json.dumps(sys.argv[1:]))' "$python" "$viewer" "$report")
herdr-app do tab.new --space "$space_id" --name '決策稽核' --folder "$(dirname "$report")" --argv "$argv"
```

If the CLI is not on `PATH`, try its local install at `$HOME/.local/bin/herdr-app` before treating it as unavailable.

## Render HTML

Run from the skill directory, using absolute input and output paths:

```sh
node render.mjs /path/to/report.json /path/to/decision-audit.html
```

The HTML embeds the data and works without the JSON file, an internet connection, or a server. Deliver the HTML, not the intermediate JSON.
