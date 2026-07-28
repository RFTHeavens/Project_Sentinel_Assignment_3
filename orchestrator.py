# Orchestrator
# Deterministic four-agent pipeline: Mission Brief -> Event Package & NPC Package -> Validator/Finalizer
# Raw Python stdlib only, deterministic execution, file-based handoffs.

import json
import sys
from datetime import datetime
from pathlib import Path

from agents.mission_brief_generator import generate_mission_brief
from agents.event_generator import generate_event_package
from agents.npc_configuration_generator import generate_npc_package
from agents.package_validator_finalizer import validate_and_finalize


VALID_MISSION_TYPES = {"collection", "repair", "escort"}


def _make_run_dir() -> Path:
    """Create a collision-resistant run directory with bounded attempts."""
    base = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    # Attempt unsuffixed first
    run_dir = Path("output") / f"run_{base}"
    try:
        run_dir.mkdir(parents=True, exist_ok=False)
        return run_dir
    except FileExistsError:
        pass
    # Bounded suffix attempts _001 through _100
    for i in range(1, 101):
        run_dir = Path("output") / f"run_{base}_{i:03d}"
        try:
            run_dir.mkdir(parents=True, exist_ok=False)
            return run_dir
        except FileExistsError:
            continue
    raise RuntimeError("Unable to allocate run directory after 101 attempts")


def _write_json(path: Path, data: dict) -> None:
    """Write exact dictionary to JSON file."""
    path.write_text(json.dumps(data, indent=2))


def run_pipeline(mission_type: str, selection_id: str) -> int:
    # Input validation (before any directory allocation)
    if not isinstance(mission_type, str) or mission_type not in VALID_MISSION_TYPES:
        print(
            f"Invalid input: mission_type must be one of {sorted(VALID_MISSION_TYPES)}",
            file=sys.stderr
        )
        return 2
    if not isinstance(selection_id, str) or selection_id == "":
        print(
            "Invalid input: selection_id must be a non-empty string",
            file=sys.stderr
        )
        return 2

    # 1. Directory allocation
    try:
        run_dir = _make_run_dir()
    except Exception as e:
        print(f"[Orchestrator] Run directory error: {e}", file=sys.stderr)
        return 2

    # 2. Agent 1: Mission Brief Generator
    try:
        mission_brief = generate_mission_brief({
            "mission_type": mission_type,
            "selection_id": selection_id
        })
    except Exception as e:
        print(f"[Agent 1] Execution error: {e}", file=sys.stderr)
        return 2

    # 3. Validate Agent 1 handoff
    if not isinstance(mission_brief, dict):
        print("[Agent 1] Execution error: mission_brief is not a dict", file=sys.stderr)
        return 2
    required_keys = {"mission_id", "mission_type", "objective", "selection_id"}
    if not required_keys.issubset(mission_brief.keys()):
        print(f"[Agent 1] Execution error: missing required keys: {required_keys - mission_brief.keys()}", file=sys.stderr)
        return 2
    if not isinstance(mission_brief.get("mission_id"), str) or not mission_brief["mission_id"]:
        print("[Agent 1] Execution error: mission_id must be non-empty string", file=sys.stderr)
        return 2
    if not isinstance(mission_brief.get("mission_type"), str) or not mission_brief["mission_type"]:
        print("[Agent 1] Execution error: mission_type must be non-empty string", file=sys.stderr)
        return 2
    if not isinstance(mission_brief.get("selection_id"), str) or not mission_brief["selection_id"]:
        print("[Agent 1] Execution error: selection_id must be non-empty string", file=sys.stderr)
        return 2

    # 4. Write mission_brief.json
    try:
        _write_json(run_dir / "mission_brief.json", mission_brief)
    except Exception as e:
        print(f"[Orchestrator] mission_brief write error: {e}", file=sys.stderr)
        return 2

    # 5. Build shared context
    ctx = {
        "mission_id": mission_brief["mission_id"],
        "mission_type": mission_brief["mission_type"],
        "selection_id": mission_brief["selection_id"]
    }

    # 6. Agent 2: Event Generator
    try:
        event_package = generate_event_package(dict(ctx))
    except Exception as e:
        print(f"[Agent 2] Execution error: {e}", file=sys.stderr)
        return 2

    # 7. Write event_package.json
    try:
        _write_json(run_dir / "event_package.json", event_package)
    except Exception as e:
        print(f"[Orchestrator] event_package write error: {e}", file=sys.stderr)
        return 2

    # 8. Agent 3: NPC Configuration Generator
    try:
        npc_package = generate_npc_package(dict(ctx))
    except Exception as e:
        print(f"[Agent 3] Execution error: {e}", file=sys.stderr)
        return 2

    # 9. Write npc_package.json
    try:
        _write_json(run_dir / "npc_package.json", npc_package)
    except Exception as e:
        print(f"[Orchestrator] npc_package write error: {e}", file=sys.stderr)
        return 2

    # 10. Agent 4: Package Validator and Finalizer
    try:
        result = validate_and_finalize(mission_brief, event_package, npc_package)
    except Exception as e:
        print(f"[Agent 4] Execution error: {e}", file=sys.stderr)
        return 2

    # 11. Validate Agent 4 result
    if not isinstance(result, dict) or "status" not in result:
        print("[Agent 4] Malformed result: missing status", file=sys.stderr)
        return 2

    # 12. Terminal artifact write
    try:
        if result["status"] == "accepted":
            _write_json(run_dir / "final_package.json", result)
            return 0
        elif result["status"] == "rejected":
            _write_json(run_dir / "rejection_report.json", result)
            return 1
        else:
            print(f"[Agent 4] Unknown status: {result.get('status')}", file=sys.stderr)
            return 2
    except Exception as e:
        print(f"[Orchestrator] terminal artifact write error: {e}", file=sys.stderr)
        return 2