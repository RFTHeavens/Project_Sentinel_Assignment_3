# NPC Configuration Generator - Agent 3 of the Project Sentinel Assignment #3 crew.
# Produces an NPC configuration package from a mission brief context.
# Source: projects/project-sentinel/GAME_DESIGN_DOCUMENT.md

from data.project_sentinel_content import NPC_TYPES


def generate_npc_package(npc_context: dict) -> dict:
    """
    Generate an NPC configuration package from a mission brief context.

    Args:
        npc_context: Dictionary containing 'mission_id', 'mission_type', 'selection_id'.

    Returns:
        Dictionary with mission_id and NPC information.

    Raises:
        ValueError: If request is invalid or mission_type is not permitted.
    """
    if not isinstance(npc_context, dict):
        raise ValueError("npc_context must be a dictionary")

    required_fields = ["mission_id", "mission_type", "selection_id"]
    for field in required_fields:
        if field not in npc_context:
            raise ValueError(f"{field} is required")
        if not isinstance(npc_context[field], str) or npc_context[field] == "":
            raise ValueError(f"{field} must be a non-empty string")

    mission_id = npc_context["mission_id"]
    mission_type = npc_context["mission_type"]
    selection_id = npc_context["selection_id"]

    if not isinstance(mission_type, str):
        raise ValueError("mission_type must be a string")

    if not isinstance(selection_id, str) or selection_id == "":
        raise ValueError("selection_id must be a non-empty string")

    # Deterministic NPC selection based on mission type
    if mission_type == "collection":
        npc_type = "guide_bot"
    elif mission_type == "repair":
        npc_type = "maintenance_bot"
    elif mission_type == "escort":
        npc_type = "maintenance_bot"
    else:
        raise ValueError(f"mission_type is not permitted: {mission_type}")

    # Validate against permitted NPC types
    if npc_type not in NPC_TYPES:
        raise ValueError(f"npc_type is not permitted: {npc_type}")

    display_name = NPC_TYPES[npc_type]["display_name"]

    return {
        "mission_id": mission_id,
        "npc": {
            "type": npc_type,
            "display_name": display_name
        }
    }