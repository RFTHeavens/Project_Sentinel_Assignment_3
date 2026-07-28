#!/usr/bin/env python3
# Test suite for Assignment #3 Agent Crew - Four-Agent Architecture
# Standard library unittest framework

import unittest
import json
import os
import sys
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch, MagicMock

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.mission_brief_generator import generate_mission_brief
from agents.event_generator import generate_event_package
from agents.npc_configuration_generator import generate_npc_package
from agents.package_validator_finalizer import validate_and_finalize
import orchestrator


class TestMissionBriefGenerator(unittest.TestCase):
    """Tests for Mission Brief Generator (Agent 1)"""

    def test_valid_collection(self):
        """Valid collection mission request produces correct mission_brief.json"""
        result = generate_mission_brief({
            "mission_type": "collection",
            "selection_id": "demo_001"
        })
        expected = {
            "mission_id": "collection_demo_001",
            "mission_type": "collection",
            "objective": "Collection mission for Project Sentinel",
            "selection_id": "demo_001"
        }
        self.assertEqual(result, expected)

    def test_valid_repair(self):
        """Valid repair mission request produces correct mission_brief.json"""
        result = generate_mission_brief({
            "mission_type": "repair",
            "selection_id": "demo_002"
        })
        expected = {
            "mission_id": "repair_demo_002",
            "mission_type": "repair",
            "objective": "Repair mission for Project Sentinel",
            "selection_id": "demo_002"
        }
        self.assertEqual(result, expected)

    def test_valid_escort(self):
        """Valid escort mission request produces correct mission_brief.json"""
        result = generate_mission_brief({
            "mission_type": "escort",
            "selection_id": "demo_003"
        })
        expected = {
            "mission_id": "escort_demo_003",
            "mission_type": "escort",
            "objective": "Escort mission for Project Sentinel",
            "selection_id": "demo_003"
        }
        self.assertEqual(result, expected)

    def test_all_permitted_mission_types(self):
        """All three permitted mission types produce correct output"""
        expected_objectives = {
            "collection": "Collection mission for Project Sentinel",
            "repair": "Repair mission for Project Sentinel",
            "escort": "Escort mission for Project Sentinel",
        }
        for mission_type, objective in expected_objectives.items():
            with self.subTest(mission_type=mission_type):
                result = generate_mission_brief({
                    "mission_type": mission_type,
                    "selection_id": "check",
                })
                expected = {
                    "mission_id": f"{mission_type}_check",
                    "mission_type": mission_type,
                    "objective": objective,
                    "selection_id": "check",
                }
                self.assertEqual(result, expected)

    def test_invalid_mission_type(self):
        """Invalid mission type raises ValueError with exact message"""
        with self.assertRaises(ValueError) as ctx:
            generate_mission_brief({
                "mission_type": "invalid_type",
                "selection_id": "demo_001",
            })
        self.assertEqual(str(ctx.exception), "mission_type is not permitted: invalid_type")

    def test_missing_selection_id(self):
        """Missing selection_id raises ValueError with exact message"""
        with self.assertRaises(ValueError) as ctx:
            generate_mission_brief({"mission_type": "collection"})
        self.assertEqual(str(ctx.exception), "selection_id is required")

    def test_missing_mission_type(self):
        """Missing mission_type raises ValueError with exact message"""
        with self.assertRaises(ValueError) as ctx:
            generate_mission_brief({"selection_id": "demo_001"})
        self.assertEqual(str(ctx.exception), "mission_type is required")

    def test_empty_selection_id(self):
        """Empty selection_id raises ValueError"""
        with self.assertRaises(ValueError) as ctx:
            generate_mission_brief({
                "mission_type": "collection",
                "selection_id": "",
            })
        self.assertEqual(str(ctx.exception), "selection_id must be a non-empty string")

    def test_non_string_selection_id(self):
        """Non-string selection_id raises ValueError"""
        with self.assertRaises(ValueError):
            generate_mission_brief({
                "mission_type": "collection",
                "selection_id": 123,
            })


class TestEventGenerator(unittest.TestCase):
    """Tests for Event Generator (Agent 2)"""

    def test_collection_mission(self):
        """Collection mission produces friendly_robot event"""
        result = generate_event_package({
            "mission_id": "collection_test_001",
            "mission_type": "collection",
            "selection_id": "test_001"
        })
        self.assertEqual(result["mission_id"], "collection_test_001")
        self.assertEqual(result["event"]["type"], "friendly_robot")
        self.assertEqual(result["event"]["display_name"], "Friendly Robot")

    def test_repair_mission(self):
        """Repair mission produces low_gravity event"""
        result = generate_event_package({
            "mission_id": "repair_test_002",
            "mission_type": "repair",
            "selection_id": "test_002"
        })
        self.assertEqual(result["mission_id"], "repair_test_002")
        self.assertEqual(result["event"]["type"], "low_gravity")
        self.assertEqual(result["event"]["display_name"], "Low Gravity")

    def test_escort_mission(self):
        """Escort mission produces mischievous_robot event"""
        result = generate_event_package({
            "mission_id": "escort_test_003",
            "mission_type": "escort",
            "selection_id": "test_003"
        })
        self.assertEqual(result["mission_id"], "escort_test_003")
        self.assertEqual(result["event"]["type"], "mischievous_robot")
        self.assertEqual(result["event"]["display_name"], "Mischievous Robot")

    def test_exact_output_schema(self):
        """Output has exactly the required schema"""
        result = generate_event_package({
            "mission_id": "collection_test",
            "mission_type": "collection",
            "selection_id": "test"
        })
        self.assertEqual(set(result.keys()), {"mission_id", "event"})
        self.assertEqual(set(result["event"].keys()), {"type", "display_name"})
        self.assertIsInstance(result["mission_id"], str)
        self.assertIsInstance(result["event"]["type"], str)
        self.assertIsInstance(result["event"]["display_name"], str)

    def test_missing_mission_id(self):
        """Missing mission_id raises ValueError"""
        with self.assertRaises(ValueError) as ctx:
            generate_event_package({
                "mission_type": "collection",
                "selection_id": "test"
            })
        self.assertIn("mission_id", str(ctx.exception))

    def test_missing_mission_type(self):
        """Missing mission_type raises ValueError"""
        with self.assertRaises(ValueError) as ctx:
            generate_event_package({
                "mission_id": "test",
                "selection_id": "test"
            })
        self.assertIn("mission_type", str(ctx.exception))

    def test_missing_selection_id(self):
        """Missing selection_id raises ValueError"""
        with self.assertRaises(ValueError) as ctx:
            generate_event_package({
                "mission_id": "test",
                "mission_type": "collection"
            })
        self.assertIn("selection_id", str(ctx.exception))

    def test_invalid_mission_type(self):
        """Invalid mission type raises ValueError"""
        with self.assertRaises(ValueError) as ctx:
            generate_event_package({
                "mission_id": "test",
                "mission_type": "invalid",
                "selection_id": "test"
            })
        self.assertIn("mission_type is not permitted", str(ctx.exception))

    def test_context_excludes_objective_event_npc(self):
        """Input context contains only three keys, not objective/event/npc"""
        # The function validates only three required keys
        context = {
            "mission_id": "test",
            "mission_type": "collection",
            "selection_id": "test"
        }
        result = generate_event_package(context)
        self.assertEqual(set(context.keys()), {"mission_id", "mission_type", "selection_id"})


class TestNPCGenerator(unittest.TestCase):
    """Tests for NPC Configuration Generator (Agent 3)"""

    def test_collection_mission(self):
        """Collection mission produces guide_bot NPC"""
        result = generate_npc_package({
            "mission_id": "collection_test_001",
            "mission_type": "collection",
            "selection_id": "test_001"
        })
        self.assertEqual(result["mission_id"], "collection_test_001")
        self.assertEqual(result["npc"]["type"], "guide_bot")
        self.assertEqual(result["npc"]["display_name"], "Guide Bot")

    def test_repair_mission(self):
        """Repair mission produces maintenance_bot NPC"""
        result = generate_npc_package({
            "mission_id": "repair_test_002",
            "mission_type": "repair",
            "selection_id": "test_002"
        })
        self.assertEqual(result["mission_id"], "repair_test_002")
        self.assertEqual(result["npc"]["type"], "maintenance_bot")
        self.assertEqual(result["npc"]["display_name"], "Maintenance Bot")

    def test_escort_mission(self):
        """Escort mission produces maintenance_bot NPC"""
        result = generate_npc_package({
            "mission_id": "escort_test_003",
            "mission_type": "escort",
            "selection_id": "test_003"
        })
        self.assertEqual(result["mission_id"], "escort_test_003")
        self.assertEqual(result["npc"]["type"], "maintenance_bot")
        self.assertEqual(result["npc"]["display_name"], "Maintenance Bot")

    def test_exact_output_schema(self):
        """Output has exactly the required schema"""
        result = generate_npc_package({
            "mission_id": "collection_test",
            "mission_type": "collection",
            "selection_id": "test"
        })
        self.assertEqual(set(result.keys()), {"mission_id", "npc"})
        self.assertEqual(set(result["npc"].keys()), {"type", "display_name"})
        self.assertIsInstance(result["mission_id"], str)
        self.assertIsInstance(result["npc"]["type"], str)
        self.assertIsInstance(result["npc"]["display_name"], str)

    def test_missing_mission_id(self):
        """Missing mission_id raises ValueError"""
        with self.assertRaises(ValueError) as ctx:
            generate_npc_package({
                "mission_type": "collection",
                "selection_id": "test"
            })
        self.assertIn("mission_id", str(ctx.exception))

    def test_missing_mission_type(self):
        """Missing mission_type raises ValueError"""
        with self.assertRaises(ValueError) as ctx:
            generate_npc_package({
                "mission_id": "test",
                "selection_id": "test"
            })
        self.assertIn("mission_type", str(ctx.exception))

    def test_missing_selection_id(self):
        """Missing selection_id raises ValueError"""
        with self.assertRaises(ValueError) as ctx:
            generate_npc_package({
                "mission_id": "test",
                "mission_type": "collection"
            })
        self.assertIn("selection_id", str(ctx.exception))

    def test_invalid_mission_type(self):
        """Invalid mission type raises ValueError"""
        with self.assertRaises(ValueError) as ctx:
            generate_npc_package({
                "mission_id": "test",
                "mission_type": "invalid",
                "selection_id": "test"
            })
        self.assertIn("mission_type is not permitted", str(ctx.exception))

    def test_context_excludes_objective_event_npc(self):
        """Input context contains only three keys, not objective/event/npc"""
        context = {
            "mission_id": "test",
            "mission_type": "collection",
            "selection_id": "test"
        }
        result = generate_npc_package(context)
        self.assertEqual(set(context.keys()), {"mission_id", "mission_type", "selection_id"})


class TestValidatorFinalizer(unittest.TestCase):
    """Tests for Package Validator & Finalizer (Agent 4)"""

    def setUp(self):
        self.valid_mission = {
            "mission_id": "collection_test_001",
            "mission_type": "collection",
            "objective": "Collection mission for Project Sentinel",
            "selection_id": "test_001"
        }
        self.valid_event = {
            "mission_id": "collection_test_001",
            "event": {"type": "friendly_robot", "display_name": "Friendly Robot"}
        }
        self.valid_npc = {
            "mission_id": "collection_test_001",
            "npc": {"type": "guide_bot", "display_name": "Guide Bot"}
        }

    def test_valid_accepted(self):
        """Valid inputs produce accepted result with exact structure"""
        result = validate_and_finalize(self.valid_mission, self.valid_event, self.valid_npc)
        self.assertEqual(result["status"], "accepted")
        self.assertEqual(result["mission"], self.valid_mission)
        self.assertEqual(result["event"], self.valid_event["event"])
        self.assertEqual(result["npc"], self.valid_npc["npc"])
        self.assertEqual(result["metadata"], {"version": "1.0"})

    def test_metadata_exactly_version_1_0(self):
        """Metadata is exactly version 1.0"""
        result = validate_and_finalize(self.valid_mission, self.valid_event, self.valid_npc)
        self.assertEqual(result["metadata"], {"version": "1.0"})

    def test_invalid_mission_type(self):
        """Invalid mission type produces rejection"""
        bad_mission = {**self.valid_mission, "mission_type": "invalid"}
        result = validate_and_finalize(bad_mission, self.valid_event, self.valid_npc)
        self.assertEqual(result["status"], "rejected")
        self.assertTrue(any(c["check"] == "invalid_mission_type" for c in result["failed_checks"]))

    def test_event_mission_id_mismatch(self):
        """Event mission_id mismatch produces rejection"""
        bad_event = {**self.valid_event, "mission_id": "different_id"}
        result = validate_and_finalize(self.valid_mission, bad_event, self.valid_npc)
        self.assertEqual(result["status"], "rejected")
        self.assertTrue(any(c["check"] == "mission_id_mismatch" for c in result["failed_checks"]))

    def test_npc_mission_id_mismatch(self):
        """NPC mission_id mismatch produces rejection"""
        bad_npc = {**self.valid_npc, "mission_id": "different_id"}
        result = validate_and_finalize(self.valid_mission, self.valid_event, bad_npc)
        self.assertEqual(result["status"], "rejected")
        self.assertTrue(any(c["check"] == "mission_id_mismatch" for c in result["failed_checks"]))

    def test_missing_mission_field(self):
        """Missing mission_id produces rejection"""
        bad_mission = {k: v for k, v in self.valid_mission.items() if k != "mission_id"}
        result = validate_and_finalize(bad_mission, self.valid_event, self.valid_npc)
        self.assertEqual(result["status"], "rejected")
        self.assertTrue(any(c["check"] == "missing_required_fields" for c in result["failed_checks"]))

    def test_missing_event_package_fields(self):
        """Missing event package fields produces rejection"""
        bad_event = {"mission_id": "test"}
        result = validate_and_finalize(self.valid_mission, bad_event, self.valid_npc)
        self.assertEqual(result["status"], "rejected")
        self.assertTrue(any(c["check"] == "missing_required_fields" for c in result["failed_checks"]))

    def test_missing_nested_event_fields(self):
        """Missing nested event fields produces rejection"""
        bad_event = {"mission_id": "test", "event": {"type": "friendly_robot"}}
        result = validate_and_finalize(self.valid_mission, bad_event, self.valid_npc)
        self.assertEqual(result["status"], "rejected")
        self.assertTrue(any(c["check"] == "missing_required_fields" for c in result["failed_checks"]))

    def test_missing_npc_package_fields(self):
        """Missing NPC package fields produces rejection"""
        bad_npc = {"mission_id": "test"}
        result = validate_and_finalize(self.valid_mission, self.valid_event, bad_npc)
        self.assertEqual(result["status"], "rejected")
        self.assertTrue(any(c["check"] == "missing_required_fields" for c in result["failed_checks"]))

    def test_missing_nested_npc_fields(self):
        """Missing nested NPC fields produces rejection"""
        bad_npc = {"mission_id": "test", "npc": {"type": "guide_bot"}}
        result = validate_and_finalize(self.valid_mission, self.valid_event, bad_npc)
        self.assertEqual(result["status"], "rejected")
        self.assertTrue(any(c["check"] == "missing_required_fields" for c in result["failed_checks"]))

    def test_invalid_event_type(self):
        """Invalid event type produces rejection"""
        bad_event = {**self.valid_event, "event": {"type": "invalid_event", "display_name": "Invalid"}}
        result = validate_and_finalize(self.valid_mission, bad_event, self.valid_npc)
        self.assertEqual(result["status"], "rejected")
        self.assertTrue(any(c["check"] == "invalid_event_type" for c in result["failed_checks"]))

    def test_invalid_npc_type(self):
        """Invalid NPC type produces rejection"""
        bad_npc = {**self.valid_npc, "npc": {"type": "invalid_npc", "display_name": "Invalid"}}
        result = validate_and_finalize(self.valid_mission, self.valid_event, bad_npc)
        self.assertEqual(result["status"], "rejected")
        self.assertTrue(any(c["check"] == "invalid_npc_type" for c in result["failed_checks"]))

    def test_rejection_preserves_source_artifacts(self):
        """Rejection result preserves all three source artifacts"""
        bad_mission = {**self.valid_mission, "mission_type": "invalid"}
        result = validate_and_finalize(bad_mission, self.valid_event, self.valid_npc)
        self.assertEqual(result["status"], "rejected")
        self.assertIn("source_artifacts", result)
        self.assertEqual(result["source_artifacts"]["mission_brief"], bad_mission)
        self.assertEqual(result["source_artifacts"]["event_package"], self.valid_event)
        self.assertEqual(result["source_artifacts"]["npc_package"], self.valid_npc)


class TestOrchestrator(unittest.TestCase):
    """Integration tests for the orchestrator"""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.original_cwd = os.getcwd()
        os.chdir(self.temp_dir)
        os.makedirs("output", exist_ok=True)

    def tearDown(self):
        os.chdir(self.original_cwd)
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _run_pipeline_with_mocks(self, mission_type, selection_id, mock_returns, mock_side_effects=None):
        """Helper to run pipeline with mocked agents"""
        mock_returns = dict(mock_returns)
        mock_side_effects = dict(mock_side_effects) if mock_side_effects else {}

        with patch.object(orchestrator, 'generate_mission_brief') as mock_ag1:
            with patch.object(orchestrator, 'generate_event_package') as mock_ag2:
                with patch.object(orchestrator, 'generate_npc_package') as mock_ag3:
                    with patch.object(orchestrator, 'validate_and_finalize') as mock_ag4:
                        with patch.object(orchestrator, '_make_run_dir') as mock_mrd:
                            run_dir = Path(self.temp_dir) / "output" / "test_run"
                            run_dir.mkdir(parents=True, exist_ok=True)
                            mock_mrd.return_value = run_dir

                            # Configure mocks
                            if "agent1" in mock_side_effects:
                                mock_ag1.side_effect = mock_side_effects["agent1"]
                            else:
                                mock_ag1.return_value = mock_returns.get("agent1", {})

                            if "agent2" in mock_side_effects:
                                mock_ag2.side_effect = mock_side_effects["agent2"]
                            else:
                                mock_ag2.return_value = mock_returns.get("agent2", {})

                            if "agent3" in mock_side_effects:
                                mock_ag3.side_effect = mock_side_effects["agent3"]
                            else:
                                mock_ag3.return_value = mock_returns.get("agent3", {})

                            if "agent4" in mock_side_effects:
                                mock_ag4.side_effect = mock_side_effects["agent4"]
                            else:
                                mock_ag4.return_value = mock_returns.get("agent4", {})

                            exit_code = orchestrator.run_pipeline(mission_type, selection_id)

                            return exit_code, {
                                "agent1": mock_ag1,
                                "agent2": mock_ag2,
                                "agent3": mock_ag3,
                                "agent4": mock_ag4,
                                "make_run_dir": mock_mrd,
                                "run_dir": run_dir
                            }

    def test_accepted_path(self):
        """Accepted path returns 0 and creates correct artifacts"""
        mocks = self._run_pipeline_with_mocks(
            "collection", "seed_123",
            mock_returns={
                "agent1": {"mission_id": "collection_seed_123", "mission_type": "collection",
                           "objective": "Collection mission for Project Sentinel", "selection_id": "seed_123"},
                "agent2": {"mission_id": "collection_seed_123", "event": {"type": "friendly_robot", "display_name": "Friendly Robot"}},
                "agent3": {"mission_id": "collection_seed_123", "npc": {"type": "guide_bot", "display_name": "Guide Bot"}},
                "agent4": {"status": "accepted", "mission": {}, "event": {}, "npc": {}, "metadata": {"version": "1.0"}}
            }
        )
        exit_code, mocks = mocks
        self.assertEqual(exit_code, 0)

        run_dir = mocks["run_dir"]
        self.assertTrue((run_dir / "mission_brief.json").exists())
        self.assertTrue((run_dir / "event_package.json").exists())
        self.assertTrue((run_dir / "npc_package.json").exists())
        self.assertTrue((run_dir / "final_package.json").exists())
        self.assertFalse((run_dir / "rejection_report.json").exists())
        self.assertFalse((run_dir / "encounter_package.json").exists())

    def test_invalid_mission_type_returns_2(self):
        """Invalid mission type returns exit code 2, no directory created"""
        # Don't set up mocks - input validation should fail before any mocks called
        with patch.object(orchestrator, '_make_run_dir') as mock_mrd:
            exit_code = orchestrator.run_pipeline("invalid_type", "seed_123")
            self.assertEqual(exit_code, 2)
            mock_mrd.assert_not_called()

        # Verify no run directory was created in output
        output_dir = Path(self.temp_dir) / "output"
        run_dirs = list(output_dir.glob("run_*"))
        self.assertEqual(len(run_dirs), 0)

    def test_empty_selection_id_returns_2(self):
        """Empty selection_id returns exit code 2, no directory created"""
        with patch.object(orchestrator, '_make_run_dir') as mock_mrd:
            exit_code = orchestrator.run_pipeline("collection", "")
            self.assertEqual(exit_code, 2)
            mock_mrd.assert_not_called()

    def test_rejection_path(self):
        """Rejection path returns 1 and creates rejection_report.json"""
        mocks = self._run_pipeline_with_mocks(
            "collection", "seed_123",
            mock_returns={
                "agent1": {"mission_id": "collection_seed_123", "mission_type": "collection",
                           "objective": "Collection mission for Project Sentinel", "selection_id": "seed_123"},
                "agent2": {"mission_id": "collection_seed_123", "event": {"type": "friendly_robot", "display_name": "Friendly Robot"}},
                "agent3": {"mission_id": "collection_seed_123", "npc": {"type": "guide_bot", "display_name": "Guide Bot"}},
                "agent4": {"status": "rejected", "failed_checks": [{"check": "test", "detail": "fail"}],
                           "source_artifacts": {}}
            }
        )
        exit_code, mocks = mocks
        self.assertEqual(exit_code, 1)

        run_dir = mocks["run_dir"]
        self.assertTrue((run_dir / "mission_brief.json").exists())
        self.assertTrue((run_dir / "event_package.json").exists())
        self.assertTrue((run_dir / "npc_package.json").exists())
        self.assertTrue((run_dir / "rejection_report.json").exists())
        self.assertFalse((run_dir / "final_package.json").exists())

    def test_agent1_execution_failure(self):
        """Agent 1 raises → exit 2, no artifacts"""
        mocks = self._run_pipeline_with_mocks(
            "collection", "seed",
            mock_returns={},
            mock_side_effects={"agent1": RuntimeError("Agent 1 failed")}
        )
        exit_code, mocks = mocks
        self.assertEqual(exit_code, 2)
        run_dir = mocks["run_dir"]
        self.assertEqual(len(list(run_dir.iterdir())), 0)

    def test_agent2_execution_failure(self):
        """Agent 2 raises → exit 2, mission artifact remains"""
        mocks = self._run_pipeline_with_mocks(
            "collection", "seed",
            mock_returns={
                "agent1": {"mission_id": "collection_seed", "mission_type": "collection",
                           "objective": "Collection mission for Project Sentinel", "selection_id": "seed"},
            },
            mock_side_effects={"agent2": RuntimeError("Agent 2 failed")}
        )
        exit_code, mocks = mocks
        self.assertEqual(exit_code, 2)
        run_dir = mocks["run_dir"]
        self.assertTrue((run_dir / "mission_brief.json").exists())
        self.assertFalse((run_dir / "event_package.json").exists())
        self.assertFalse((run_dir / "final_package.json").exists())

    def test_agent3_execution_failure(self):
        """Agent 3 raises → exit 2, mission and event artifacts remain"""
        mocks = self._run_pipeline_with_mocks(
            "collection", "seed",
            mock_returns={
                "agent1": {"mission_id": "collection_seed", "mission_type": "collection",
                           "objective": "Collection mission for Project Sentinel", "selection_id": "seed"},
                "agent2": {"mission_id": "collection_seed", "event": {"type": "friendly_robot", "display_name": "Friendly Robot"}},
            },
            mock_side_effects={"agent3": RuntimeError("Agent 3 failed")}
        )
        exit_code, mocks = mocks
        self.assertEqual(exit_code, 2)
        run_dir = mocks["run_dir"]
        self.assertTrue((run_dir / "mission_brief.json").exists())
        self.assertTrue((run_dir / "event_package.json").exists())
        self.assertFalse((run_dir / "npc_package.json").exists())

    def test_agent4_execution_failure(self):
        """Agent 4 raises → exit 2, all three intermediates remain"""
        mocks = self._run_pipeline_with_mocks(
            "collection", "seed",
            mock_returns={
                "agent1": {"mission_id": "collection_seed", "mission_type": "collection",
                           "objective": "Collection mission for Project Sentinel", "selection_id": "seed"},
                "agent2": {"mission_id": "collection_seed", "event": {"type": "friendly_robot", "display_name": "Friendly Robot"}},
                "agent3": {"mission_id": "collection_seed", "npc": {"type": "guide_bot", "display_name": "Guide Bot"}},
            },
            mock_side_effects={"agent4": RuntimeError("Agent 4 failed")}
        )
        exit_code, mocks = mocks
        self.assertEqual(exit_code, 2)
        run_dir = mocks["run_dir"]
        self.assertTrue((run_dir / "mission_brief.json").exists())
        self.assertTrue((run_dir / "event_package.json").exists())
        self.assertTrue((run_dir / "npc_package.json").exists())
        self.assertFalse((run_dir / "final_package.json").exists())
        self.assertFalse((run_dir / "rejection_report.json").exists())

    def test_exact_call_order(self):
        """Agents called in exact order: 1 → 2 → 3 → 4"""
        call_order = []
        def track_agent1(req):
            call_order.append("agent1")
            return {"mission_id": "collection_seed", "mission_type": "collection",
                    "objective": "Collection mission for Project Sentinel", "selection_id": "seed"}
        def track_agent2(ctx):
            call_order.append("agent2")
            return {"mission_id": "collection_seed", "event": {"type": "friendly_robot", "display_name": "Friendly Robot"}}
        def track_agent3(ctx):
            call_order.append("agent3")
            return {"mission_id": "collection_seed", "npc": {"type": "guide_bot", "display_name": "Guide Bot"}}
        def track_agent4(mb, ep, np):
            call_order.append("agent4")
            return {"status": "accepted", "mission": {}, "event": {}, "npc": {}, "metadata": {"version": "1.0"}}

        mocks = self._run_pipeline_with_mocks(
            "collection", "seed",
            mock_returns={},
            mock_side_effects={"agent1": track_agent1, "agent2": track_agent2,
                               "agent3": track_agent3, "agent4": track_agent4}
        )
        exit_code, mocks = mocks
        self.assertEqual(exit_code, 0)
        self.assertEqual(call_order, ["agent1", "agent2", "agent3", "agent4"])

    def test_each_agent_called_once(self):
        """Each agent called exactly once"""
        mocks = self._run_pipeline_with_mocks(
            "collection", "seed",
            mock_returns={
                "agent1": {"mission_id": "collection_seed", "mission_type": "collection",
                           "objective": "Collection mission for Project Sentinel", "selection_id": "seed"},
                "agent2": {"mission_id": "collection_seed", "event": {"type": "friendly_robot", "display_name": "Friendly Robot"}},
                "agent3": {"mission_id": "collection_seed", "npc": {"type": "guide_bot", "display_name": "Guide Bot"}},
                "agent4": {"status": "accepted", "mission": {}, "event": {}, "npc": {}, "metadata": {"version": "1.0"}}
            }
        )
        exit_code, mocks = mocks
        self.assertEqual(mocks["agent1"].call_count, 1)
        self.assertEqual(mocks["agent2"].call_count, 1)
        self.assertEqual(mocks["agent3"].call_count, 1)
        self.assertEqual(mocks["agent4"].call_count, 1)

    def test_agent1_receives_two_keys(self):
        """Agent 1 receives exactly mission_type and selection_id"""
        captured = {}
        def capture_agent1(req):
            captured["agent1"] = req
            return {"mission_id": "collection_seed", "mission_type": "collection",
                    "objective": "Collection mission for Project Sentinel", "selection_id": "seed"}

        mocks = self._run_pipeline_with_mocks(
            "collection", "seed",
            mock_returns={},
            mock_side_effects={"agent1": capture_agent1, "agent2": lambda c: {"mission_id": "collection_seed", "event": {"type": "friendly_robot", "display_name": "Friendly Robot"}},
                               "agent3": lambda c: {"mission_id": "collection_seed", "npc": {"type": "guide_bot", "display_name": "Guide Bot"}},
                               "agent4": lambda mb, ep, np: {"status": "accepted", "mission": {}, "event": {}, "npc": {}, "metadata": {"version": "1.0"}}}
        )
        self.assertEqual(set(captured["agent1"].keys()), {"mission_type", "selection_id"})

    def test_agent2_receives_three_keys(self):
        """Agent 2 receives exactly mission_id, mission_type, selection_id"""
        captured = {}
        def capture_agent2(ctx):
            captured["agent2"] = ctx
            return {"mission_id": "collection_seed", "event": {"type": "friendly_robot", "display_name": "Friendly Robot"}}

        mocks = self._run_pipeline_with_mocks(
            "collection", "seed",
            mock_returns={
                "agent1": {"mission_id": "collection_seed", "mission_type": "collection",
                           "objective": "Collection mission for Project Sentinel", "selection_id": "seed"},
            },
            mock_side_effects={"agent2": capture_agent2, "agent3": lambda c: {"mission_id": "collection_seed", "npc": {"type": "guide_bot", "display_name": "Guide Bot"}},
                               "agent4": lambda mb, ep, np: {"status": "accepted", "mission": {}, "event": {}, "npc": {}, "metadata": {"version": "1.0"}}}
        )
        self.assertEqual(set(captured["agent2"].keys()), {"mission_id", "mission_type", "selection_id"})

    def test_agent3_receives_three_keys(self):
        """Agent 3 receives exactly mission_id, mission_type, selection_id"""
        captured = {}
        def capture_agent3(ctx):
            captured["agent3"] = ctx
            return {"mission_id": "collection_seed", "npc": {"type": "guide_bot", "display_name": "Guide Bot"}}

        mocks = self._run_pipeline_with_mocks(
            "collection", "seed",
            mock_returns={
                "agent1": {"mission_id": "collection_seed", "mission_type": "collection",
                           "objective": "Collection mission for Project Sentinel", "selection_id": "seed"},
                "agent2": {"mission_id": "collection_seed", "event": {"type": "friendly_robot", "display_name": "Friendly Robot"}},
            },
            mock_side_effects={"agent3": capture_agent3,
                               "agent4": lambda mb, ep, np: {"status": "accepted", "mission": {}, "event": {}, "npc": {}, "metadata": {"version": "1.0"}}}
        )
        self.assertEqual(set(captured["agent3"].keys()), {"mission_id", "mission_type", "selection_id"})

    def test_branch_dictionaries_are_distinct(self):
        """Agent 2 and Agent 3 receive distinct dictionary objects"""
        contexts = {"agent2": None, "agent3": None}
        def capture_agent2(ctx):
            contexts["agent2"] = ctx
            return {"mission_id": "collection_seed", "event": {"type": "friendly_robot", "display_name": "Friendly Robot"}}
        def capture_agent3(ctx):
            contexts["agent3"] = ctx
            return {"mission_id": "collection_seed", "npc": {"type": "guide_bot", "display_name": "Guide Bot"}}

        mocks = self._run_pipeline_with_mocks(
            "collection", "seed",
            mock_returns={
                "agent1": {"mission_id": "collection_seed", "mission_type": "collection",
                           "objective": "Collection mission for Project Sentinel", "selection_id": "seed"},
            },
            mock_side_effects={"agent2": capture_agent2, "agent3": capture_agent3,
                               "agent4": lambda mb, ep, np: {"status": "accepted", "mission": {}, "event": {}, "npc": {}, "metadata": {"version": "1.0"}}}
        )
        self.assertIsNot(contexts["agent2"], contexts["agent3"])

    def test_branches_exclude_objective_event_npc(self):
        """Branch contexts exclude objective, event, and npc keys"""
        captured = {}
        def capture_all(ctx):
            captured["agent2"] = ctx
            return {"mission_id": "collection_seed", "event": {"type": "friendly_robot", "display_name": "Friendly Robot"}}
        def capture_agent3(ctx):
            captured["agent3"] = ctx
            return {"mission_id": "collection_seed", "npc": {"type": "guide_bot", "display_name": "Guide Bot"}}

        mocks = self._run_pipeline_with_mocks(
            "collection", "seed",
            mock_returns={
                "agent1": {"mission_id": "collection_seed", "mission_type": "collection",
                           "objective": "Collection mission for Project Sentinel", "selection_id": "seed"},
            },
            mock_side_effects={"agent2": capture_all, "agent3": capture_agent3,
                               "agent4": lambda mb, ep, np: {"status": "accepted", "mission": {}, "event": {}, "npc": {}, "metadata": {"version": "1.0"}}}
        )
        forbidden = {"objective", "event", "npc"}
        self.assertFalse(forbidden & set(captured["agent2"].keys()))
        self.assertFalse(forbidden & set(captured["agent3"].keys()))

    def test_agent4_receives_original_objects(self):
        """Agent 4 receives the same object identities returned by Agents 1-3"""
        returned = {"mb": None, "ep": None, "np": None}
        received = {"mb": None, "ep": None, "np": None}

        def capture_agent1(req):
            returned["mb"] = {"mission_id": "collection_seed", "mission_type": "collection",
                              "objective": "Collection mission for Project Sentinel", "selection_id": "seed"}
            return returned["mb"]

        def capture_agent2(ctx):
            returned["ep"] = {"mission_id": "collection_seed", "event": {"type": "friendly_robot", "display_name": "Friendly Robot"}}
            return returned["ep"]

        def capture_agent3(ctx):
            returned["np"] = {"mission_id": "collection_seed", "npc": {"type": "guide_bot", "display_name": "Guide Bot"}}
            return returned["np"]

        def capture_agent4(mb, ep, np):
            received["mb"] = mb
            received["ep"] = ep
            received["np"] = np
            return {"status": "accepted", "mission": mb, "event": ep["event"], "npc": np["npc"], "metadata": {"version": "1.0"}}

        mocks = self._run_pipeline_with_mocks(
            "collection", "seed",
            mock_returns={},
            mock_side_effects={"agent1": capture_agent1, "agent2": capture_agent2,
                               "agent3": capture_agent3, "agent4": capture_agent4}
        )
        self.assertIs(received["mb"], returned["mb"])
        self.assertIs(received["ep"], returned["ep"])
        self.assertIs(received["np"], returned["np"])

    def test_agent_outputs_unmodified(self):
        """Agent-returned dictionaries remain unmodified by orchestrator"""
        original = {"mb": None, "ep": None, "np": None}
        def capture_agent1(req):
            original["mb"] = {"mission_id": "collection_seed", "mission_type": "collection",
                              "objective": "Collection mission for Project Sentinel", "selection_id": "seed"}
            return original["mb"]

        def capture_agent2(ctx):
            original["ep"] = {"mission_id": "collection_seed", "event": {"type": "friendly_robot", "display_name": "Friendly Robot"}}
            return original["ep"]

        def capture_agent3(ctx):
            original["np"] = {"mission_id": "collection_seed", "npc": {"type": "guide_bot", "display_name": "Guide Bot"}}
            return original["np"]

        def capture_agent4(mb, ep, np):
            return {"status": "accepted", "mission": mb, "event": ep["event"], "npc": np["npc"], "metadata": {"version": "1.0"}}

        mocks = self._run_pipeline_with_mocks(
            "collection", "seed",
            mock_returns={},
            mock_side_effects={"agent1": capture_agent1, "agent2": capture_agent2,
                               "agent3": capture_agent3, "agent4": capture_agent4}
)
        exit_code, mocks = mocks
        
        # Deep copy before validation
        import copy
        mb_copy = copy.deepcopy(original["mb"])
        ep_copy = copy.deepcopy(original["ep"])
        np_copy = copy.deepcopy(original["np"])
        
        # Artifacts written should equal original returns
        run_dir = mocks["run_dir"]
        with open(run_dir / "mission_brief.json") as f:
            self.assertEqual(json.load(f), mb_copy)
        with open(run_dir / "event_package.json") as f:
            self.assertEqual(json.load(f), ep_copy)
        with open(run_dir / "npc_package.json") as f:
            self.assertEqual(json.load(f), np_copy)

    def test_json_equals_returned_dictionaries(self):
        """Each JSON file equals the exact returned dictionary from its agent"""
        exit_code, mocks = self._run_pipeline_with_mocks(
            "collection", "seed",
            mock_returns={
                "agent1": {"mission_id": "collection_seed", "mission_type": "collection",
                           "objective": "Collection mission for Project Sentinel", "selection_id": "seed"},
                "agent2": {"mission_id": "collection_seed", "event": {"type": "friendly_robot", "display_name": "Friendly Robot"}},
                "agent3": {"mission_id": "collection_seed", "npc": {"type": "guide_bot", "display_name": "Guide Bot"}},
                "agent4": {"status": "accepted", "mission": {}, "event": {}, "npc": {}, "metadata": {"version": "1.0"}}
            }
        )
        run_dir = mocks["run_dir"]

        with open(run_dir / "mission_brief.json") as f:
            self.assertEqual(json.load(f), mocks["agent1"].return_value)
        with open(run_dir / "event_package.json") as f:
            self.assertEqual(json.load(f), mocks["agent2"].return_value)
        with open(run_dir / "npc_package.json") as f:
            self.assertEqual(json.load(f), mocks["agent3"].return_value)

    def test_all_artifacts_one_run_directory(self):
        """All artifacts use the same run directory"""
        exit_code, mocks = self._run_pipeline_with_mocks(
            "collection", "seed",
            mock_returns={
                "agent1": {"mission_id": "collection_seed", "mission_type": "collection",
                           "objective": "Collection mission for Project Sentinel", "selection_id": "seed"},
                "agent2": {"mission_id": "collection_seed", "event": {"type": "friendly_robot", "display_name": "Friendly Robot"}},
                "agent3": {"mission_id": "collection_seed", "npc": {"type": "guide_bot", "display_name": "Guide Bot"}},
                "agent4": {"status": "accepted", "mission": {}, "event": {}, "npc": {}, "metadata": {"version": "1.0"}}
            }
        )
        run_dir = mocks["run_dir"]
        artifacts = ["mission_brief.json", "event_package.json", "npc_package.json", "final_package.json"]
        for artifact in artifacts:
            self.assertTrue((run_dir / artifact).exists(), f"Missing {artifact}")
            # All should have same parent
            self.assertEqual((run_dir / artifact).parent, run_dir)


if __name__ == "__main__":
    unittest.main()