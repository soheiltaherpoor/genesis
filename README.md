# Genesis

Turn a product idea or an existing project into a phased delivery plan with traceable requirements, acceptance checks and release evidence. English and Persian agent skill.

## Quick start

Place the repository in a directory named `genesis` under the skills directory supported by your agent. For a project using the `.agents/skills` layout, run from its root.

```sh
git clone https://github.com/soheiltaherpoor/genesis.git .agents/skills/genesis
```

Select the skill in your host or use its explicit invocation syntax.

```text
$genesis Plan a bilingual support CRM for a four-person team. Start with case ownership and a pilot.
```

Ask in English or Persian. For a Persian response with English deliverables, specify those choices in the request. Keep repository documentation in English. The skill works without a hosted service or other skills. Agent features and tool permissions depend on your host.

## From an idea to a verified slice

Start with `$genesis new` or use `$genesis adopt` in an existing workspace. Ask for `$genesis features`, `$genesis architecture` and `$genesis roadmap` to refine a plan. Use `$genesis autopilot` for authorized work within that plan. Agent commands depend on host tools, evidence and permissions. A planning request never initiates deployment.

[All 23 agent commands, templates and local state guide](references/commands.md)

## Optional terminal tracker

Run in a Python 3.10+ virtual environment. From this checkout, install with `python -m pip install .` or run `python3 -I scripts/project.py` directly. Run `python3 -I scripts/test_project.py` for the offline integration suite.

From the project you want to track, try the following commands.

```sh
stp-genesis doctor
stp-genesis new "Support pilot"
stp-genesis add BRIEF "Define pilot" --owner product --accept "Outcome agreed"
stp-genesis add BUILD "Implement one case flow" --after BRIEF --accept "Scenario passes"
stp-genesis next
stp-genesis --lang fa report
stp-genesis export
stp-genesis csv
```

The csv command provides a tracker-neutral backlog for field mapping in Jira, ClickUp or similar tools. External imports are manual.

State lives in a local SQLite database under `.genesis/`. Keep the directory private and back it up separately. Use a trusted project directory. Evidence is operator-supplied. The tracker does not infer whether work is complete or execute agent commands. Use `--root` to target a specific directory, and `--lang fa` for Persian report labels. Individual task content is preserved.

## Companion skills

All are optional. Use only the specialists relevant to the current decision.

| Goal | Skills |
| --- | --- |
| Understand and plan | [RepoMind](https://github.com/soheiltaherpoor/repomind), [ProductMind](https://github.com/soheiltaherpoor/productmind), [RoadMapper](https://github.com/soheiltaherpoor/roadmapper) |
| Design systems | [Architect](https://github.com/soheiltaherpoor/architect), [APIStudio](https://github.com/soheiltaherpoor/apistudio), [DataArchitect](https://github.com/soheiltaherpoor/dataarchitect) |
| Change code | [CodeDoctor](https://github.com/soheiltaherpoor/codedoctor), [BugHunter](https://github.com/soheiltaherpoor/bughunter), [RefactorPro](https://github.com/soheiltaherpoor/refactorpro) |
| Verify and ship | [TestPilot](https://github.com/soheiltaherpoor/testpilot), [InfraPilot](https://github.com/soheiltaherpoor/infrapilot), [ShipIt](https://github.com/soheiltaherpoor/shipit), [DocForge](https://github.com/soheiltaherpoor/docforge) |
| Operate and decide | [CostGuard](https://github.com/soheiltaherpoor/costguard), [CTO Copilot](https://github.com/soheiltaherpoor/ctocopilot), [ProjectMemory](https://github.com/soheiltaherpoor/projectmemory), [Orchestrator](https://github.com/soheiltaherpoor/orchestrator) |
| Cross-cutting | [STP Security Audit](https://github.com/soheiltaherpoor/stp-security-audit), [Siktir](https://github.com/soheiltaherpoor/siktir) |

## Expected deliverables

| Step | Focus | Output |
| --- | --- | --- |
| 1 | Outcome | Brief with a measurable target, source, owner and unresolved assumptions |
| 2 | Discovery | Source-linked comparison or explicit research limitations |
| 3 | Requirements | PRD linking each selected story to acceptance criteria and priority |
| 4 | Architecture | Decision record with diagrams, interfaces, data ownership and revisit triggers |
| 5 | Experience | Screen inventory and a testable accessible interaction flow |
| 6 | Controls | Boundary map and control matrix with evidence gaps |
| 7 | Roadmap | Acyclic backlog with dependency IDs and first demonstrable slice |
| 8 | Scaffold | Reproducible local setup and clean-start result |
| 9 | Delivery | Working slice linked to its requirement and reviewed changes |
| 10 | Verification | Per-criterion outcome with reproducible test evidence |
| 11 | Release | Release decision tied to this exact build and target |
| 12 | Operations | Runbook plus follow-up backlog and review date |

### Example decision

A CRM pilot can start with creating, assigning and reopening one case. Preserve a history event for each ownership change. Defer bulk import until the duplicate policy is agreed.

**Acceptance check** — Given two agents editing revision 7, only one reassignment may succeed. The other sees the current owner and can refresh.

A feature without an accountable user or a measurable outcome stays a proposal.

## Offline utility

Map required features to test IDs. Tests must come from the same build. A missing or skipped test keeps the feature open. This measures supplied requirement evidence only.

Run from this repository with Python 3.10 or newer. Only the standard library is required. The helper reads one local file and prints JSON. It never invokes an agent, deploys changes or sends data over the network.

```sh
python3 -I scripts/check.py --self-test
python3 -I scripts/check.py --example
python3 -I scripts/check.py --input /path/to/input.json
```

Sample input

```json
{
  "features": [
    {
      "id": "case",
      "required": true,
      "tests": [
        "T1"
      ]
    },
    {
      "id": "assign",
      "required": true,
      "tests": [
        "T2"
      ]
    }
  ],
  "results": {
    "T1": "pass",
    "T2": "skip"
  }
}
```

Expected result

```json
{
  "satisfied": [
    "case"
  ],
  "gaps": [
    "assign"
  ],
  "required_count": 2
}
```

Use synthetic or redacted records. Keep input under 2 MB. Record collections support up to 2,000 entries. A successful exit means the utility computed a result. Inspect the result for gaps before making a decision.

## Verification and integration

1. Run the self-test and reproduce the example result.
2. Repeat the sample request in Persian. Check that the explanation follows the user's language, identifiers stay stable and unverified items are visible.
3. Remove a required evidence source. The agent should describe the limitation and continue independent work without inventing an outcome.

[Skill instructions](SKILL.md) · [Local utility](scripts/check.py)

Optional handoffs to [`$productmind`](https://github.com/soheiltaherpoor/productmind) · [`$architect`](https://github.com/soheiltaherpoor/architect) · [`$roadmapper`](https://github.com/soheiltaherpoor/roadmapper) · [`$testpilot`](https://github.com/soheiltaherpoor/testpilot) · [`$shipit`](https://github.com/soheiltaherpoor/shipit) · [`$projectmemory`](https://github.com/soheiltaherpoor/projectmemory). Integrations depend on the capabilities available in your host.

## Changelog

**1.0.0** — Initial release with bilingual agent instructions, domain workflow, worked example and offline checks.
