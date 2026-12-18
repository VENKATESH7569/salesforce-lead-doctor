# Good first issues

Seeded issues for new contributors. File each one on GitHub with
the `good first issue` and `help wanted` labels.

## 1. Add a second-file diff mode

Title: Add a diff mode comparing two leads exports

Description: Add a `--diff OLD.csv` flag that compares two
exports by Salesforce Id, falling back to normalised email,
and reports leads added, leads removed, and leads whose
owner, status, rating or converted flag changed since the old
export. A quarterly pipeline clean then answers "what changed
since last quarter" without a spreadsheet VLOOKUP session.
The normal audit of the new file still runs.

Difficulty: Medium

Acceptance criteria: diffing the sample against the clean
file lists the added and removed leads; an owner or status
change on a shared Id is reported with old and new values;
JSON gains a `diff` block; running without `--diff` is
byte-identical to today; tests cover added, removed, changed
and unchanged.

## 2. Extend the domain lists from a data file

Title: Load domain typo, disposable and free-mail lists from a data file

Description: The typo, disposable and free-mail domain lists
are small and built in on purpose, but contributors keep
finding new obvious cases, and some teams have house domains
they want treated as role or free-mail. Move the lists into a
plain text data file shipped with the package, keep the
built-in defaults when the file is absent, and add a
`--domains-file` flag so a team can supply its own additions
without editing code. No network fetching: the file is
local, like everything else in this tool.

Difficulty: Easy

Acceptance criteria: a fixture with a custom typo domain in
the data file warns with the mapped correction; a missing
data file falls back to the built-in lists; the clean,
warnings-only and sample files report exactly as before;
README and CHANGELOG note the flag; tests cover the custom
file, the fallback and a malformed line.

## 3. Report hygiene by owner

Title: Break stale, never-contacted and missing-field counts down by owner

Description: The summary counts leads by status, rating and
source, and counts stale leads overall, but not by owner, so
one rep's neglected book hides inside the total. When an
owner column exists, report per owner: leads, open, stale,
never-contacted New, missing email, missing phone and
cleanup candidates, in the text and JSON reports. That is
the table that decides whose list needs a working session.
Leads with no owner get their own row, since they are
already a finding.

Difficulty: Easy

Acceptance criteria: a fixture with two owners reports the
exact per-owner counts; files without the column report
exactly as before; JSON gains a `by_owner` block only when
the column exists; tests cover the two-owner fixture, the
unowned row and the absent column.

## 4. Warn on leads with no activity owner match

Title: Flag open leads whose company domain matches no converted account domain in the export

Description: The website mismatch check catches an email
domain that disagrees with the lead's own Website field, but
a work address at a domain that appears nowhere else in the
export, attached to a company whose other leads all use a
different domain, usually means a wrong company association
or a person who changed jobs. Add an opt-in
`--domain-mismatch` flag (default off) that warns when a
lead's company has at least three other leads sharing one
email domain and this lead's domain is neither that domain
nor a free-mail domain. Opt-in because small exports and
multi-domain companies make the signal noisy.

Difficulty: Medium

Acceptance criteria: a fixture with four leads at one
company, three on the company domain and one on a stranger
domain, warns only when the flag is set; free-mail leads are
not double-flagged; companies below the size threshold never
warn; README documents the flag and the code; tests cover
the flag on, the flag off and the threshold edge.
