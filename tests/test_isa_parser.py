import importlib.util
import sys
from pathlib import Path
import unittest


SCRIPT = Path(__file__).parents[1] / "skills/core/aegis-html-ledger/scripts/isa.py"
SPEC = importlib.util.spec_from_file_location("isa", SCRIPT)
isa = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = isa
SPEC.loader.exec_module(isa)


class ParseISATests(unittest.TestCase):
    def test_sample_plain_markdown_and_proposal_boundary(self):
        doc = """# Orchard ISA
Step: Cutover
Owner: Sam
Revision: r17
Last proof: 8 imports passed
Blocker: none
Next action: Monitor
## Decisions
D1: Replace bulk import with batches because bulk exceeded memory.
D2: Proposal only: change storage.
## Notes
A note that is not a decision.
```markdown
## Decisions
D9: example only
```
"""
        parsed = isa.parse(doc)
        self.assertEqual(parsed.title, "Orchard ISA")
        self.assertEqual(parsed.step, "Cutover")
        self.assertEqual(parsed.owner, "Sam")
        self.assertEqual(parsed.revision, "r17")
        self.assertEqual(parsed.last_proof, "8 imports passed")
        self.assertEqual(parsed.blocker, "none")
        self.assertEqual(parsed.next_action, "Monitor")
        self.assertEqual(parsed.decisions, ("D1: Replace bulk import with batches because bulk exceeded memory.",))
        self.assertEqual(parsed.proposals, ("D2: change storage.",))

    def test_frontmatter_quoted_scalars_and_missing_values(self):
        parsed = isa.parse('''---
title: "ISA: Orchard"
step: 'Review: now'
owner: "$(touch /tmp/isa-parser-pwned)"
---
''')
        self.assertEqual(parsed.title, "ISA: Orchard")
        self.assertEqual(parsed.step, "Review: now")
        self.assertEqual(parsed.owner, "$(touch /tmp/isa-parser-pwned)")
        self.assertEqual(parsed.revision, "Unknown")
        self.assertEqual(parsed.decisions, ())

    def test_labels_are_case_insensitive_and_accept_bold_underscore(self):
        parsed = isa.parse("""**sTeP**: Build
**Last_Proof**: clean
""")
        self.assertEqual(parsed.step, "Build")
        self.assertEqual(parsed.last_proof, "clean")

    def test_decision_continuation_preserves_rationale(self):
        parsed = isa.parse("""## Decisions
D1: Keep batches.
  Rationale: memory ceiling on bulk import.
""")
        self.assertEqual(parsed.decisions, ("D1: Keep batches.\nRationale: memory ceiling on bulk import.",))

    def test_duplicate_fields_and_unrecognized_documents_rejected(self):
        with self.assertRaises(ValueError):
            isa.parse("Step: One\nstep: Two")
        with self.assertRaises(ValueError):
            isa.parse("---\nowner: A\nOwner: B\n---")
        with self.assertRaises(ValueError):
            isa.parse("Some unrelated prose.")

    def test_unrelated_sections_are_ignored_and_proposals_explicit(self):
        parsed = isa.parse("""## Risks
D3: not a decision
## Proposals
- Consider a dry run
""")
        self.assertEqual(parsed.decisions, ())
        self.assertEqual(parsed.proposals, ("Consider a dry run",))

    def test_bold_colon_labels_and_unrelated_section_cannot_override_owner(self):
        parsed = isa.parse("""# H1 alone is not enough
**Owner:** Sam
## Risks
Owner: Intruder
""")
        self.assertEqual(parsed.owner, "Sam")
        self.assertEqual(parsed.title, "H1 alone is not enough")
        with self.assertRaises(ValueError):
            isa.parse("# H1 alone is not enough")

    def test_bulleted_decisions_and_proposals_keep_boundaries_and_ids(self):
        parsed = isa.parse("""## Decisions
- D1: Keep batches.
- Rationale: bulk exceeded memory.
- D2: Proposal only: change storage.
- Proposal only: add a dry run.
  Supporting context remains a proposal.
- D3: Keep audit log.
""")
        self.assertEqual(parsed.decisions, (
            "D1: Keep batches.\nRationale: bulk exceeded memory.",
            "D3: Keep audit log.",
        ))
        self.assertEqual(parsed.proposals, (
            "D2: change storage.",
            "add a dry run.\nSupporting context remains a proposal.",
        ))


if __name__ == "__main__":
    unittest.main()
