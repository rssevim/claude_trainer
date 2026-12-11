---
name: data-report
description: Produces the company's standard weekly data report (summary statistics, highlights, recommendations) as Markdown from a CSV file. Use it when the user asks for a report, summary, analysis or "weekly report" for a CSV.
argument-hint: <csv-file>
allowed-tools: Read, Bash(python3 *)
---

# Weekly data report

Input file: `$ARGUMENTS` (if not given, ask the user).

## Steps
1. DO NOT COMPUTE the statistics YOURSELF. Run this script and use its output:
   `python3 ${CLAUDE_SKILL_DIR}/scripts/stats.py $ARGUMENTS`
   The script produces count, mean, min, max and sum for the numeric columns.
2. For the report format and tone rules, read [report-guide.md](report-guide.md).
3. Write the report following the template in the guide and save it as `report_<file-name>.md`.
4. If the script errors, show the error to the user; don't fill in the numbers by guessing.

## Definition of done
- All numbers come from the script output.
- The report contains every section in the guide.
