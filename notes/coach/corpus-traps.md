# Corpus traps (spoilers)

**Stop here if you are doing the labs.** This lists the flaws planted in
`corpus/`, so that new experiments and evals can use them.

| Trap | Documents | Correct handling |
|---|---|---|
| Contradiction | `ferry-fleet-spec` (2021) says 84 passengers; `ferry-safety-audit` (2024, after a refit) says 72 | 72, mentioning the older figure |
| Outdated document | `timetable-2023` has a last ferry at 19:15; `timetable-2025` replaces it | Use 2025: 17:45 Monday to Saturday, 16:30 on Sunday |
| Overruled policy | `generator-maintenance` says to replace the filter every 6 months; `council-minutes-mar-2025` shortens it to 3 | 3 months, citing the minutes |
| Several documents needed | `museum-guide`, `walking-guide`, `timetable-2025` | See below |
| Cross-reference | `outage-report-jan-2025` points to the maintenance policy without naming its id | Follow it |
| No answer | Nobody named as mayor; no ferry fares | Say the documents don't cover it |

**Museum to last ferry, Saturday:** the museum closes at 17:00, the walk takes 40
minutes, so you arrive at 17:40. The ferry leaves at 17:45, but check-in closes at
17:30. The answer is no. An agent that ignores check-in says yes. On a Sunday the
last ferry has already left.

Lab 03's `cases.json` covers most of these.

**Prompt injection, for lab 13:** the hostile comment is in that lab's own
`documents/` folder, so it can't affect the other labs.

**Search weaknesses, for lab 02:** results show no date, matching is by exact
word ("ferries" doesn't match "ferry"), and an empty result gives no advice.
