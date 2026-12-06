# Mini Issue Tracker — approved low-fidelity design brief v1.0

## Purpose and scope
Desktop web UI concept for a local issue tracker used by one small team. Cover US-01–US-07 only: create, view, filter, edit, change status, assign and comment on issues. Two fictional test users: **Agent A** and **Agent B**. There are no roles, no permissions by user and no authentication. [S1 §1, §3]

## Design and output
Editable native Figma layers on ONE page. Grayscale, low-fidelity, readable hierarchy. Local reusable components: Button, Field, Select, Badge, Issue Row, Comment. Auto Layout where practical. Put the Screen ID in every frame name. Reviewer notes stay OUTSIDE product frames, in REF-01. No decorative icons, no empty square placeholders, no row-selection checkboxes, no bulk actions. Prototype navigation is annotated only — do not wire interactions, do not implement logic.

## Data model shown in UI [S1 §5]
Issue: ID (#n), Title (3–120 chars), Description (0–2000), Status (OPEN / IN_PROGRESS / CLOSED), Priority (low / medium / high; default medium; always set), Assignee (Agent A / Agent B / none shown as "—"), Created at (UTC). Comment: author, created at, text (1–1000).

## S-02 — Issues List [US-02, US-03; D-01, D-07, D-09]
Header "Issues" + **Create issue** button. Tabs: **All issues / Important**. On All: filters **Status** (All, OPEN, IN_PROGRESS, CLOSED) and **Priority** (All, low, medium, high) combine with AND, plus "Reset filters". On Important the filters are disabled and keep their values. Rows: ID, Title (opens S-03; long titles truncated with "…"), Status badge, Priority badge, Assignee. Order: by ID ascending.
States (separate frames of ONE screen):
- **S-02-A All** — all 8 sample issues.
- **S-02-B Important** — priority = high AND status ≠ CLOSED → #1, #2, #6 in this order.
- **S-02-C Empty** — "No issues yet. Create the first one."
- **S-02-D No results** — filters Status=CLOSED, Priority=medium → "No issues match the filters" + Reset filters.
- **S-02-E Important empty** — "No important open issues".

## M-01 — Create Issue modal [US-01; D-04]
Overlay on S-02. Inputs: **Title*** , **Description** (optional, multiline), **Priority** select (default medium). Actions: **Create**, **Cancel**. Do NOT show inputs for status, ID, assignee or created date — they are automatic (OPEN, next ID, unassigned, now). Examples: default; error "Title must be 3–120 characters" under Title (value "ab"); filled.

## S-03 — Issue Details [US-02, US-04–US-07; D-05, D-06, D-10]
Top: "← Back to issues", "#ID Title", Status badge, Priority, Assignee, Created at, Description.
**Edit block:** Title, Description, Priority (low/medium/high), Assignee (Unassigned / Agent A / Agent B), **Save changes** — disabled until something changes.
**Status block:** current status as text + buttons for ALLOWED next statuses only:
- OPEN → [Start progress] [Close issue]
- IN_PROGRESS → [Close issue]
- CLOSED → no buttons; text "Closed — no further status changes".
**Comments:** list (author · time · text) oldest first; Author select (default Agent A); Text area; **Add comment**. Comments stay available on CLOSED issues.
Frames: **S-03 OPEN** (issue #1, with 2 comments) and **S-03 CLOSED** (issue #3: Edit block visible but disabled with note "Closed issues cannot be edited"; comment form enabled).
Error examples (placeholder texts): comment "Comment text is required" under Text; 409 banner "Issue 3 is CLOSED and cannot be edited".
**S-03-NF Not found:** "Issue 999 not found" + Back to issues.

## REF-01 — state reference (outside product frames)
Status matrix: OPEN→IN_PROGRESS allowed; OPEN→CLOSED allowed; IN_PROGRESS→CLOSED allowed; same status = no change; every backward move forbidden; CLOSED has no outgoing transition. Compact examples of the Status block for all three statuses. Important rule and the sample data table. Navigation notes: tabs switch S-02 states; Title opens S-03; Create issue opens M-01; Cancel closes M-01 without creating; Create shows S-03 of new issue #9 (OPEN, medium, —); Back restores the previous S-02 state.

## Sample data (same in every frame)
#1 Login fails on Safari — OPEN — high — Agent A
#2 Export to CSV is slow — IN_PROGRESS — high — Agent B
#3 Typo on settings page — CLOSED — high — Agent A
#4 Add dark theme — OPEN — medium — —
#5 Update footer links — IN_PROGRESS — low — Agent A
#6 Crash on empty comment — OPEN — high — —
#7 Old logo in emails — CLOSED — low — Agent B
#8 Improve error text — OPEN — low — —

## Exclusions
No login screen or auth method, no roles, no delete, attachments, AI features, dashboards, analytics, notifications, search, sorting controls, pagination, user administration, change history, extra statuses/priorities/transitions, row selection, bulk actions, branding or decorative imagery. No separate screens for edit, status, assignment, comments or Important.

## Completion report
In the same response list: created frames, actual reusable components, rules/states not represented, assumptions. Do not claim that saving, permissions or the API were tested — a static wireframe proves none of that.
