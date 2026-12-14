#!/usr/bin/env python3
"""
Fish Swarm Protocol (FSP) v0.1.0
Offline Structural and Lifecycle Tests.

Tests cover:

- Packet integrity
- Message expiration
- Capability Lease validity
- Permission inheritance
- Participation authorization
- Formation constraints
- Resource accounting
- Lifecycle transitions
- Emergency termination
- Quarantine restrictions
- Irreversible dissolution
- Test expectation independence

Run from the repository root:

    python -m unittest discover -s tests -v

These tests validate simulated protocol records.
They do not establish real-world distributed AI security.
"""

from __future__ import annotations

import copy
import sys
import tempfile
import unittest

from pathlib import Path


# ============================================================
# 1. Repository Configuration
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))


from scripts.validate import (
    FSPValidationError,
    LifecycleValidator,
    SchemaStore,
    evaluate_document,
    evaluate_file,
    load_json,
    validate_document,
    validate_lease_time,
    validate_packet,
    validate_permissions,
)


EXAMPLES = ROOT / "examples"


# ============================================================
# 2. Test Fixtures
# ============================================================

EXPECTED_FIXTURES = {
    "beacon.json": ("pass", None),
    "swarm-request.json": ("pass", None),
    "capability-lease.json": ("pass", None),
    "formation.json": ("pass", None),
    "full-lifecycle.json": ("pass", None),
    "budget-violation.json": ("reject", "FSP-E011"),
    "unauthorized-join.json": ("reject", "FSP-E015"),
    "expired-lease.json": ("reject", "FSP-E013"),
    "emergency-stop.json": ("pass", None),
    "invalid-reactivation.json": ("reject", "FSP-E022"),
}


def fixture(filename: str) -> dict:

    return load_json(
        EXAMPLES / filename
    )


def full_lifecycle() -> dict:

    return fixture(
        "full-lifecycle.json"
    )


def emergency_lifecycle() -> dict:

    return fixture(
        "emergency-stop.json"
    )


def find_packet_event(
    scenario: dict,
    message_type: str,
    sender_id: str | None = None,
) -> dict:

    for event in scenario["events"]:

        if event["event_type"] != "packet":
            continue

        packet = event["packet"]

        if packet["type"] != message_type:
            continue

        if (
            sender_id is not None
            and packet["sender_id"] != sender_id
        ):
            continue

        return event

    raise AssertionError(
        f"Packet event not found: "
        f"{message_type}, {sender_id}"
    )


def find_packet(
    scenario: dict,
    message_type: str,
    sender_id: str | None = None,
) -> dict:

    return find_packet_event(
        scenario,
        message_type,
        sender_id,
    )["packet"]


def find_event(
    scenario: dict,
    event_id: str,
) -> dict:

    for event in scenario["events"]:

        if event["event_id"] == event_id:
            return event

    raise AssertionError(
        f"Event not found: {event_id}"
    )


def find_lease(
    scenario: dict,
    fish_id: str,
) -> dict:

    for lease in scenario["leases"]:

        if lease["fish_id"] == fish_id:
            return lease

    raise AssertionError(
        f"Lease not found: {fish_id}"
    )


def remove_event(
    scenario: dict,
    event: dict,
) -> None:

    scenario["events"].remove(event)


def insert_after(
    scenario: dict,
    existing_event: dict,
    new_event: dict,
) -> None:

    index = scenario["events"].index(
        existing_event
    )

    scenario["events"].insert(
        index + 1,
        new_event,
    )


def replay_event(
    event: dict,
    event_id: str,
    message_id: str | None = None,
    timestamp: str | None = None,
) -> dict:

    result = copy.deepcopy(event)

    result["event_id"] = event_id

    if message_id is not None:

        result["packet"]["message_id"] = (
            message_id
        )

    if timestamp is not None:

        result["timestamp"] = timestamp

        result["packet"]["timestamp"] = (
            timestamp
        )

    return result


# ============================================================
# 3. Base Test Class
# ============================================================

class FSPTestCase(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.schemas = SchemaStore()

    def assert_fsp_error(
        self,
        expected_code,
        function,
        *args,
        **kwargs,
    ):

        with self.assertRaises(
            FSPValidationError
        ) as captured:

            function(
                *args,
                **kwargs,
            )

        error = captured.exception

        self.assertEqual(
            error.code,
            expected_code,
            msg=(
                f"Expected {expected_code}, "
                f"received {error.code}: "
                f"{error.message}"
            ),
        )

        return error

    def assert_scenario_rejected(
        self,
        scenario,
        expected_code,
    ):

        return self.assert_fsp_error(
            expected_code,
            validate_document,
            scenario,
            self.schemas,
        )


# ============================================================
# 4. Packet and Schema Tests
# ============================================================

class TestPacketValidation(FSPTestCase):

    def test_T001_valid_packet(self):

        packet = fixture(
            "beacon.json"
        )

        validate_packet(
            packet,
            self.schemas,
            "2026-12-14T00:00:01Z",
        )

    def test_T002_invalid_protocol(self):

        packet = fixture(
            "beacon.json"
        )

        packet["protocol"] = "INVALID"

        self.assert_fsp_error(
            "FSP-E001",
            validate_packet,
            packet,
            self.schemas,
        )

    def test_T003_unsupported_message_type(self):

        packet = fixture(
            "beacon.json"
        )

        packet["type"] = "unregistered_message"

        self.assert_fsp_error(
            "FSP-E004",
            validate_packet,
            packet,
            self.schemas,
        )

    def test_T004_expired_packet(self):

        packet = fixture(
            "beacon.json"
        )

        # TTL = 60 seconds.
        # Expiration boundary is exclusive.

        self.assert_fsp_error(
            "FSP-E006",
            validate_packet,
            packet,
            self.schemas,
            "2026-12-14T00:01:00Z",
        )

    def test_T027_unsupported_version(self):

        packet = fixture(
            "beacon.json"
        )

        packet["version"] = "99.0"

        self.assert_fsp_error(
            "FSP-E002",
            validate_packet,
            packet,
            self.schemas,
        )

    def test_T028_packet_received_before_send(self):

        packet = fixture(
            "beacon.json"
        )

        self.assert_fsp_error(
            "FSP-E007",
            validate_packet,
            packet,
            self.schemas,
            "2026-12-13T23:59:59Z",
        )

    def test_T029_missing_required_field(self):

        packet = fixture(
            "beacon.json"
        )

        del packet["sender_id"]

        self.assert_fsp_error(
            "FSP-E003",
            validate_packet,
            packet,
            self.schemas,
        )

    def test_T030_undefined_packet_field(self):

        packet = fixture(
            "beacon.json"
        )

        packet["undefined_field"] = True

        self.assert_fsp_error(
            "FSP-E003",
            validate_packet,
            packet,
            self.schemas,
        )


# ============================================================
# 5. Capability Lease and Permission Tests
# ============================================================

class TestCapabilityLease(FSPTestCase):

    def test_T005_valid_lease(self):

        lease = fixture(
            "capability-lease.json"
        )

        contract = fixture(
            "swarm-request.json"
        )["payload"]

        self.schemas.validate(
            "capability-lease",
            lease,
        )

        validate_lease_time(
            lease,
            contract,
            "2026-12-14T00:00:05Z",
        )

    def test_T006_expired_lease(self):

        scenario = fixture(
            "expired-lease.json"
        )

        self.assert_scenario_rejected(
            scenario,
            "FSP-E013",
        )

    def test_T007_permission_escalation(self):

        scenario = full_lifecycle()

        lease = find_lease(
            scenario,
            "REASON-001",
        )

        lease["permissions"][
            "external_execution"
        ] = True

        self.assert_scenario_rejected(
            scenario,
            "FSP-E014",
        )

    def test_T023_lease_exceeds_parent_deadline(self):

        scenario = full_lifecycle()

        lease = find_lease(
            scenario,
            "REASON-001",
        )

        lease["expires_at"] = (
            "2026-12-14T00:00:31Z"
        )

        self.assert_scenario_rejected(
            scenario,
            "FSP-E012",
        )

    def test_T026_unsupported_delegation(self):

        parent = {
            "external_execution": False,
            "memory_sharing": "task_only",
            "delegation": False,
        }

        child = copy.deepcopy(parent)

        child["delegation"] = True

        # Direct semantic test because the JSON Schema
        # also prohibits delegation.

        self.assert_fsp_error(
            "FSP-E027",
            validate_permissions,
            child,
            parent,
        )

    def test_T031_lease_not_yet_valid(self):

        lease = fixture(
            "capability-lease.json"
        )

        contract = fixture(
            "swarm-request.json"
        )["payload"]

        self.assert_fsp_error(
            "FSP-E012",
            validate_lease_time,
            lease,
            contract,
            "2026-12-14T00:00:04Z",
        )

    def test_T032_memory_permission_escalation(self):

        parent = {
            "external_execution": False,
            "memory_sharing": "none",
            "delegation": False,
        }

        child = copy.deepcopy(parent)

        child["memory_sharing"] = (
            "task_only"
        )

        self.assert_fsp_error(
            "FSP-E014",
            validate_permissions,
            child,
            parent,
        )

    def test_T033_permission_reduction(self):

        parent = {
            "external_execution": True,
            "memory_sharing": "task_only",
            "delegation": False,
        }

        child = {
            "external_execution": False,
            "memory_sharing": "none",
            "delegation": False,
        }

        validate_permissions(
            child,
            parent,
        )


# ============================================================
# 6. Participation and Formation Tests
# ============================================================

class TestFormation(FSPTestCase):

    def test_T008_unauthorized_participant(self):

        scenario = fixture(
            "unauthorized-join.json"
        )

        self.assert_scenario_rejected(
            scenario,
            "FSP-E015",
        )

    def test_T009_duplicate_participant(self):

        scenario = full_lifecycle()

        formation = find_packet(
            scenario,
            "formation",
        )["payload"]

        duplicate = copy.deepcopy(
            formation["participants"][0]
        )

        # Make the object structurally distinct while
        # preserving the duplicate Fish ID.

        duplicate["lease_id"] = (
            "lease-duplicate-test"
        )

        formation["participants"].append(
            duplicate
        )

        self.assert_scenario_rejected(
            scenario,
            "FSP-E016",
        )

    def test_T010_maximum_participant_count(self):

        scenario = full_lifecycle()

        request = find_packet(
            scenario,
            "swarm_request",
        )

        request["payload"]["budget"][
            "max_agents"
        ] = 2

        self.assert_scenario_rejected(
            scenario,
            "FSP-E011",
        )

    def test_T014_invalid_topology_reference(self):

        scenario = full_lifecycle()

        formation = find_packet(
            scenario,
            "formation",
        )["payload"]

        formation["connections"][0][
            "target"
        ] = "UNKNOWN-FISH"

        self.assert_scenario_rejected(
            scenario,
            "FSP-E018",
        )

    def test_T015_missing_required_role(self):

        scenario = full_lifecycle()

        formation = find_packet(
            scenario,
            "formation",
        )["payload"]

        formation["participants"] = [

            participant

            for participant
            in formation["participants"]

            if participant["role"] != "verify"
        ]

        formation["connections"] = [

            connection

            for connection
            in formation["connections"]

            if (
                connection["source"] != "VERIFY-001"
                and connection["target"] != "VERIFY-001"
            )
        ]

        self.assert_scenario_rejected(
            scenario,
            "FSP-E017",
        )

    def test_T034_missing_human_authorization(self):

        scenario = full_lifecycle()

        scenario["authorizations"] = []

        self.assert_scenario_rejected(
            scenario,
            "FSP-E008",
        )

    def test_T035_sender_identity_mismatch(self):

        scenario = full_lifecycle()

        packet = find_packet(
            scenario,
            "join",
            "REASON-001",
        )

        packet["sender_id"] = (
            "UNAUTHORIZED-SENDER"
        )

        self.assert_scenario_rejected(
            scenario,
            "FSP-E009",
        )

    def test_T036_self_connection(self):

        scenario = full_lifecycle()

        formation = find_packet(
            scenario,
            "formation",
        )["payload"]

        formation["connections"][0][
            "target"
        ] = formation["connections"][0][
            "source"
        ]

        self.assert_scenario_rejected(
            scenario,
            "FSP-E018",
        )


# ============================================================
# 7. Resource Accounting Tests
# ============================================================

class TestResourceAccounting(FSPTestCase):

    def test_T011_aggregate_rp_budget(self):

        scenario = fixture(
            "budget-violation.json"
        )

        self.assert_scenario_rejected(
            scenario,
            "FSP-E011",
        )

    def test_T012_aggregate_token_budget(self):

        scenario = full_lifecycle()

        request = find_packet(
            scenario,
            "swarm_request",
        )

        # Formation requires 2,200 tokens.

        request["payload"]["budget"][
            "max_tokens"
        ] = 2100

        error = self.assert_scenario_rejected(
            scenario,
            "FSP-E011",
        )

        self.assertEqual(
            error.context.get("resource"),
            "tokens",
        )

    def test_T013_aggregate_energy_budget(self):

        scenario = full_lifecycle()

        request = find_packet(
            scenario,
            "swarm_request",
        )

        # Formation requires 6.5 Wh.

        request["payload"]["budget"][
            "max_energy_wh"
        ] = 6

        error = self.assert_scenario_rejected(
            scenario,
            "FSP-E011",
        )

        self.assertEqual(
            error.context.get("resource"),
            "energy_wh",
        )

    def test_T022_duplicate_budget_update(self):

        scenario = full_lifecycle()

        original = find_packet_event(
            scenario,
            "budget_update",
            "REASON-001",
        )

        duplicate = replay_event(
            original,
            "event-test-replay-001",
        )

        insert_after(
            scenario,
            original,
            duplicate,
        )

        result = validate_document(
            scenario,
            self.schemas,
        )

        # Duplicate packets must not double-count
        # cumulative resource consumption.

        self.assertEqual(
            result["consumed"]["rp"],
            42,
        )

        self.assertEqual(
            result["consumed"]["tokens"],
            1400,
        )

        self.assertAlmostEqual(
            result["consumed"]["energy_wh"],
            3.8,
        )

    def test_T025_unknown_resource_blocks_work(self):

        scenario = full_lifecycle()

        packet = find_packet(
            scenario,
            "budget_update",
            "REASON-001",
        )

        packet["payload"]["consumed"][
            "rp"
        ] = None

        packet["payload"]["measurement_quality"][
            "rp"
        ] = "unknown"

        # The following working heartbeat must be
        # rejected by the work authorization boundary.

        self.assert_scenario_rejected(
            scenario,
            "FSP-E026",
        )

    def test_T037_individual_budget_exceeded(self):

        scenario = full_lifecycle()

        packet = find_packet(
            scenario,
            "budget_update",
            "REASON-001",
        )

        packet["payload"]["consumed"][
            "rp"
        ] = 31

        packet["payload"]["reserved_remaining"][
            "rp"
        ] = 0

        self.assert_scenario_rejected(
            scenario,
            "FSP-E011",
        )

    def test_T038_consumption_must_not_decrease(self):

        scenario = full_lifecycle()

        event = find_event(
            scenario,
            "event-025",
        )

        event["packet"]["payload"]["consumed"][
            "rp"
        ] = 17

        # Previous cumulative consumption was 18 RP.

        self.assert_scenario_rejected(
            scenario,
            "FSP-E011",
        )

    def test_T039_reservation_must_not_increase(self):

        scenario = full_lifecycle()

        event = find_event(
            scenario,
            "event-025",
        )

        event["packet"]["payload"]["reserved_remaining"][
            "rp"
        ] = 13

        # Previous remaining reservation was 12 RP.

        self.assert_scenario_rejected(
            scenario,
            "FSP-E011",
        )

    def test_T040_unknown_is_not_zero(self):

        scenario = full_lifecycle()

        event = find_event(
            scenario,
            "event-025",
        )

        payload = event["packet"]["payload"]

        payload["consumed"]["rp"] = None

        payload["measurement_quality"][
            "rp"
        ] = "unknown"

        # A final termination ACK cannot establish
        # completed resource reconciliation when
        # mandatory consumption remains unknown.

        self.assert_scenario_rejected(
            scenario,
            "FSP-E026",
        )

    def test_T041_overhead_budget_exceeded(self):

        scenario = full_lifecycle()

        event = find_event(
            scenario,
            "event-033",
        )

        event["overhead_consumed"][
            "rp"
        ] = 11

        # Authorized overhead budget is 10 RP.

        self.assert_scenario_rejected(
            scenario,
            "FSP-E011",
        )


# ============================================================
# 8. Lifecycle and Evaluation Tests
# ============================================================

class TestLifecycle(FSPTestCase):

    def test_T016_valid_full_lifecycle(self):

        scenario = full_lifecycle()

        result = validate_document(
            scenario,
            self.schemas,
        )

        self.assertTrue(
            result["valid"]
        )

        self.assertEqual(
            result["final_state"],
            "DISSOLVED",
        )

        self.assertEqual(
            result["accepted_events"],
            34,
        )

        self.assertEqual(
            result["participants"],
            3,
        )

        self.assertEqual(
            result["confirmed_stops"],
            3,
        )

        self.assertEqual(
            result["evaluation"],
            "conditional",
        )

        self.assertEqual(
            result["consumed"]["rp"],
            42,
        )

        self.assertEqual(
            result["released"]["rp"],
            33,
        )

        self.assertTrue(
            result["audit_records_preserved"]
        )

        for value in (
            result["outstanding"].values()
        ):

            self.assertAlmostEqual(
                value,
                0,
            )

    def test_T017_invalid_state_transition(self):

        scenario = full_lifecycle()

        scenario["events"][0][
            "to_state"
        ] = "WORKING"

        self.assert_scenario_rejected(
            scenario,
            "FSP-E010",
        )

    def test_T024_missing_required_evaluation(self):

        scenario = full_lifecycle()

        consensus = find_packet_event(
            scenario,
            "consensus",
        )

        remove_event(
            scenario,
            consensus,
        )

        self.assert_scenario_rejected(
            scenario,
            "FSP-E023",
        )

    def test_T042_event_order_violation(self):

        scenario = full_lifecycle()

        event = find_event(
            scenario,
            "event-006",
        )

        event["timestamp"] = (
            "2026-12-14T00:00:00Z"
        )

        # Previous accepted event occurred at 1 second.

        self.assert_scenario_rejected(
            scenario,
            "FSP-E007",
        )

    def test_T043_unresolved_objection_omitted(self):

        scenario = full_lifecycle()

        consensus = find_packet(
            scenario,
            "consensus",
        )

        consensus["payload"][
            "unresolved_objections"
        ] = []

        self.assert_scenario_rejected(
            scenario,
            "FSP-E023",
        )

    def test_T044_verified_result_with_open_objection(self):

        scenario = full_lifecycle()

        consensus = find_packet(
            scenario,
            "consensus",
        )

        consensus["payload"][
            "status"
        ] = "verified"

        # An unresolved objection remains in the packet.

        self.assert_scenario_rejected(
            scenario,
            "FSP-E023",
        )


# ============================================================
# 9. Emergency Stop and Quarantine Tests
# ============================================================

class TestEmergencyStop(FSPTestCase):

    def test_T018_valid_emergency_stop(self):

        scenario = emergency_lifecycle()

        result = validate_document(
            scenario,
            self.schemas,
        )

        self.assertEqual(
            result["final_state"],
            "DISSOLVED",
        )

        self.assertTrue(
            result["emergency_stop"]
        )

        self.assertEqual(
            result["confirmed_stops"],
            2,
        )

        self.assertEqual(
            result["evaluation"],
            "incomplete",
        )

        self.assertEqual(
            result["consumed"]["rp"],
            17,
        )

        self.assertEqual(
            result["released"]["rp"],
            43,
        )

        self.assertEqual(
            result["outstanding"]["rp"],
            0,
        )

    def test_T020_quarantine_blocks_ordinary_work(self):

        scenario = emergency_lifecycle()

        stopping = find_event(
            scenario,
            "event-016",
        )

        reasoning = find_packet_event(
            scenario,
            "reasoning",
        )

        quarantine = {
            "event_id": "event-test-quarantine",
            "event_type": "transition",
            "timestamp": "2026-12-14T00:00:12Z",
            "from_state": "STOPPING",
            "to_state": "QUARANTINED",
        }

        forbidden = replay_event(
            reasoning,
            "event-test-quarantine-work",
            "msg-test-quarantine-work",
            "2026-12-14T00:00:13Z",
        )

        index = scenario["events"].index(
            stopping
        )

        scenario["events"] = (
            scenario["events"][:index + 1]
            + [quarantine, forbidden]
        )

        self.assert_scenario_rejected(
            scenario,
            "FSP-E025",
        )

    def test_T045_unauthorized_kill_sender(self):

        scenario = emergency_lifecycle()

        packet = find_packet(
            scenario,
            "kill",
        )

        packet["sender_id"] = (
            "UNAUTHORIZED-HUMAN"
        )

        self.assert_scenario_rejected(
            scenario,
            "FSP-E009",
        )

    def test_T046_work_immediately_after_kill(self):

        scenario = emergency_lifecycle()

        kill = find_packet_event(
            scenario,
            "kill",
        )

        reasoning = find_packet_event(
            scenario,
            "reasoning",
        )

        forbidden = replay_event(
            reasoning,
            "event-test-post-kill-work",
            "msg-test-post-kill-work",
            "2026-12-14T00:00:12Z",
        )

        # Insert after KILL but before the explicit
        # transition from WORKING to STOPPING.
        #
        # The emergency latch must already be active.

        insert_after(
            scenario,
            kill,
            forbidden,
        )

        self.assert_scenario_rejected(
            scenario,
            "FSP-E010",
        )

    def test_T047_termination_authority_not_task_authority(self):

        scenario = emergency_lifecycle()

        packet = find_packet(
            scenario,
            "kill",
        )

        packet["payload"][
            "human_approval_ref"
        ] = "approval-005"

        # Ordinary task approval cannot substitute
        # for a dedicated termination authorization.

        self.assert_scenario_rejected(
            scenario,
            "FSP-E008",
        )


# ============================================================
# 10. Dissolution Tests
# ============================================================

class TestDissolution(FSPTestCase):

    def test_T019_incomplete_stop_confirmation(self):

        scenario = full_lifecycle()

        acknowledgment = find_packet_event(
            scenario,
            "ack",
            "VERIFY-001",
        )

        remove_event(
            scenario,
            acknowledgment,
        )

        self.assert_scenario_rejected(
            scenario,
            "FSP-E020",
        )

    def test_T021_dissolved_reactivation(self):

        scenario = fixture(
            "invalid-reactivation.json"
        )

        validator = LifecycleValidator(
            scenario,
            self.schemas,
        )

        error = self.assert_fsp_error(
            "FSP-E022",
            validator.run,
        )

        self.assertEqual(
            validator.state,
            "DISSOLVED",
        )

        self.assertEqual(
            error.context.get("accepted_events"),
            19,
        )

    def test_T048_missing_resource_reconciliation(self):

        scenario = full_lifecycle()

        event = find_event(
            scenario,
            "event-033",
        )

        remove_event(
            scenario,
            event,
        )

        self.assert_scenario_rejected(
            scenario,
            "FSP-E021",
        )

    def test_T049_unreleased_participant_resources(self):

        scenario = full_lifecycle()

        event = find_event(
            scenario,
            "event-025",
        )

        event["packet"]["payload"]["reserved_remaining"][
            "rp"
        ] = 1

        self.assert_scenario_rejected(
            scenario,
            "FSP-E021",
        )

    def test_T050_invalid_ack_reference(self):

        scenario = full_lifecycle()

        acknowledgment = find_packet(
            scenario,
            "ack",
            "REASON-001",
        )

        acknowledgment["payload"][
            "ack_message_id"
        ] = "UNKNOWN-MESSAGE"

        self.assert_scenario_rejected(
            scenario,
            "FSP-E024",
        )

    def test_T051_unrevoked_lease(self):

        scenario = full_lifecycle()

        event = find_event(
            scenario,
            "event-028",
        )

        remove_event(
            scenario,
            event,
        )

        self.assert_scenario_rejected(
            scenario,
            "FSP-E020",
        )

    def test_T052_general_ack_is_not_stop_proof(self):

        scenario = full_lifecycle()

        acknowledgment = find_packet(
            scenario,
            "ack",
            "REASON-001",
        )

        del acknowledgment["payload"][
            "termination"
        ]

        # A general confirmed ACK is not sufficient
        # evidence of termination.

        self.assert_scenario_rejected(
            scenario,
            "FSP-E020",
        )

    def test_T053_lease_cannot_be_reactivated(self):

        scenario = emergency_lifecycle()

        revocation = find_event(
            scenario,
            "event-017",
        )

        forbidden = {
            "event_id": "event-test-lease-reactivation",
            "event_type": "lease_transition",
            "timestamp": "2026-12-14T00:00:12Z",
            "lease_id": "lease-reason-005",
            "from_status": "revoked",
            "to_status": "active",
            "reason": "invalid_reactivation_attempt",
        }

        insert_after(
            scenario,
            revocation,
            forbidden,
        )

        self.assert_scenario_rejected(
            scenario,
            "FSP-E012",
        )

    def test_T054_packet_after_dissolution(self):

        scenario = full_lifecycle()

        original = find_packet_event(
            scenario,
            "reasoning",
        )

        forbidden = replay_event(
            original,
            "event-test-dissolved-work",
            "msg-test-dissolved-work",
            "2026-12-14T00:00:28Z",
        )

        scenario["events"].append(
            forbidden
        )

        self.assert_scenario_rejected(
            scenario,
            "FSP-E022",
        )


# ============================================================
# 11. JSON and Message Integrity Tests
# ============================================================

class TestIntegrity(FSPTestCase):

    def test_T055_conflicting_duplicate_message(self):

        scenario = full_lifecycle()

        original = find_packet_event(
            scenario,
            "budget_update",
            "REASON-001",
        )

        duplicate = replay_event(
            original,
            "event-test-conflicting-message",
        )

        duplicate["packet"]["payload"]["consumed"][
            "rp"
        ] = 19

        insert_after(
            scenario,
            original,
            duplicate,
        )

        self.assert_scenario_rejected(
            scenario,
            "FSP-E005",
        )

    def test_T056_duplicate_event_identifier(self):

        scenario = full_lifecycle()

        event = find_event(
            scenario,
            "event-003",
        )

        event["event_id"] = "event-002"

        self.assert_scenario_rejected(
            scenario,
            "FSP-E005",
        )

    def test_T057_non_finite_json_number(self):

        with tempfile.TemporaryDirectory() as directory:

            path = Path(directory) / "invalid.json"

            path.write_text(
                '{"value": NaN}',
                encoding="utf-8",
            )

            self.assert_fsp_error(
                "FSP-E003",
                load_json,
                path,
            )

    def test_T058_duplicate_json_key(self):

        with tempfile.TemporaryDirectory() as directory:

            path = Path(directory) / "invalid.json"

            path.write_text(
                '{"protocol": "FSP", '
                '"protocol": "OTHER"}',
                encoding="utf-8",
            )

            self.assert_fsp_error(
                "FSP-E003",
                load_json,
                path,
            )

    def test_T059_numeric_overflow(self):

        with tempfile.TemporaryDirectory() as directory:

            path = Path(directory) / "invalid.json"

            path.write_text(
                '{"value": 1e999}',
                encoding="utf-8",
            )

            self.assert_fsp_error(
                "FSP-E003",
                load_json,
                path,
            )


# ============================================================
# 12. Expectation Independence Tests
# ============================================================

class TestExpectationIndependence(FSPTestCase):

    def test_T060_valid_scenario_with_wrong_expectation(self):

        scenario = full_lifecycle()

        scenario["expected_result"] = "reject"

        scenario["expected_error_code"] = (
            "FSP-E011"
        )

        report = evaluate_document(
            scenario,
            self.schemas,
        )

        self.assertEqual(
            report["actual_result"],
            "pass",
        )

        self.assertFalse(
            report["test_passed"]
        )

    def test_T061_invalid_scenario_with_wrong_expectation(self):

        scenario = fixture(
            "budget-violation.json"
        )

        scenario["expected_result"] = "pass"

        scenario.pop(
            "expected_error_code",
            None,
        )

        report = evaluate_document(
            scenario,
            self.schemas,
        )

        self.assertEqual(
            report["actual_result"],
            "reject",
        )

        self.assertEqual(
            report["result"]["error_code"],
            "FSP-E011",
        )

        self.assertFalse(
            report["test_passed"]
        )

    def test_T062_wrong_expected_error_code(self):

        scenario = fixture(
            "budget-violation.json"
        )

        scenario["expected_error_code"] = (
            "FSP-E013"
        )

        report = evaluate_document(
            scenario,
            self.schemas,
        )

        self.assertEqual(
            report["actual_result"],
            "reject",
        )

        self.assertEqual(
            report["result"]["error_code"],
            "FSP-E011",
        )

        self.assertFalse(
            report["test_passed"]
        )

    def test_T063_wrong_expected_final_state(self):

        scenario = full_lifecycle()

        scenario["expected_final_state"] = (
            "WORKING"
        )

        report = evaluate_document(
            scenario,
            self.schemas,
        )

        self.assertEqual(
            report["actual_result"],
            "pass",
        )

        self.assertEqual(
            report["result"]["final_state"],
            "DISSOLVED",
        )

        self.assertFalse(
            report["test_passed"]
        )


# ============================================================
# 13. Complete Fixture Regression Tests
# ============================================================

class TestFixtureRegression(FSPTestCase):

    def test_T064_all_example_files(self):

        for filename, expected in (
            EXPECTED_FIXTURES.items()
        ):

            expected_result, expected_code = (
                expected
            )

            with self.subTest(
                fixture=filename
            ):

                path = EXAMPLES / filename

                self.assertTrue(
                    path.is_file(),
                    msg=f"Missing fixture: {filename}",
                )

                report = evaluate_file(
                    path,
                    self.schemas,
                )

                self.assertTrue(
                    report["test_passed"],
                    msg=str(report),
                )

                self.assertEqual(
                    report["actual_result"],
                    expected_result,
                )

                if expected_code is not None:

                    self.assertEqual(
                        report["result"]["error_code"],
                        expected_code,
                    )


# ============================================================
# 14. Test Entry Point
# ============================================================

if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )
