# Project Sentinel — Assignment #3 Agent Crew

## Overview

This agent crew generates a validated, game-ready structured configuration package for **Project Sentinel** (the capstone game).

## Game Connection

The output is a structured mission configuration package intended for **Project Sentinel**. It is validated against the game's design content but direct Unreal ingestion is **not claimed**.

## Crew Purpose

The crew produces a validated mission configuration package through a sequential-branching orchestration of four agents. The pipeline accepts a mission request and returns either a final package or a rejection report.

## Agent Roles

### Agent 1 — Mission Brief Generator

Input:
```json
{
  "mission_type": "collection|repair|escort",
  "selection_id": "string"
}
```

Output: `mission_brief.json` containing mission_id, mission_type, objective, and selection_id.

### Agent 2 — Event Generator

Input context (exactly three keys):
- mission_id
- mission_type
- selection_id

Output: `event_package.json` containing mission_id and event (type + display_name).

Deterministic mappings:
- collection → friendly_robot
- repair → low_gravity
- escort → mischievous_robot

### Agent 3 — NPC Configuration Generator

Input context (exactly three keys):
- mission_id
- mission_type
- selection_id

Output: `npc_package.json` containing mission_id and npc (type + display_name).

Deterministic mappings:
- collection → guide_bot
- repair → maintenance_bot
- escort → maintenance_bot

### Agent 4 — Package Validator and Finalizer

Input (three positional objects):
- mission_brief
- event_package
- npc_package

Output:
- `final_package.json` (status: accepted)
- `rejection_report.json` (status: rejected)

## Orchestrator

The orchestrator is **infrastructure, not a fifth agent**. It:
- Validates the CLI request before creating a run directory
- Calls Agent 1
- Builds two separate three-key branch-context dictionaries from Agent 1 output
- Calls Agent 2 and Agent 3 as independent branches (sequential-branching orchestration)
- Passes all three returned objects to Agent 4
- Writes all JSON artifacts into a single run directory under `output/run_<timestamp>/`

Agent 2 and Agent 3 are logically separate branches but invoked deterministically by the orchestrator. No true parallelism is claimed.

## Valid Mission Types

- collection
- repair
- escort

## Artifact Contracts

### Accepted run (exit code 0)
- mission_brief.json
- event_package.json
- npc_package.json
- final_package.json

### Rejected by Agent 4 (exit code 1)
- mission_brief.json
- event_package.json
- npc_package.json
- rejection_report.json

### Input or execution error (exit code 2)
- No final_package.json
- No rejection_report.json
- Completed intermediate artifacts may remain after an agent execution failure
- Invalid CLI input is rejected before run directory allocation

## Output Location

All artifacts are written to:
```
output/run_<timestamp>/
```

A collision-resistant suffix may be appended if necessary.

## How to Run

From the `Project_Sentinel_Assignment_3` directory:

### Valid accepted example
```bash
python main.py --mission-type collection --selection-id seed_123
```
Expected: exit code 0, produces `final_package.json` in `output/run_<timestamp>/`

### Agent 4 rejection path

The rejection path (exit code 1, `rejection_report.json`) is verified by the automated test suite. No stable CLI input is documented that forces a production Agent 4 rejection through the production agents.

### Input error example
```bash
python main.py --mission-type invalid_type --selection-id test
```
Expected: exit code 2, no rejection artifact, no run directory

## How to Run Tests

From the `Project_Sentinel_Assignment_3` directory:
```bash
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest tests.test_pipeline -v
```
Current accepted verification result:
- 59 tests run
- 59 passed
- 0 failures
- 0 errors
- 0 skipped
- exit code 0

Do not claim the count is permanently fixed.

## Mermaid Architecture Diagram

```mermaid
flowchart TD
    A[Request: mission_type + selection_id] --> B[Agent 1: Mission Brief Generator]
    B --> C[mission_brief.json: shared read-only mission context]
    C -->|event context| D[Agent 2: Event Generator]
    C -->|NPC context| E[Agent 3: NPC Configuration Generator]
    D --> F[event_package.json]
    E --> G[npc_package.json]
    C --> H[Agent 4: Package Validator and Finalizer]
    F --> H
    G --> H
    H --> I{Validation passed?}
    I -->|Yes| J[final_package.json]
    I -->|No| K[rejection_report.json]
```

## Exit Codes

- `0` — Success (`final_package.json` created)
- `1` — Agent 4 validation rejection (`rejection_report.json` created)
- `2` — Input or execution error (no terminal artifact fabricated)

## Rubric Traceability

| Rubric Criterion | Evidence in This Submission |
|------------------|-----------------------------|
| Working Crew | Four coordinating agents produce structured output and are covered by the automated test suite. |
| Game Connection | The README and generated packages explicitly identify Project Sentinel. |
| Role Clarity | Each agent has a distinct input, output, and responsibility. |
| Architecture Diagram | The Mermaid diagram shows the sequential-branching data flow. |
| README | This file documents roles, execution, artifacts, tests, and exit semantics. |

## Unreal Integration Disclaimer

Direct Unreal ingestion is **not claimed**. The output is a game-ready structured configuration package *intended for later Unreal integration*. No local ingestion contract is verified.

---

*Generated for Assignment #3 — Build an Agent Crew*