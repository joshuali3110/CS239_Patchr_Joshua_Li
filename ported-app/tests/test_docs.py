"""Keep the submission documents consistent with the code."""
import re
from pathlib import Path

from patchr.tools import ALLOWED_TOOLS, SCHEMAS

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "Patchr"


POLICY_RULE = re.compile(r"- \*\*P(\d+)\.(\d+)\*\* (.+)")


def policy_rules() -> dict[str, str]:
    """Rule ID (e.g. "P2.1") -> rule text, from the root policy.md."""
    lines = (ROOT / "policy.md").read_text().splitlines()
    return {f"P{m[1]}.{m[2]}": m[3] for m in map(POLICY_RULE.fullmatch, lines) if m}


def test_policy_copies_match():
    # policy.md is the Phase 2 translation input; policies.md and Patchr/policy.md are the Phase 1 locations.
    text = (ROOT / "policy.md").read_text()
    assert (ROOT / "policies.md").read_text() == text
    assert (APP / "policy.md").read_text() == text


def test_policy_format():
    # A title line, then one rule per line with IDs P1.1, P1.2, ..., P11.n in order.
    lines = [line for line in (ROOT / "policy.md").read_text().splitlines() if line.strip()]
    assert lines[0] == "# Patchr policies"
    expected_parent, expected_child = 1, 0
    for line in lines[1:]:
        match = POLICY_RULE.fullmatch(line)
        assert match, f"not a policy rule line: {line!r}"
        parent, child = int(match[1]), int(match[2])
        if parent == expected_parent:
            assert child == expected_child + 1, line
        else:
            assert (parent, child) == (expected_parent + 1, 1), line
        expected_parent, expected_child = parent, child
    assert expected_parent == 11


def test_agent_docs_contain_verbatim_prompts():
    for name in ("triage", "fixer", "release"):
        prompt = (ROOT / "src/patchr/agents/prompts" / f"{name}.md").read_text()
        assert prompt in (APP / "agents" / f"{name}.md").read_text(), f"{name}.md is out of date"


def test_p11_allowlists_match_code():
    parsed = {}
    for rule_id, text in policy_rules().items():
        match = re.fullmatch(r"`(\w+)` may call only (.+)\.", text)
        if rule_id.startswith("P11.") and match:
            parsed[match[1]] = tuple(re.findall(r"`(\w+)`", match[2]))
    assert parsed == ALLOWED_TOOLS


def test_allowlists_name_real_tools():
    for tools in ALLOWED_TOOLS.values():
        assert set(tools) <= set(SCHEMAS)


def test_agent_docs_state_their_allowlist():
    for agent, tools in ALLOWED_TOOLS.items():
        doc = (APP / "agents" / f"{agent}.md").read_text()
        capability = next(line for line in doc.splitlines() if line.startswith("| Capability |"))
        assert all(f"`{tool}`" in capability for tool in tools), agent


def test_tools_doc_lists_every_tool():
    lines = [line for line in (APP / "tools.md").read_text().splitlines() if line.strip()]
    names = [re.match(r"(\w+):", line).group(1) for line in lines]
    assert names == list(SCHEMAS)
