# Event Generator - Agent 2 of the Project Sentinel Assignment #3 crew.
# Generates an event package from a mission brief context.
# Source: projects/project-sentinel/GAME_DESIGN_DOCUMENT.md

from data.project_sentinel_content import EVENTS


def generate_event_package(event_context: dict) -> dict:
    """
    Generate an event package from a mission brief context.

    Args:
        event_context: Dictionary containing 'mission_id', 'mission_type', 'selection_id'.

    Returns:
        Dictionary with mission_id and event information.

    Raises:
        ValueError: If request is invalid or mission_type is not permitted.
    """
    if not isinstance(event_context, dict):
        raise ValueError("event_context must be a dictionary")

    required_fields = ["mission_id", "mission_type", "selection_id"]
    for field in required_fields:
        if field not in event_context:
            raise ValueError(f"{field} is required")
        if not isinstance(event_context[field], str) or event_context[field] == "":
            raise ValueError(f"{field} must be a non-empty string")

    mission_id = event_context["mission_id"]
    mission_type = event_context["mission_type"]
    selection_id = event_context["selection_id"]

    if not isinstance(mission_type, str):
        raise ValueError("mission_type must be a string")

    if not isinstance(selection_id, str) or selection_id == "":
        raise ValueError("selection_id must be a non-empty string")

    # Deterministic event selection based on mission type
    if mission_type == "collection":
        event_type = "friendly_robot"
    elif mission_type == "repair":
        event_type = "low_gravity"
    elif mission_type == "escort":
        event_type = "mischievous_robot"
    else:
        raise ValueError(f"mission_type is not permitted: {mission_type}")

    # Validate against permitted events
    if event_type not in EVENTS:
        raise ValueError(f"event_type is not permitted: {event_type}")

    display_name = EVENTS[event_type]["display_name"]

    return {
        "mission_id": mission_id,
        "event": {
            "type": event_type,
            "display_name": display_name
        }
    }