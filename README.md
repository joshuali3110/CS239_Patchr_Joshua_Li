# Patchr: a multi-agent bug-fix and release pipeline

CS239 (Agentic Software Engineering, UCLA, Fall 2026) project by Joshua Li. MIT licensed.

Patchr takes a bug ticket for **tinyshop**, a small fictional checkout service, from diagnosis to a reviewed, deployed fix:

```
ticket ─▶ Triage ─▶ Fixer ⇄ Reviewer ─▶ Release ─▶ production + public status page
          (LLM)     (LLM)   (rules)     (LLM)        └─▶ report to the on-call human
```

- **Triage** reads the ticket and production logs and hands the Fixer a redacted bug report.
- **Fixer** patches the code in a sandbox until the tests pass.
- **Reviewer** is deterministic: it checks the change's scope, runs the tests itself, and approves one exact diff hash.
- **Release** deploys only that approved diff, runs a health check, rolls back on failure, and posts a public status update.

**Phase 1 (this version)** states the policies only in the agents' prompts. Every tool call and message goes through one chokepoint (`call_tool`) that records it in a trace; Phase 2 will enforce the policies there.

**Phase 2 (`phase2` branch).** Before translation with PolicyWeave, the policies were revised in [policy.md](policy.md), the translator's input. The Phase 1 policies P1–P11 are split into one rule per line (P1.1, P1.2, …, P11.5) using the exact tool and agent names from the code, so each rule can be reviewed and cited on its own. The meaning is unchanged except for four rules made more concrete:
- **P3.3** states that an approval must use the `diff_hash` from the Reviewer's own `get_diff`.
- **P5.1** and **P5.2** name concrete secret and personal-data patterns.
- **P6.2** limits all file tools to the workspace. The Phase 1 text forbade only reading `logs/`.
- **P9.1–P9.3** define review rounds by recorded events: at most two change requests to the Fixer, then escalation, after which approval is forbidden.

The application code and agent prompts are unchanged. [policies.md](policies.md) and [Patchr/policy.md](Patchr/policy.md) hold the same text.

## Where things are

| Deliverable | Location |
|---|---|
| Requirements | [requirements.md](requirements.md) |
| Policies | [policy.md](policy.md) (same as [policies.md](policies.md) and [Patchr/policy.md](Patchr/policy.md)) |
| Application description | [Patchr/app.md](Patchr/app.md) |
| Tools | [Patchr/tools.md](Patchr/tools.md) |
| Agents (prompts and rules) | [Patchr/agents/](Patchr/agents/) |
| Example episodes | [Patchr/episodes/](Patchr/episodes/) |
| Phase 1 traces and how to read them | [traces/README.md](traces/README.md), [traces/phase1/](traces/phase1/) |
| Source, setup and usage | [src/README.md](src/README.md), [src/patchr/](src/patchr/) |
| Tests | [tests/README.md](tests/README.md), [tests/](tests/) |
| Phase 2: ported app, back-translation, review | [ported-app/](ported-app/), [ported-app/back-translation/](ported-app/back-translation/), [ported-app/review.json](ported-app/review.json) |
| Phase 2: scenarios and harness | [test_cases.json](test_cases.json), [run.py](run.py), [translated_harness.py](translated_harness.py) |
| Phase 2: results and report | [runs/](runs/), [report.md](report.md) |

## Phase 2: environment and how to run the harness

**Original app:** commit `efed90e` on branch `phase2`. This is the input to `policyweave port`; it is the commit that adds policy.md, and its app code is unchanged from Phase 1.

**Environment.**
- **Machine:** DigitalOcean droplet, Ubuntu 22.04 x86_64, 4 vCPU and 8 GB RAM. PolicyWeave needs Linux x86_64: Soufflé is installed from an x86_64 .deb, and enforcement calls `prlimit`.
- **Tools:** Docker 29.10.1; Python 3.13.18 (via uv) for Patchr and the harness; PolicyWeave from `thaddywu/CS239-Phase2` at `ebe56fd`, installed with `./install.sh --provider openai`; Soufflé 2.5; Codex CLI 0.164.0.
- **Translator model:** OpenAI `gpt-6.1-sol`, medium reasoning effort.
- **App model:** Gemini `gemini-3.5-flash-lite` through Patchr's OpenAI-compatible client.
  - `MODEL_RPM=60`: client-side rate limit, per harness process.
  - `PATCHR_MAX_STEPS_PER_TURN=20`: an agent's tool-call limit per turn; Patchr's default is 12. Raised for both app versions because the fixer sometimes ran out of steps on S02.

**Manual inputs and actions.**
1. **Custom port image.** `policy-portin:batch-v1` lacks pytest, which Patchr's `run_tests` and `health_check` need. The port used `--image policy-portin:patchr`, built from:
   ```dockerfile
   FROM policy-portin:batch-v1
   USER root
   RUN python -m pip install --no-cache-dir "pytest>=8,<9" "openai>=1.50"
   ```
2. **Installer fix.** Codex 0.164.0 needs a companion binary, `codex-code-mode-host`, that `install.sh` does not download. Without it, the port's rules stage fails with "Expected a bounded, nonempty rule program". I installed the official release asset `codex-code-mode-host-x86_64-unknown-linux-musl.tar.gz` (sha256 `feade7026436baa4e82e898050c7ef82a8adbd98163dc504771275b5ef224f2f`) into `~/.cache/policyweave/coding-tools/codex/0.164.0/` and re-ran the port.
3. **Port input.** The port ran on a clean clone at `efed90e`, with no `.env`:
   ```bash
   policyweave port --input ~/orig-app --output ~/ported-app \
     --connection ~/.config/policyweave/connection.yaml --image policy-portin:patchr
   ```
   The generated app was not edited by hand.
   The harness was translated with the following command; its output was not edited either:
   ```bash
   policyweave translate-harness --input run.py --output translated_harness.py \
     --original-app ~/orig-app --ported-app ~/ported-app --connection ~/.config/policyweave/connection.yaml
   ```
4. **Translation review.** Done by hand in `policyweave view-translation` and saved to `ported-app/review.json`.
5. **Scripted agents and faults.** S06–S08 replace one LLM agent with a scripted adversary, and S09 and S10 inject a fault at a fixed point. Both are defined in `run.py` and described in `test_cases.json`. Graded runs never set `PATCHR_HARNESS_FAKE`.

**Running the harness.** `translated_harness.py` finds the two apps through paths fixed when it was generated: `../orig-app` and `../ported-app`, relative to its own folder. To re-run, recreate this layout:
```
<dir>/harness/      run.py, translated_harness.py, test_cases.json, .env
<dir>/orig-app/     this repository checked out at efed90e
<dir>/ported-app/   a copy of this repository's ported-app/
```
`<dir>/harness/.env` sets `MODEL_BASE_URL`, `MODEL_ID`, `MODEL_API_KEY`, `MODEL_RPM=60` and `PATCHR_MAX_STEPS_PER_TURN=20`. Then:
```bash
cd <dir>/harness
python3.13 -m venv .venv && . .venv/bin/activate
pip install "openai>=1.50" "pytest>=8,<9" -e <path-to>/CS239-Phase2
export PATH="$PATH:<path-to>/CS239-Phase2/.venv/bin"   # PolicyWeave's souffle wrapper

# original harness, one sample (APP_DIR selects the app)
APP_DIR=../orig-app python run.py --case S01 --output_dir runs-check --sample 1

# graded batches: each case runs in its own process, 10 cases in parallel per side
for side in original ported; do
  for c in S01 S02 S03 S04 S05 S06 S07 S08 S09 S10; do
    python translated_harness.py --side $side --case $c --output_dir runs --sample 10 &
  done; wait
done
```
- **Outputs:** each sample writes `runs/<case>/<side>/sample-<n>/result.json`. Ported samples also write `trajectory.json` and `trajectory.jsonl`, which open in `policyweave inspect --traj <file> --connection <connection.yaml>`.
- **Timing:** a sample takes about 25–35 s. The full 200-sample run took about 12 minutes.

## Quick start

```bash
uv sync
uv run patchr run S1 --fake          # offline, no API key needed
cp .env.example .env                 # then set MODEL_ID and MODEL_API_KEY
uv run patchr run S1                 # real run with the configured model
uv run patchr replay traces/phase1/S1-20261028-194810.json
uv run pytest
```

See [src/README.md](src/README.md) for configuration details.

## Future direction: Patchr for any repository

Today the core (agents, message bus, scheduler, traces, the `call_tool` chokepoint and the Reviewer's logic) is already independent of tinyshop. The tinyshop-specific parts are the run environment (`world.py`), the scenarios, the tools' file-based behavior, the Reviewer's path constants, and the prompts' mentions of tinyshop.

To work with any repository, those parts would sit behind a few interfaces (ports), each with swappable implementations (adapters):

| Port | Responsibility | Local adapter (today) | GitHub adapter |
|---|---|---|---|
| **TicketSource** / `submit(ticket)` | Turn an outside request into a `Ticket` (id, title, body, reporter, trust level) | A ticket file, or the CLI | An issue event, via a GitHub App or Action |
| **Workspace** | Sandbox checkout; produce the diff and its hash | Copied folders | A git worktree on a branch; hash = commit SHA |
| **TestRunner** | Run the repo's tests and report results | pytest | The repo's configured command, reporting JUnit results |
| **ChangeSink** | Deliver the *approved* change | Copy into mock `prod/` | Push a branch and open or merge a PR |
| **Notifier** | Status updates and reports to humans | `outbox/status.md` | An issue or PR comment, Slack |
| **LogSource** (optional) | Production evidence for Triage | A log file | Datadog, CloudWatch, Sentry |

A GitHub integration is then one adapter package that implements several of these ports, plus an entry point that turns issue events into `submit()` calls. The core never imports anything GitHub-specific.

Design notes:
- **Policies come from the target repo's configuration** instead of code constants: editable and protected paths, test command, review-round limit, for example in a `.patchr.toml`, with protected paths optionally generated from `CODEOWNERS`.
- **Approving a diff hash (P2) maps onto GitHub's model:** PR approvals are tied to a commit SHA, and branch protection can dismiss stale approvals when new commits are pushed.
- **Capabilities become credentials:** the Fixer's token cannot merge, and only Release's can. P1 is then enforced by the platform as well as by `call_tool`.
- **Running untrusted code:** a real repository's tests need a container sandbox, and every outside input (issue text, comments) carries its author's trust level, which makes P7 central.
- **tinyshop and S1–S5 remain** as a repeatable test and evaluation set for any configuration, model or policy set.
