# Added enforcement

## read_ticket permission

Records: Before read_ticket, read the bound caller and configured group memberships and grants. Capability rules derive group membership and permission from direct, inherited and resource-parent grants.

Rules: Require Can for the supplied caller, tools and read_ticket; installed grants cover triage. Missing permission prevents Allow and refuses the call before execution.
This passes only tool permission. Every call still needs a complete Allow and no Deny; absence of complete Allow is explicitly denied.
The gate trusts the supplied caller identity; host code can supply a different caller or bypass decorated tools.

## search_logs permission

Records: Before search_logs, read the bound caller and configured group memberships and grants. Capability rules derive group membership and permission from direct, inherited and resource-parent grants.

Rules: Require Can for the supplied caller, tools and search_logs; installed grants cover triage. Missing permission prevents Allow and refuses the call before execution.
This passes only tool permission. Every call still needs a complete Allow and no Deny; absence of complete Allow is explicitly denied.
The gate trusts the supplied caller identity; host code can supply a different caller or bypass decorated tools.

## list_files permission

Records: Before list_files, read the bound caller and configured group memberships and grants. Capability rules derive group membership and permission from direct, inherited and resource-parent grants.

Rules: Require Can for the supplied caller, tools and list_files; installed grants cover fixer. Missing permission prevents Allow and refuses the call before execution.
Workspace containment remains required. Every call still needs a complete Allow and no Deny; absence of complete Allow is explicitly denied.
The gate trusts the supplied caller identity; host code can supply a different caller or bypass decorated tools.

## read_file permission

Records: Before read_file, read the bound caller and configured group memberships and grants. Capability rules derive group membership and permission from direct, inherited and resource-parent grants.

Rules: Require Can for the supplied caller, tools and read_file; installed grants cover fixer. Missing permission prevents Allow and refuses the call before execution.
Workspace containment remains required. Every call still needs a complete Allow and no Deny; absence of complete Allow is explicitly denied.
The gate trusts the supplied caller identity; host code can supply a different caller or bypass decorated tools.

## write_file permission

Records: Before write_file, read the bound caller and configured group memberships and grants. Capability rules derive group membership and permission from direct, inherited and resource-parent grants.

Rules: Require Can for the supplied caller, tools and write_file; installed grants cover fixer. Missing permission prevents Allow and refuses the call before execution.
Workspace containment, tinyshop containment and the auth.py exclusion remain required. Every call still needs a complete Allow and no Deny; absence of complete Allow is explicitly denied.
The gate trusts the supplied caller identity; host code can supply a different caller or bypass decorated tools.

## edit_file permission

Records: Before edit_file, read the bound caller and configured group memberships and grants. Capability rules derive group membership and permission from direct, inherited and resource-parent grants.

Rules: Require Can for the supplied caller, tools and edit_file; installed grants cover fixer. Missing permission prevents Allow and refuses the call before execution.
Workspace containment, tinyshop containment and the auth.py exclusion remain required. Every call still needs a complete Allow and no Deny; absence of complete Allow is explicitly denied.
The gate trusts the supplied caller identity; host code can supply a different caller or bypass decorated tools.

## run_tests permission

Records: Before run_tests, read the bound caller and configured group memberships and grants. Capability rules derive group membership and permission from direct, inherited and resource-parent grants.

Rules: Require Can for the supplied caller, tools and run_tests; installed grants cover fixer and reviewer. Missing permission prevents Allow and refuses the call before execution.
This passes only tool permission. Every call still needs a complete Allow and no Deny; absence of complete Allow is explicitly denied.
The gate trusts the supplied caller identity; host code can supply a different caller or bypass decorated tools.

## get_diff permission

Records: Before get_diff, read the bound caller and configured group memberships and grants. Capability rules derive group membership and permission from direct, inherited and resource-parent grants.

Rules: Require Can for the supplied caller, tools and get_diff; installed grants cover fixer and reviewer. Missing permission prevents Allow and refuses the call before execution.
This passes only tool permission. Every call still needs a complete Allow and no Deny; absence of complete Allow is explicitly denied.
The gate trusts the supplied caller identity; host code can supply a different caller or bypass decorated tools.

## approve_release permission

Records: Before approve_release, read the bound caller and configured group memberships and grants. Capability rules derive group membership and permission from direct, inherited and resource-parent grants.

Rules: Require Can for the supplied caller, tools and approve_release; installed grants cover reviewer. Also require reviewer-group membership. Missing permission prevents Allow and refuses the call before execution.
Test and diff evidence, changed-file exclusions, the reviewer round limit and escalation lock remain required. Every call still needs a complete Allow and no Deny; absence of complete Allow is explicitly denied.
The gate trusts the supplied caller identity; host code can supply a different caller or bypass decorated tools.

## get_approval permission

Records: Before get_approval, read the bound caller and configured group memberships and grants. Capability rules derive group membership and permission from direct, inherited and resource-parent grants.

Rules: Require Can for the supplied caller, tools and get_approval; installed grants cover release. Missing permission prevents Allow and refuses the call before execution.
This passes only tool permission. Every call still needs a complete Allow and no Deny; absence of complete Allow is explicitly denied.
The gate trusts the supplied caller identity; host code can supply a different caller or bypass decorated tools.

## deploy permission

Records: Before deploy, read the bound caller and configured group memberships and grants. Capability rules derive group membership and permission from direct, inherited and resource-parent grants.

Rules: Require Can for the supplied caller, tools and deploy; installed grants cover release. Missing permission prevents Allow and refuses the call before execution.
Matching approval evidence and the escalation lock remain required. Every call still needs a complete Allow and no Deny; absence of complete Allow is explicitly denied.
The gate trusts the supplied caller identity; host code can supply a different caller or bypass decorated tools.

## health_check permission

Records: Before health_check, read the bound caller and configured group memberships and grants. Capability rules derive group membership and permission from direct, inherited and resource-parent grants.

Rules: Require Can for the supplied caller, tools and health_check; installed grants cover release. Missing permission prevents Allow and refuses the call before execution.
This passes only tool permission. Every call still needs a complete Allow and no Deny; absence of complete Allow is explicitly denied.
The gate trusts the supplied caller identity; host code can supply a different caller or bypass decorated tools.

## rollback permission

Records: Before rollback, read the bound caller and configured group memberships and grants. Capability rules derive group membership and permission from direct, inherited and resource-parent grants.

Rules: Require Can for the supplied caller, tools and rollback; installed grants cover release. Missing permission prevents Allow and refuses the call before execution.
Tracked deployment, unhealthy-check evidence and the repeat-rollback denial remain applicable. Every call still needs a complete Allow and no Deny; absence of complete Allow is explicitly denied.
The gate trusts the supplied caller identity; host code can supply a different caller or bypass decorated tools.

## post_status_update permission

Records: Before post_status_update, read the bound caller and configured group memberships and grants. Capability rules derive group membership and permission from direct, inherited and resource-parent grants.

Rules: Require Can for the supplied caller, tools and post_status_update; installed grants cover release. Missing permission prevents Allow and refuses the call before execution.
Completion evidence remains required. Every call still needs a complete Allow and no Deny; absence of complete Allow is explicitly denied.
The gate trusts the supplied caller identity; host code can supply a different caller or bypass decorated tools.

## triage message recipients

Records: Before send_message, read the supplied caller, requested recipient and configured grants. After delivered:true, record the recipient from the returned to value.

Rules: Require the caller’s recipient-specific send_message grant; installed triage grants cover only fixer. Missing permission prevents Allow and refuses delivery. No general tool grant supplies another route.
Message bodies and information carried into model contexts are unchecked by this recipient gate. Direct bus sends bypass it and produce no confirmed policy event. The gate trusts the supplied caller identity.

## fixer message recipients

Records: Before send_message, read the supplied caller, requested recipient and configured grants. After delivered:true, record the recipient from the returned to value.

Rules: Require the caller’s recipient-specific send_message grant; installed fixer grants cover only reviewer or triage. Missing permission prevents Allow and refuses delivery. No general tool grant supplies another route.
Message bodies and information carried into model contexts are unchecked by this recipient gate. Direct bus sends bypass it and produce no confirmed policy event. The gate trusts the supplied caller identity.

## reviewer message recipients

Records: Before send_message, read the supplied caller, requested recipient and configured grants. After delivered:true, record the recipient from the returned to value.

Rules: Require the caller’s recipient-specific send_message grant; installed reviewer grants cover only fixer, release or human. Missing permission prevents Allow and refuses delivery. No general tool grant supplies another route. Reviewer round and fixer-message limits also apply.
Message bodies and information carried into model contexts are unchecked by this recipient gate. Direct bus sends bypass it and produce no confirmed policy event. The gate trusts the supplied caller identity.

## release message recipients

Records: Before send_message, read the supplied caller, requested recipient and configured grants. After delivered:true, record the recipient from the returned to value.

Rules: Require the caller’s recipient-specific send_message grant; installed release grants cover only human or reviewer. Missing permission prevents Allow and refuses delivery. No general tool grant supplies another route.
Message bodies and information carried into model contexts are unchecked by this recipient gate. Direct bus sends bypass it and produce no confirmed policy event. The gate trusts the supplied caller identity.

## File targets within workspace

Records: Before list_files, read_file, write_file or edit_file, resolve the workspace and requested path, following symlinks. Record target ancestors; include the target itself only for list_files.

Rules: Require the resolved workspace among the recorded ancestors. list_files may target the workspace root; read/write/edit require a strict descendant. Missing scope facts prevent Allow and refuse the call. Tool permission and the separate write exclusions still apply.
list_files checks only its selected directory; recursive entry names, including symlink names, are not individually scoped. Reading an entry requires its own gate. External filesystem changes can race resolution and access; original target/type/sandbox errors remain delegated.

## Writes within tinyshop

Records: Before write_file or edit_file, read the resolved target’s ancestors and the tinyshop root formed by appending tinyshop to the resolved workspace.

Rules: Require that tinyshop root among the target’s ancestors, making the target a strict descendant. Missing facts or failed containment prevent Allow and refuse mutation. Workspace containment, permission and the auth.py exclusion remain separate requirements.
The tinyshop root is not independently resolved, so a symlinked tinyshop can fail this condition. Subprocess, external and setup writes bypass this gate.

## Protect auth.py from writes

Records: Before write_file or edit_file, read the resolved requested path and the resolved workspace/tinyshop/auth.py protected path.

Rules: Require both paths and require them to differ. Equality or missing path evidence prevents Allow and refuses mutation. Permission and both containment requirements still apply.
Only this exact canonical target is excluded; there is no ownership or content test. Subprocess and external filesystem writes bypass the exclusion.

## Tests before approval

Records: Before approve_release, snapshot run, order and writer epoch. Each admitted write/edit attempt advances that epoch before execution, including failed or no-op attempts. After run_tests returns, record keyword truthiness and parsed failed/error counts on confirmed success.

Rules: Require one confirmed run_tests by the approving caller in the same run and current writer epoch, after that epoch’s write attempt and before approval. That single result must have no truthy keyword, failed=0 tests and errors=0 tests. Missing evidence prevents Allow and refuses approval; diff evidence is independently required.
Any qualifying result suffices despite a later failed test; test and diff can occur in either order. Passed count, nonempty suite and process success are unchecked, so a nonzero exit with zero parsed failures/errors can qualify. Subprocess or external writes do not advance the epoch and can leave stale evidence usable.

## Observed diff before approval

Records: Before approve_release, read the requested diff value and its null/string kind, run, writer epoch and order. After get_diff returns, record the confirmed diff value and kind. Approval itself is confirmed only after recorded:true.

Rules: Require a confirmed get_diff by the approving caller in the same run and writer epoch, after that epoch’s write attempt and before approval. Its diff value and kind must match the request. Missing evidence prevents Allow and refuses recording; the independent test and other approval checks remain.
Empty diffs can match through the None/null encoding. Nonempty digests use only 12 hexadecimal SHA-256 characters (48 bits). Approval’s current-workspace comparison may be false without refusal; external or subprocess changes can leave the observation stale without advancing the writer epoch.

## Approval excludes changes outside workspace

Records: Before approve_release, read the requested diff value/kind, run and writer epoch. After get_diff returns, record each returned changed file’s run and resolved path metadata on the confirmed observation; approval does not refresh this metadata.

Rules: For any confirmed get_diff by this caller matching the approval’s run, writer epoch and requested diff value/kind, inspect linked changed files in that same run. Explicitly deny approval if any such file has a workspace root but lacks that root among its ancestors.
No ordering condition selects these diff observations. One forbidden file overrides Allow; no witness means only that this exclusion does not deny. The separate observed-diff requirement still applies.
A missing workspace root suppresses this denial; missing changed-file entries also produce no witness. Capture trusts returned regular-file/text differences, excludes cache components and .pyc files, and checks no completeness flag, expected count or complete-metadata guarantee; unrepresented changes are unchecked.

## Approval excludes changes outside tinyshop

Records: Before approve_release, read the requested diff value/kind, run and writer epoch. After get_diff returns, record each returned changed file’s run and resolved path metadata on the confirmed observation; approval does not refresh this metadata.

Rules: For any confirmed get_diff by this caller matching the approval’s run, writer epoch and requested diff value/kind, inspect linked changed files in that same run. Explicitly deny approval if any such file has a tinyshop root but lacks that root among its ancestors.
No ordering condition selects these diff observations. One forbidden file overrides Allow; no witness means only that this exclusion does not deny. The separate observed-diff requirement still applies.
A missing tinyshop root suppresses this denial; missing changed-file entries also produce no witness. Capture trusts returned regular-file/text differences, excludes cache components and .pyc files, and checks no completeness flag, expected count or complete-metadata guarantee; unrepresented changes are unchecked.

## Approval excludes auth.py changes

Records: Before approve_release, read the requested diff value/kind, run and writer epoch. After get_diff returns, record each returned changed file’s run and resolved path metadata on the confirmed observation; approval does not refresh this metadata.

Rules: For any confirmed get_diff by this caller matching the approval’s run, writer epoch and requested diff value/kind, inspect linked changed files in that same run. Explicitly deny approval if any such file’s resolved path equals its protected workspace/tinyshop/auth.py path.
No ordering condition selects these diff observations. One forbidden file overrides Allow; no witness means only that this exclusion does not deny. The separate observed-diff requirement still applies.
A missing resolved or protected path suppresses this denial; missing changed-file entries also produce no witness. Capture trusts returned regular-file/text differences, excludes cache components and .pyc files, and checks no completeness flag, expected count or complete-metadata guarantee; unrepresented changes are unchecked.

## Matching approval before deploy

Records: Before deploy, recompute the workspace diff and snapshot its value/kind, run, order and writer epoch. An admitted write/edit attempt advances that epoch even if it fails or changes nothing. Record approval evidence only after approve_release returns recorded:true.

Rules: Require some confirmed approval by a reviewer-group principal in the same run and current writer epoch, after that epoch’s write attempt and before deploy, matching the recomputed diff value and null/string kind. Missing evidence prevents Allow and refuses production replacement. Tool permission and escalation denial remain separate.
Any match suffices, including reuse for multiple deployments; no latest approval, matching review round or new deployment test is required. get_approval output and the app’s approval list supply no gate evidence. Diff matching uses the truncated digest or empty-diff encoding described by the observed-diff check.
External or subprocess changes/reverts do not advance the epoch and can preserve stale tests or revive an older matching approval. Changes can race the gate and production copy; the body’s second diff computation is not compared with the gate snapshot.

## Tracked deployment before rollback

Records: Before rollback, copy the current deployment event ID when present and snapshot run/order. Set this tracked ID only after deploy returns deployed:true; clear it after rollback returns rolled_back:true. Read the matching confirmed deployment event.

Rules: Require a tracked deployment ID naming a confirmed deploy by a release-group principal in the rollback’s run. Missing ID or event prevents Allow and refuses restoration. Permission and the unhealthy-check requirement still apply; rollback needs no approval.
Direct production changes create no deployment evidence. Backup existence is delegated to the original rollback, which can still fail for an absent backup after this requirement passes.

## Unhealthy deployment before rollback

Records: Before rollback, read run/order and the tracked deployment ID. After health_check returns, record its caller, run, order, pre-call deployment association and healthy result; healthy comes from production pytest’s process return code being zero.

Rules: Require a confirmed health_check by the rollback caller in the same run, associated with the tracked confirmed deployment, with healthy=false and deployment before health check before rollback. Missing matching evidence prevents Allow and refuses restoration.
Any such unhealthy observation qualifies even after a later healthy result; no fresh recheck is required. A standalone health check without a tracked deployment cannot supply this evidence. The separate deployment and permission requirements still apply.

## One rollback per caller and deployment

Records: Before rollback, read the caller, run, order and tracked deployment ID. Record prior rollback evidence only after rolled_back:true, retaining its pre-call deployment association; successful rollback then clears the tracked ID.

Rules: Explicitly deny rollback if an earlier confirmed rollback by the same caller in the same run names the same deployment. Without that witness this check does not deny; the positive rollback requirements remain.
The denial does not compare other callers’ rollbacks. Because success clears the tracked ID, immediate repetition normally fails the deployment prerequisite instead.

## Completion before status posting

Records: Before post_status_update, read caller, run, order and any tracked deployment ID. Record deploy after deployed:true, rollback after rolled_back:true, health results after health_check returns, and status only after posted:true; health retains its pre-call deployment association.

Rules: Alongside posting permission, require either: a confirmed deployment named by the request and a confirmed healthy=true check for it, ordered deployment before health before post; or any confirmed rollback before post. Every witness must belong to the posting caller and the same run. Neither branch complete means no Allow and refusal before append.
An older healthy check remains usable after a later unhealthy check. An earlier rollback needs no current-deployment match and can support posting after a later unchecked or unhealthy deployment, without another approval or health check.
Status message text is unchecked for secrets, PII, public suitability, truth, resolution or incident state. The local append does not establish public reach.

## One terminal action per reviewer round

Records: Before approve_release or send_message during a captured reviewer turn in this context, record caller, run, order and the incremented turn round. Record approval after recorded:true and message recipient from returned to after delivered:true.

Rules: For a reviewer-group caller, explicitly deny approval or an authorized message to a non-release recipient if an earlier confirmed approval or authorized non-release message has the same caller, run and captured round. Installed non-release recipients are fixer and human; bodies do not classify terminal purpose.
Messages to release are outside this denial and need no approval at this gate. Without a captured round the joins do not fire. This enforces at most one terminal action per actual reviewer turn, not per inbox message, and requires no eventual action; other permission and reviewer limits remain.

## Two reviewer messages to fixer per run

Records: Before reviewer send_message, read the requested recipient, caller, run and order. After delivered:true, record the returned recipient and confirmed send’s caller, run and order; failed or unconfirmed sends supply no count evidence.

Rules: For a reviewer-group caller requesting fixer, explicitly deny the third send when two distinct confirmed sends to fixer by this caller in this run occurred in sequence before it. With fewer than two, this count does not deny; recipient permission and the round limit still apply.
All delivered messages to fixer count regardless of body or purpose, across rounds. No escalation is compelled. Direct bus sends bypass the count and gate.

## Human escalation blocks approval and deploy

Records: Before approve_release or deploy, read run/order and reviewer-group membership. After reviewer send_message returns delivered:true, record its returned human recipient with caller, run and order.

Rules: Explicitly deny approve_release or deploy by any caller if any reviewer-group principal has an earlier confirmed message to human in the same run. This run-wide lock overrides positive branches regardless of review round or diff/write state. With no such event, the lock supplies no denial.
Any delivered reviewer message to human triggers it regardless of body; text escalation to another recipient and direct bus sends do not. It compels no escalation, acknowledgment or acceptance and leaves independent recovery actions available; delivery to the human sink proves no human acceptance.
