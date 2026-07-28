#!/usr/bin/env python3
# Entry point for Assignment #3 Agent Crew
# Raw Python stdlib only - no external dependencies

from orchestrator import run_pipeline
import argparse
import sys


def main():
    parser = argparse.ArgumentParser(description="Project Sentinel Agent Crew - Assignment #3")
    parser.add_argument("--mission-type", required=True, help="Mission type: collection, repair, or escort")
    parser.add_argument("--selection-id", required=True, help="Generation seed or selection identifier")
    args = parser.parse_args()

    try:
        from orchestrator import run_pipeline
        exit_code = run_pipeline(args.mission_type, args.selection_id)
        sys.exit(exit_code)
    except ValueError as e:
        print(f"Validation error: {e}", file=sys.__stderr__)
        sys.exit(2)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.__stderr__)
        sys.exit(2)


if __name__ == "__main__":
    main()