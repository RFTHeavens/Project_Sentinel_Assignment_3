"""
Mission Brief Generator - Agent 1 of the Project Sentinel Assignment #3 crew.
Generates a mission brief from a mission type and selection identifier.
Source: projects/project-sentinel/GAME_DESIGN_DOCUMENT.md
"""

from data.project_sentinel_content import MISSION_TYPES


def generate_mission_brief(request: dict) -> dict:
    """
    Generate a mission brief from a mission type and selection identifier.

    Args:
        request: Dictionary containing 'mission_type' and 'selection_id'.

    Returns:
        Dictionary with mission_id, mission_type, objective, selection_id.

    Raises:
        ValueError: If request is invalid or mission_type is not permitted.
    """
    if not isinstance(request, dict):
        raise ValueError("request must be a dictionary")

    if "mission_type" not in request:
        raise ValueError("mission_type is required")

    if "selection_id" not in request:
        raise ValueError("selection_id is required")

    mission_type = request["mission_type"]
    selection_id = request["selection_id"]

    if not isinstance(mission_type, str):
        raise ValueError("mission_type must be a string")

    if not isinstance(selection_id, str) or selection_id == "":
        raise ValueError("selection_id must be a non-empty string")

    if mission_type not in MISSION_TYPES:
        raise ValueError(f"mission_type is not permitted: {mission_type}")

    display_name = MISSION_TYPES[mission_type]["display_name"]
    mission_id = f"{mission_type}_{selection_id}"
    objective = f"{MISSION_TYPES[mission_type]['display_name']} mission for Project Sentinel"

    return {
        "mission_id": f"{mission_type}_{selection_id}",
        "mission_type": mission_type,
        "objective": objective,
        "selection_id": selection_id,
    }


if __name__ == "__main__":
    # Quick self-test
    result = generate_mission_brief({"mission_type": "collection", "selection_id": "demo_001"})
    print(f"mission_id: {result['mission_id']}")
    print(f"mission_type: {result['mission_type']}")
    print(f"objective: {result['objective']}")
    print(f"selection_id: {result['selection_id']}")