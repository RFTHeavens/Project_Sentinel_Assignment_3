# Agent 4: Package Validator & Finalizer
# Consumes mission_brief, event_package, and npc_package
# Produces final_package.json (success) or rejection_report.json (failure)
# Source: Assignment #3 requirements and Assignment #3 Q&A Guidance

from data.project_sentinel_content import MISSION_TYPES, EVENTS, NPC_TYPES

REQUIRED_MISSION_FIELDS = {"mission_id", "mission_type", "objective", "selection_id"}
REQUIRED_EVENT_FIELDS = {"mission_id", "event"}
REQUIRED_NPC_FIELDS = {"mission_id", "npc"}
VALID_MISSION_TYPES = set(MISSION_TYPES.keys())
VALID_EVENT_TYPES = set(EVENTS.keys())
VALID_NPC_TYPES = set(NPC_TYPES.keys())


def validate_and_finalize(mission_brief: dict, event_package: dict, npc_package: dict) -> dict:
    # Validate mission_brief
    if not isinstance(mission_brief, dict):
        return _rejection("invalid_mission_brief", "Mission brief must be a dictionary", mission_brief, event_package, npc_package)

    missing = REQUIRED_MISSION_FIELDS - set(mission_brief.keys())
    if missing:
        return _rejection("missing_required_fields", f"Mission brief missing fields: {sorted(missing)}", mission_brief, event_package, npc_package)

    if mission_brief["mission_type"] not in VALID_MISSION_TYPES:
        return _rejection("invalid_mission_type", f"Mission type '{mission_brief['mission_type']}' not permitted", mission_brief, event_package, npc_package)

    # Validate event_package
    if not isinstance(event_package, dict):
        return _rejection("invalid_event_package", "Event package must be a dictionary", mission_brief, event_package, npc_package)

    if "mission_id" not in event_package or "event" not in event_package:
        return _rejection("missing_required_fields", "Event package missing required fields: mission_id, event", mission_brief, event_package, npc_package)

    if "type" not in event_package["event"] or "display_name" not in event_package["event"]:
        return _rejection("missing_required_fields", "Event package missing required nested fields: event.type, event.display_name", mission_brief, event_package, npc_package)

    if event_package["event"]["type"] not in VALID_EVENT_TYPES:
        return _rejection("invalid_event_type", f"Event type '{event_package['event']['type']}' not permitted", mission_brief, event_package, npc_package)

    # Validate NPC package
    if not isinstance(npc_package, dict):
        return _rejection("invalid_npc_package", "NPC package must be a dictionary", mission_brief, event_package, npc_package)

    if "mission_id" not in npc_package or "npc" not in npc_package:
        return _rejection("missing_required_fields", "NPC package missing required fields: mission_id, npc", mission_brief, event_package, npc_package)

    if "type" not in npc_package["npc"] or "display_name" not in npc_package["npc"]:
        return _rejection("missing_required_fields", "NPC package missing required nested fields: npc.type, npc.display_name", mission_brief, event_package, npc_package)

    if npc_package["npc"]["type"] not in VALID_NPC_TYPES:
        return _rejection("invalid_npc_type", f"NPC type '{npc_package['npc']['type']}' not permitted", mission_brief, event_package, npc_package)

    # Three-way mission ID consistency check
    mission_id = mission_brief["mission_id"]
    if event_package["mission_id"] != mission_id:
        return _rejection("mission_id_mismatch", "Event package mission_id does not match mission_brief mission_id", mission_brief, event_package, npc_package)
    if npc_package["mission_id"] != mission_id:
        return _rejection("mission_id_mismatch", "NPC package mission_id does not match mission_brief mission_id", mission_brief, event_package, npc_package)

    # Success
    return {
        "status": "accepted",
        "mission": mission_brief,
        "event": event_package["event"],
        "npc": npc_package["npc"],
        "metadata": {
            "version": "1.0"
        }
    }


def _rejection(check: str, detail: str, mission_brief, event_package, npc_package):
    return {
        "status": "rejected",
        "failed_checks": [
            {"check": check, "detail": detail}
        ],
        "source_artifacts": {
            "mission_brief": mission_brief,
            "event_package": event_package,
            "npc_package": npc_package
        }
    }