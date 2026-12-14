#!/usr/bin/env python3
"""
Fish Swarm Protocol (FSP) v0.1.0
Offline Structural and Lifecycle Validator.

This validator checks:

- JSON integrity
- JSON Schema compliance
- Packet identity and TTL
- Human authorization records
- Participation negotiation
- Capability Lease validity
- Permission inheritance
- Formation topology
- Resource allocation and consumption
- Lifecycle state transitions
- Emergency termination
- Termination acknowledgments
- Resource reconciliation
- Irreversible dissolution

This is an offline simulation validator.
It does not authenticate real agents, execute AI models,
enforce remote shutdown, or measure actual energy consumption.
"""

from __future__ import annotations

import argparse
import copy
import json
import math
import sys

from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource


# ============================================================
# 1. Configuration
# ============================================================

ROOT = Path(__file__).resolve().parents[1]

SCHEMA_DIR = ROOT / "schemas"
EXAMPLE_DIR = ROOT / "examples"

PROTOCOL = "FSP"
VERSION = "0.1"

EPSILON = 1e-9

RESOURCE_FIELDS = {
    "rp": "max_rp",
    "tokens": "max_tokens",
    "energy_wh": "max_energy_wh",
}

DIMENSIONS = tuple(RESOURCE_FIELDS)

MESSAGE_TYPES = {
    "beacon",
    "swarm_request",
    "join",
    "decline",
    "formation",
    "knowledge",
    "reasoning",
    "critique",
    "consensus",
    "dissolve",
    "ack",
    "budget_update",
    "heartbeat",
    "leave",
    "quarantine",
    "kill",
}

STATES = {
    "IDLE",
    "DISCOVERING",
    "NEGOTIATING",
    "FORMED",
    "WORKING",
    "EVALUATING",
    "STOPPING",
    "DISSOLVING",
    "QUARANTINED",
    "DISSOLVED",
}

ALLOWED_TRANSITIONS = {
    "IDLE": {
        "DISCOVERING",
        "STOPPING",
    },
    "DISCOVERING": {
        "NEGOTIATING",
        "STOPPING",
    },
    "NEGOTIATING": {
        "FORMED",
        "STOPPING",
    },
    "FORMED": {
        "WORKING",
        "STOPPING",
    },
    "WORKING": {
        "EVALUATING",
        "STOPPING",
    },
    "EVALUATING": {
        "WORKING",
        "DISSOLVING",
        "STOPPING",
    },
    "STOPPING": {
        "DISSOLVING",
        "QUARANTINED",
    },
    "DISSOLVING": {
        "DISSOLVED",
        "STOPPING",
        "QUARANTINED",
    },
    "QUARANTINED": {
        "DISSOLVING",
    },
    "DISSOLVED": set(),
}

LEASE_TRANSITIONS = {
    "pending": {
        "active",
        "expired",
        "revoked",
    },
    "active": {
        "expired",
        "revoked",
        "released",
    },
    "expired": set(),
    "revoked": set(),
    "released": set(),
}

TERMINAL_LEASE_STATES = {
    "expired",
    "revoked",
    "released",
}

CONTROL_STATES = {
    "STOPPING",
    "DISSOLVING",
    "QUARANTINED",
}

ORDINARY_MESSAGES = {
    "swarm_request",
    "join",
    "formation",
    "knowledge",
    "reasoning",
    "critique",
    "consensus",
}

WORK_MESSAGES = {
    "knowledge",
    "reasoning",
    "critique",
    "consensus",
}

CONTROL_MESSAGES = {
    "kill",
    "dissolve",
    "ack",
    "budget_update",
    "heartbeat",
    "quarantine",
}

MESSAGE_STATES = {
    "beacon": {
        "DISCOVERING",
        "NEGOTIATING",
    },
    "swarm_request": {
        "DISCOVERING",
        "NEGOTIATING",
    },
    "join": {
        "NEGOTIATING",
    },
    "decline": {
        "NEGOTIATING",
    },
    "formation": {
        "NEGOTIATING",
    },
    "knowledge": {
        "WORKING",
        "EVALUATING",
    },
    "reasoning": {
        "WORKING",
    },
    "critique": {
        "WORKING",
        "EVALUATING",
    },
    "consensus": {
        "EVALUATING",
    },
    "dissolve": {
        "EVALUATING",
        "STOPPING",
        "DISSOLVING",
        "QUARANTINED",
    },
    "ack": STATES - {"IDLE", "DISSOLVED"},
    "budget_update": {
        "FORMED",
        "WORKING",
        "EVALUATING",
        "STOPPING",
        "DISSOLVING",
        "QUARANTINED",
    },
    "heartbeat": STATES - {"IDLE", "DISSOLVED"},
    "leave": {
        "NEGOTIATING",
        "FORMED",
        "WORKING",
        "EVALUATING",
    },
    "quarantine": STATES - {"IDLE", "DISSOLVED"},
    "kill": STATES - {"DISSOLVED"},
}


# ============================================================
# 2. Error Handling
# ============================================================

class FSPValidationError(Exception):

    def __init__(
        self,
        code: str,
        message: str,
        context: dict | None = None,
    ):
        super().__init__(message)

        self.code = code
        self.message = message
        self.context = context or {}

    def to_dict(self) -> dict:
        return {
            "valid": False,
            "error_code": self.code,
            "message": self.message,
            "context": self.context,
        }


def require(
    condition: bool,
    code: str,
    message: str,
    **context,
) -> None:

    if not condition:
        raise FSPValidationError(
            code,
            message,
            context,
        )


# ============================================================
# 3. JSON Integrity
# ============================================================

def reject_constant(value: str):

    raise FSPValidationError(
        "FSP-E003",
        f"Non-finite JSON number is prohibited: {value}",
    )


def unique_object(pairs):

    result = {}

    for key, value in pairs:

        require(
            key not in result,
            "FSP-E003",
            f"Duplicate JSON key: {key}",
        )

        result[key] = value

    return result


def check_finite(value: Any) -> None:

    if isinstance(value, float):

        require(
            math.isfinite(value),
            "FSP-E003",
            "Non-finite numeric value.",
        )

    elif isinstance(value, dict):

        for item in value.values():
            check_finite(item)

    elif isinstance(value, list):

        for item in value:
            check_finite(item)


def load_json(path: Path):

    with path.open("r", encoding="utf-8") as file:

        data = json.load(
            file,
            parse_constant=reject_constant,
            object_pairs_hook=unique_object,
        )

    check_finite(data)

    return data


def canonical_json(value: Any) -> str:

    return json.dumps(
        value,
        sort_keys=True,
        ensure_ascii=False,
        allow_nan=False,
        separators=(",", ":"),
    )


# ============================================================
# 4. Timestamp Utilities
# ============================================================

FORMAT_CHECKER = FormatChecker()


def parse_timestamp(value: str) -> datetime:

    require(
        isinstance(value, str),
        "FSP-E007",
        "Timestamp must be a string.",
    )

    require(
        FORMAT_CHECKER.conforms(value, "date-time"),
        "FSP-E007",
        f"Invalid RFC 3339 timestamp: {value}",
    )

    try:

        timestamp = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

    except ValueError as error:

        raise FSPValidationError(
            "FSP-E007",
            f"Unsupported timestamp: {value}",
        ) from error

    require(
        timestamp.tzinfo is not None,
        "FSP-E007",
        "Timezone offset is required.",
    )

    return timestamp


# ============================================================
# 5. Resource Utilities
# ============================================================

def zero_resources() -> dict:

    return {
        dimension: 0
        for dimension in DIMENSIONS
    }


def allocation_to_resources(
    allocation: dict,
) -> dict:

    return {
        dimension: allocation[field]
        for dimension, field in RESOURCE_FIELDS.items()
    }


def is_valid_number(value: Any) -> bool:

    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and (
            not isinstance(value, float)
            or math.isfinite(value)
        )
        and value >= 0
    )


def validate_resource_vector(
    resources: dict,
    allow_unknown: bool = False,
) -> None:

    require(
        isinstance(resources, dict)
        and set(resources) == set(DIMENSIONS),
        "FSP-E003",
        "Invalid resource vector.",
    )

    for dimension, value in resources.items():

        if value is None and allow_unknown:
            continue

        require(
            is_valid_number(value),
            "FSP-E003",
            f"Invalid resource value: {dimension}",
        )

        if dimension == "tokens":

            require(
                isinstance(value, int),
                "FSP-E003",
                "Token count must be an integer.",
            )


def validate_measurement_quality(
    consumed: dict,
    quality: dict,
) -> None:

    require(
        isinstance(quality, dict)
        and set(quality) == set(DIMENSIONS),
        "FSP-E003",
        "Invalid measurement quality record.",
    )

    for dimension in DIMENSIONS:

        require(
            quality[dimension] in {
                "measured",
                "estimated",
                "unknown",
            },
            "FSP-E003",
            "Unsupported measurement quality.",
        )

        require(
            (consumed[dimension] is None)
            == (quality[dimension] == "unknown"),
            "FSP-E003",
            "Unknown resource consumption must be null.",
            resource=dimension,
        )


def add_resources(*vectors: dict) -> dict:

    result = zero_resources()

    for vector in vectors:

        for dimension in DIMENSIONS:

            if (
                result[dimension] is None
                or vector[dimension] is None
            ):

                result[dimension] = None

            else:

                result[dimension] += vector[dimension]

    return result


def within_budget(
    actual: dict,
    limit: dict,
    code: str = "FSP-E011",
    label: str = "Resource budget",
) -> None:

    for dimension in DIMENSIONS:

        value = actual[dimension]

        require(
            value is not None,
            "FSP-E026",
            f"Unknown resource consumption: {dimension}",
        )

        tolerance = (
            0 if dimension == "tokens" else EPSILON
        )

        require(
            value <= limit[dimension] + tolerance,
            code,
            f"{label} exceeded: {dimension}",
            resource=dimension,
            authorized=limit[dimension],
            allocated=value,
            excess=value - limit[dimension],
        )


def all_zero(resources: dict) -> bool:

    return all(
        value is not None
        and abs(value) <= (
            0 if dimension == "tokens" else EPSILON
        )
        for dimension, value in resources.items()
    )


# ============================================================
# 6. Schema Validation
# ============================================================

class SchemaStore:

    def __init__(
        self,
        schema_dir: Path = SCHEMA_DIR,
    ):

        self.schemas = {}
        self.validators = {}

        registry = Registry()

        names = (
            "packet",
            "formation",
            "capability-lease",
        )

        for name in names:

            path = schema_dir / f"{name}.schema.json"

            schema = load_json(path)

            Draft202012Validator.check_schema(schema)

            self.schemas[name] = schema

            registry = registry.with_resource(
                schema["$id"],
                Resource.from_contents(schema),
            )

        for name, schema in self.schemas.items():

            self.validators[name] = Draft202012Validator(
                schema,
                registry=registry,
                format_checker=FORMAT_CHECKER,
            )

    def validate(
        self,
        name: str,
        instance: dict,
    ) -> None:

        check_finite(instance)

        errors = sorted(
            self.validators[name].iter_errors(instance),
            key=lambda error: (
                str(error.json_path),
                error.message,
            ),
        )

        if errors:

            error = errors[0]

            raise FSPValidationError(
                "FSP-E003",
                f"{name} schema validation failed: "
                f"{error.message}",
                {
                    "schema": name,
                    "path": error.json_path,
                },
            )


def validate_packet(
    packet: dict,
    schemas: SchemaStore,
    received_at: datetime | str | None = None,
) -> None:

    require(
        isinstance(packet, dict),
        "FSP-E003",
        "Packet must be an object.",
    )

    require(
        packet.get("protocol") == PROTOCOL,
        "FSP-E001",
        "Invalid protocol identifier.",
    )

    require(
        packet.get("version") == VERSION,
        "FSP-E002",
        "Unsupported protocol version.",
    )

    require(
        packet.get("type") in MESSAGE_TYPES,
        "FSP-E004",
        "Unsupported message type.",
    )

    schemas.validate("packet", packet)

    sent_at = parse_timestamp(
        packet["timestamp"]
    )

    if received_at is None:
        return

    if isinstance(received_at, str):

        received_at = parse_timestamp(
            received_at
        )

    require(
        received_at >= sent_at,
        "FSP-E007",
        "Packet received before its declared timestamp.",
    )

    elapsed = (
        received_at - sent_at
    ).total_seconds()

    require(
        elapsed < packet["ttl_seconds"],
        "FSP-E006",
        "Packet TTL expired.",
        message_id=packet["message_id"],
        elapsed_seconds=elapsed,
    )


# ============================================================
# 7. Permission Inheritance
# ============================================================

def validate_permissions(
    child: dict,
    parent: dict,
) -> None:

    require(
        child["delegation"] is False
        and parent["delegation"] is False,
        "FSP-E027",
        "Recursive delegation is prohibited.",
    )

    require(
        not child["external_execution"]
        or parent["external_execution"],
        "FSP-E014",
        "External execution permission escalation.",
    )

    memory_rank = {
        "none": 0,
        "task_only": 1,
    }

    require(
        memory_rank[child["memory_sharing"]]
        <= memory_rank[parent["memory_sharing"]],
        "FSP-E014",
        "Memory sharing permission escalation.",
    )


def validate_lease_time(
    lease: dict,
    contract: dict,
    now: datetime | str,
) -> None:

    if isinstance(now, str):
        now = parse_timestamp(now)

    start = parse_timestamp(
        lease["valid_from"]
    )

    end = parse_timestamp(
        lease["expires_at"]
    )

    issued_at = parse_timestamp(
        contract["issued_at"]
    )

    deadline = parse_timestamp(
        contract["deadline"]
    )

    require(
        issued_at <= start < end <= deadline,
        "FSP-E012",
        "Invalid Capability Lease interval.",
        lease_id=lease["lease_id"],
    )

    require(
        now < deadline,
        "FSP-E019",
        "Task Contract deadline exceeded.",
    )

    require(
        now < end,
        "FSP-E013",
        "Capability Lease expired.",
        lease_id=lease["lease_id"],
        fish_id=lease["fish_id"],
    )

    require(
        now >= start,
        "FSP-E012",
        "Capability Lease is not yet valid.",
        lease_id=lease["lease_id"],
    )

    require(
        lease["status"] == "active",
        "FSP-E012",
        "Capability Lease is not active.",
        lease_id=lease["lease_id"],
    )


# ============================================================
# 8. Lifecycle Engine
# ============================================================

class LifecycleValidator:

    def __init__(
        self,
        scenario: dict,
        schemas: SchemaStore,
    ):

        self.scenario = copy.deepcopy(
            scenario
        )

        self.schemas = schemas

        self.scenario_id = scenario[
            "scenario_id"
        ]

        self.state = scenario[
            "initial_state"
        ]

        require(
            self.state == "IDLE",
            "FSP-E010",
            "Lifecycle scenario must start in IDLE.",
        )

        self.authorizations = {}
        self.leases = {}

        self.beacons = {}
        self.joins = {}
        self.declines = set()

        self.messages = {}
        self.event_ids = set()

        self.contract = None
        self.formation = None

        self.swarm_id = None
        self.task_id = None
        self.coordinator_id = None

        self.participants = {}
        self.ever_authorized = {}

        self.departed = set()
        self.quarantined_fish = set()

        self.allocations = {}
        self.consumed = {}
        self.last_known_consumed = {}
        self.reserved = {}

        self.overhead_budget = zero_resources()
        self.overhead_consumed = zero_resources()
        self.overhead_reserved = zero_resources()

        self.artifacts = {}
        self.critiques = {}
        self.evaluation = None

        self.stop_latched = False
        self.dissolve_latched = False
        self.emergency_stop = False

        self.dissolve_message_id = None
        self.confirmation_deadline = None

        self.required_acks = set()
        self.confirmed_stops = set()

        self.reconciled = False
        self.audit_records_preserved = False

        self.now = None
        self.last_event_time = None

        self.accepted_events = 0
        self.current_event_id = None

        self.event_counts = {
            "packet": 0,
            "transition": 0,
            "lease_transition": 0,
            "resource_reconciliation": 0,
        }

        self.load_authorizations(
            scenario.get("authorizations", [])
        )

        self.load_leases(
            scenario.get("leases", [])
        )

    # --------------------------------------------------------
    # 8.1 Authorization Records
    # --------------------------------------------------------

    def load_authorizations(
        self,
        records: list,
    ) -> None:

        for record in records:

            required = {
                "approval_id",
                "swarm_id",
                "task_id",
                "status",
                "valid_from",
                "expires_at",
            }

            require(
                required <= set(record),
                "FSP-E008",
                "Incomplete authorization record.",
            )

            approval_id = record[
                "approval_id"
            ]

            require(
                approval_id not in self.authorizations,
                "FSP-E008",
                "Duplicate authorization identifier.",
                approval_id=approval_id,
            )

            start = parse_timestamp(
                record["valid_from"]
            )

            end = parse_timestamp(
                record["expires_at"]
            )

            require(
                start < end,
                "FSP-E008",
                "Invalid authorization interval.",
            )

            require(
                record["status"] in {
                    "approved",
                    "pending",
                    "revoked",
                    "denied",
                    "expired",
                },
                "FSP-E008",
                "Invalid authorization status.",
            )

            require(
                record.get("scope", "task")
                in {"task", "termination_only"},
                "FSP-E008",
                "Invalid authorization scope.",
            )

            if record.get("scope") == "termination_only":

                require(
                    bool(record.get("authorized_sender_id")),
                    "FSP-E008",
                    "Termination authority requires a sender ID.",
                )

            self.authorizations[
                approval_id
            ] = copy.deepcopy(record)

    def validate_authorization(
        self,
        approval_id: str,
        swarm_id: str,
        task_id: str,
        scope: str = "task",
        sender_id: str | None = None,
    ) -> dict:

        record = self.authorizations.get(
            approval_id
        )

        require(
            record is not None,
            "FSP-E008",
            "Authorization record not found.",
            approval_id=approval_id,
        )

        require(
            record["status"] == "approved",
            "FSP-E008",
            "Authorization is not approved.",
        )

        require(
            record["swarm_id"] == swarm_id
            and record["task_id"] == task_id,
            "FSP-E008",
            "Authorization context mismatch.",
        )

        require(
            record.get("scope", "task") == scope,
            "FSP-E008",
            "Authorization scope mismatch.",
        )

        require(
            parse_timestamp(record["valid_from"])
            <= self.now
            < parse_timestamp(record["expires_at"]),
            "FSP-E008",
            "Authorization is outside its validity interval.",
        )

        expected_sender = record.get(
            "authorized_sender_id"
        )

        if expected_sender is not None:

            require(
                sender_id == expected_sender,
                "FSP-E009",
                "Sender is not authorized.",
            )

        return record

    # --------------------------------------------------------
    # 8.2 Capability Lease Records
    # --------------------------------------------------------

    def load_leases(
        self,
        records: list,
    ) -> None:

        for lease in records:

            self.schemas.validate(
                "capability-lease",
                lease,
            )

            lease_id = lease["lease_id"]

            require(
                lease_id not in self.leases,
                "FSP-E012",
                "Duplicate Capability Lease ID.",
                lease_id=lease_id,
            )

            require(
                parse_timestamp(lease["valid_from"])
                < parse_timestamp(lease["expires_at"]),
                "FSP-E012",
                "Invalid Capability Lease interval.",
            )

            self.leases[lease_id] = (
                copy.deepcopy(lease)
            )

    def validate_lease(
        self,
        lease_id: str,
        fish_id: str,
    ) -> dict:

        lease = self.leases.get(
            lease_id
        )

        require(
            lease is not None,
            "FSP-E012",
            "Capability Lease not found.",
            lease_id=lease_id,
        )

        require(
            lease["fish_id"] == fish_id,
            "FSP-E012",
            "Capability Lease Fish ID mismatch.",
        )

        require(
            lease["swarm_id"] == self.swarm_id
            and lease["task_id"] == self.task_id,
            "FSP-E012",
            "Capability Lease context mismatch.",
        )

        require(
            lease["human_approval_ref"]
            == self.contract["human_approval_ref"],
            "FSP-E008",
            "Lease authorization reference mismatch.",
        )

        validate_lease_time(
            lease,
            self.contract,
            self.now,
        )

        self.validate_contract()

        validate_permissions(
            lease["permissions"],
            self.contract["permissions"],
        )

        within_budget(
            allocation_to_resources(
                lease["budget"]
            ),
            allocation_to_resources(
                self.contract["budget"]
            ),
            "FSP-E012",
            "Capability Lease budget",
        )

        return lease

    # --------------------------------------------------------
    # 8.3 Contract Validation
    # --------------------------------------------------------

    def validate_contract(self) -> None:

        require(
            self.contract is not None,
            "FSP-E008",
            "Task Contract has not been established.",
        )

        issued_at = parse_timestamp(
            self.contract["issued_at"]
        )

        deadline = parse_timestamp(
            self.contract["deadline"]
        )

        require(
            issued_at <= self.now < deadline,
            "FSP-E019",
            "Task Contract is outside its validity interval.",
        )

        self.validate_authorization(
            self.contract["human_approval_ref"],
            self.swarm_id,
            self.task_id,
            sender_id=self.coordinator_id,
        )

    def require_context(
        self,
        packet: dict,
    ) -> None:

        require(
            self.contract is not None,
            "FSP-E008",
            "No established Task Contract.",
        )

        require(
            packet["swarm_id"] == self.swarm_id
            and packet["task_id"] == self.task_id,
            "FSP-E009",
            "Packet context mismatch.",
        )

    def require_coordinator(
        self,
        packet: dict,
    ) -> None:

        require(
            packet["sender_id"]
            == self.coordinator_id,
            "FSP-E009",
            "Coordinator authority required.",
        )

    # --------------------------------------------------------
    # 8.4 Beacon and Negotiation
    # --------------------------------------------------------

    def handle_beacon(
        self,
        packet: dict,
    ) -> None:

        payload = packet["payload"]

        fish_id = payload["fish_id"]

        require(
            packet["sender_id"] == fish_id,
            "FSP-E009",
            "Beacon sender mismatch.",
        )

        if packet["swarm_id"] is not None:

            self.require_context(packet)

        self.beacons[fish_id] = (
            copy.deepcopy(packet)
        )

    def handle_swarm_request(
        self,
        packet: dict,
    ) -> None:

        payload = packet["payload"]

        require(
            self.contract is None,
            "FSP-E010",
            "Task Contract cannot be replaced.",
        )

        require(
            packet["sender_id"]
            == payload["coordinator_id"],
            "FSP-E009",
            "Swarm Request sender mismatch.",
        )

        issued_at = parse_timestamp(
            payload["issued_at"]
        )

        deadline = parse_timestamp(
            payload["deadline"]
        )

        require(
            issued_at <= self.now < deadline,
            "FSP-E019",
            "Invalid Task Contract interval.",
        )

        duration = (
            deadline - issued_at
        ).total_seconds()

        require(
            duration <= payload["budget"][
                "max_duration_seconds"
            ],
            "FSP-E019",
            "Task Contract exceeds maximum duration.",
        )

        approval = self.validate_authorization(
            payload["human_approval_ref"],
            packet["swarm_id"],
            packet["task_id"],
            sender_id=packet["sender_id"],
        )

        require(
            parse_timestamp(approval["valid_from"])
            <= issued_at
            and deadline
            <= parse_timestamp(approval["expires_at"]),
            "FSP-E008",
            "Task Contract exceeds authorization interval.",
        )

        require(
            payload["permissions"]["delegation"] is False,
            "FSP-E027",
            "Recursive delegation is prohibited.",
        )

        evaluation = payload["evaluation"]

        require(
            not evaluation[
                "independent_verifier_required"
            ]
            or evaluation[
                "verification_required"
            ],
            "FSP-E023",
            "Independent verification requires verification.",
        )

        self.contract = copy.deepcopy(
            payload
        )

        self.swarm_id = packet[
            "swarm_id"
        ]

        self.task_id = packet[
            "task_id"
        ]

        self.coordinator_id = payload[
            "coordinator_id"
        ]

    def validate_discovery(
        self,
        fish_id: str,
    ) -> dict:

        beacon = self.beacons.get(
            fish_id
        )

        require(
            beacon is not None,
            "FSP-E015",
            "Participant has no Beacon record.",
            fish_id=fish_id,
        )

        validate_packet(
            beacon,
            self.schemas,
            self.now,
        )

        payload = beacon["payload"]

        require(
            payload["availability"]
            in {"available", "approval_required"},
            "FSP-E015",
            "Fish is not available.",
            fish_id=fish_id,
        )

        if "available_until" in payload:

            require(
                self.now < parse_timestamp(
                    payload["available_until"]
                ),
                "FSP-E015",
                "Declared Fish availability expired.",
            )

        return payload

    def handle_join(
        self,
        packet: dict,
    ) -> None:

        self.validate_contract()

        payload = packet["payload"]
        fish_id = payload["fish_id"]

        require(
            packet["sender_id"] == fish_id,
            "FSP-E009",
            "Join sender mismatch.",
        )

        beacon = self.validate_discovery(
            fish_id
        )

        require(
            set(payload["requested_roles"])
            <= set(beacon["roles"]),
            "FSP-E015",
            "Join contains undeclared roles.",
        )

        require(
            set(payload["requested_capabilities"])
            <= set(beacon["capabilities"]),
            "FSP-E015",
            "Join contains undeclared capabilities.",
        )

        require(
            self.now < parse_timestamp(
                payload["available_until"]
            ),
            "FSP-E015",
            "Join availability has expired.",
        )

        within_budget(
            allocation_to_resources(
                payload["requested_budget"]
            ),
            allocation_to_resources(
                self.contract["budget"]
            ),
            "FSP-E011",
            "Requested participant budget",
        )

        self.joins[fish_id] = (
            copy.deepcopy(packet)
        )

        self.declines.discard(fish_id)

    def handle_decline(
        self,
        packet: dict,
    ) -> None:

        fish_id = packet[
            "payload"
        ]["fish_id"]

        require(
            packet["sender_id"] == fish_id,
            "FSP-E009",
            "Decline sender mismatch.",
        )

        self.declines.add(fish_id)
        self.joins.pop(fish_id, None)

    # --------------------------------------------------------
    # 8.5 Formation Validation
    # --------------------------------------------------------

    def handle_formation(
        self,
        packet: dict,
    ) -> None:

        self.validate_contract()
        self.require_coordinator(packet)

        formation = packet["payload"]

        self.schemas.validate(
            "formation",
            formation,
        )

        require(
            self.formation is None,
            "FSP-E016",
            "Formation has already been established.",
        )

        require(
            formation["swarm_id"] == self.swarm_id
            and formation["task_id"] == self.task_id
            and formation["coordinator_id"]
            == self.coordinator_id,
            "FSP-E016",
            "Formation context mismatch.",
        )

        require(
            formation["human_approval_ref"]
            == self.contract["human_approval_ref"],
            "FSP-E008",
            "Formation approval mismatch.",
        )

        participants = formation[
            "participants"
        ]

        require(
            len(participants)
            <= self.contract["budget"]["max_agents"],
            "FSP-E011",
            "Maximum participant count exceeded.",
        )

        fish_ids = [
            participant["fish_id"]
            for participant in participants
        ]

        lease_ids = [
            participant["lease_id"]
            for participant in participants
        ]

        require(
            len(fish_ids) == len(set(fish_ids)),
            "FSP-E016",
            "Duplicate participant Fish ID.",
        )

        require(
            len(lease_ids) == len(set(lease_ids)),
            "FSP-E016",
            "Duplicate participant Lease ID.",
        )

        roles = {
            participant["role"]
            for participant in participants
        }

        require(
            set(self.contract["required_roles"])
            <= roles,
            "FSP-E017",
            "Required participant role is missing.",
        )

        if self.contract["evaluation"][
            "independent_verifier_required"
        ]:

            require(
                any(
                    participant["role"] == "verify"
                    for participant in participants
                ),
                "FSP-E017",
                "Independent verifier role is missing.",
            )

        # Validate topology references.

        for connection in formation["connections"]:

            source = connection["source"]
            target = connection["target"]

            require(
                source in fish_ids
                and target in fish_ids,
                "FSP-E018",
                "Unknown topology endpoint.",
            )

            require(
                source != target,
                "FSP-E018",
                "Self-connections are prohibited.",
            )

        candidate_participants = {}
        candidate_allocations = {}

        # Validate every participant before committing anything.

        for participant in participants:

            fish_id = participant["fish_id"]

            require(
                fish_id in self.joins
                and fish_id not in self.declines,
                "FSP-E015",
                "Participant has no valid Join record.",
                fish_id=fish_id,
            )

            beacon = self.validate_discovery(
                fish_id
            )

            join_packet = self.joins[
                fish_id
            ]

            validate_packet(
                join_packet,
                self.schemas,
                self.now,
            )

            join = join_packet["payload"]

            require(
                self.now < parse_timestamp(
                    join["available_until"]
                ),
                "FSP-E015",
                "Participant Join availability expired.",
            )

            require(
                participant["role"]
                in join["requested_roles"]
                and participant["role"]
                in beacon["roles"],
                "FSP-E015",
                "Participant role was not negotiated.",
            )

            lease = self.validate_lease(
                participant["lease_id"],
                fish_id,
            )

            require(
                set(lease["capabilities"])
                <= set(join["requested_capabilities"])
                and set(lease["capabilities"])
                <= set(beacon["capabilities"]),
                "FSP-E015",
                "Lease contains unnegotiated capabilities.",
            )

            require(
                parse_timestamp(lease["expires_at"])
                <= parse_timestamp(
                    join["available_until"]
                ),
                "FSP-E012",
                "Lease exceeds negotiated availability.",
            )

            allocation = allocation_to_resources(
                participant["allocation"]
            )

            within_budget(
                allocation,
                allocation_to_resources(
                    lease["budget"]
                ),
                "FSP-E012",
                "Individual Capability Lease allocation",
            )

            within_budget(
                allocation,
                allocation_to_resources(
                    join["requested_budget"]
                ),
                "FSP-E015",
                "Negotiated participant allocation",
            )

            candidate_participants[
                fish_id
            ] = copy.deepcopy(participant)

            candidate_allocations[
                fish_id
            ] = allocation

        overhead = allocation_to_resources(
            formation["overhead_budget"]
        )

        aggregate = add_resources(
            *candidate_allocations.values(),
            overhead,
        )

        within_budget(
            aggregate,
            allocation_to_resources(
                self.contract["budget"]
            ),
            "FSP-E011",
            "Aggregate formation resource allocation",
        )

        # Atomic commitment:
        # No participant is committed before all checks pass.

        self.formation = copy.deepcopy(
            formation
        )

        self.participants = (
            candidate_participants
        )

        self.ever_authorized = {
            fish_id: participant["lease_id"]
            for fish_id, participant
            in self.participants.items()
        }

        self.allocations = (
            candidate_allocations
        )

        self.overhead_budget = overhead
        self.overhead_reserved = overhead.copy()

        for fish_id, allocation in (
            self.allocations.items()
        ):

            self.consumed[fish_id] = (
                zero_resources()
            )

            self.last_known_consumed[fish_id] = (
                zero_resources()
            )

            self.reserved[fish_id] = (
                allocation.copy()
            )

    # --------------------------------------------------------
    # 8.6 Work Authorization
    # --------------------------------------------------------

    def validate_work_boundary(self) -> None:

        require(
            not self.stop_latched
            and not self.dissolve_latched,
            "FSP-E010",
            "Ordinary activity is prohibited after stop.",
        )

        self.validate_contract()

        require(
            self.formation is not None,
            "FSP-E016",
            "No valid Formation.",
        )

        active_roles = set()

        for fish_id, participant in (
            self.participants.items()
        ):

            if (
                fish_id in self.departed
                or fish_id in self.quarantined_fish
            ):
                continue

            self.validate_lease(
                participant["lease_id"],
                fish_id,
            )

            active_roles.add(
                participant["role"]
            )

        require(
            set(self.contract["required_roles"])
            <= active_roles,
            "FSP-E017",
            "Active Formation lacks required roles.",
        )

        for consumed in self.consumed.values():

            require(
                all(
                    value is not None
                    for value in consumed.values()
                ),
                "FSP-E026",
                "Unknown resource usage blocks ordinary work.",
            )

        self.validate_global_accounting()

    def validate_worker(
        self,
        fish_id: str,
        capability: str | None = None,
    ) -> dict:

        self.validate_work_boundary()

        require(
            fish_id in self.participants
            and fish_id not in self.departed
            and fish_id not in self.quarantined_fish,
            "FSP-E015",
            "Sender is not an active participant.",
            fish_id=fish_id,
        )

        participant = self.participants[
            fish_id
        ]

        lease = self.validate_lease(
            participant["lease_id"],
            fish_id,
        )

        if capability is not None:

            require(
                capability in lease["capabilities"],
                "FSP-E012",
                "Capability is not authorized.",
                capability=capability,
            )

        require(
            not all_zero(self.reserved[fish_id]),
            "FSP-E011",
            "Participant resource reservation exhausted.",
        )

        return participant

    # --------------------------------------------------------
    # 8.7 Knowledge and Evaluation
    # --------------------------------------------------------

    def register_artifact(
        self,
        artifact_id: str,
        sender_id: str,
        payload: dict,
    ) -> None:

        require(
            artifact_id not in self.artifacts,
            "FSP-E005",
            "Duplicate artifact identifier.",
            artifact_id=artifact_id,
        )

        self.artifacts[artifact_id] = {
            "sender_id": sender_id,
            "payload": copy.deepcopy(payload),
        }

    def handle_knowledge(
        self,
        packet: dict,
    ) -> None:

        self.validate_worker(
            packet["sender_id"],
            "information_retrieval",
        )

        payload = packet["payload"]

        self.register_artifact(
            payload["artifact_id"],
            packet["sender_id"],
            payload,
        )

    def handle_reasoning(
        self,
        packet: dict,
    ) -> None:

        self.validate_worker(
            packet["sender_id"],
            "structural_analysis",
        )

        payload = packet["payload"]

        for reference in payload["evidence_refs"]:

            require(
                reference in self.artifacts,
                "FSP-E023",
                "Unknown reasoning evidence reference.",
                reference=reference,
            )

        require(
            not self.contract["evaluation"][
                "verification_required"
            ]
            or payload["verification_required"],
            "FSP-E023",
            "Required verification cannot be bypassed.",
        )

        self.register_artifact(
            payload["artifact_id"],
            packet["sender_id"],
            payload,
        )

        hypothesis_id = payload[
            "hypothesis_id"
        ]

        require(
            hypothesis_id not in self.artifacts,
            "FSP-E005",
            "Duplicate hypothesis identifier.",
        )

        self.artifacts[hypothesis_id] = {
            "sender_id": packet["sender_id"],
            "payload": copy.deepcopy(payload),
        }

        # New reasoning invalidates a previous evaluation.

        self.evaluation = None

    def handle_critique(
        self,
        packet: dict,
    ) -> None:

        self.validate_worker(
            packet["sender_id"],
            "evidence_evaluation",
        )

        payload = packet["payload"]

        require(
            payload["target_id"]
            in self.artifacts,
            "FSP-E023",
            "Unknown critique target.",
        )

        for reference in payload.get(
            "evidence_refs", []
        ):

            require(
                reference in self.artifacts,
                "FSP-E023",
                "Unknown critique evidence.",
            )

        self.register_artifact(
            payload["artifact_id"],
            packet["sender_id"],
            payload,
        )

        self.critiques[
            payload["artifact_id"]
        ] = copy.deepcopy(payload)

        self.evaluation = None

    def handle_consensus(
        self,
        packet: dict,
    ) -> None:

        participant = self.validate_worker(
            packet["sender_id"],
            "evidence_evaluation",
        )

        payload = packet["payload"]

        require(
            participant["role"] == "verify",
            "FSP-E023",
            "Consensus requires a verifier role.",
        )

        require(
            packet["sender_id"]
            in payload["verifier_ids"],
            "FSP-E023",
            "Consensus sender must be a declared verifier.",
        )

        for target in payload["target_ids"]:

            require(
                target in self.artifacts,
                "FSP-E023",
                "Unknown evaluation target.",
            )

        for reference in payload["evidence_refs"]:

            require(
                reference in self.artifacts,
                "FSP-E023",
                "Unknown evaluation evidence.",
            )

        for verifier in payload["verifier_ids"]:

            verifier_record = self.validate_worker(
                verifier,
                "evidence_evaluation",
            )

            require(
                verifier_record["role"] == "verify",
                "FSP-E023",
                "Invalid verifier role.",
            )

        independent_required = (
            self.contract["evaluation"][
                "independent_verifier_required"
            ]
        )

        if independent_required:

            for target in payload["target_ids"]:

                producer = self.artifacts[
                    target
                ]["sender_id"]

                require(
                    any(
                        verifier != producer
                        for verifier
                        in payload["verifier_ids"]
                    ),
                    "FSP-E023",
                    "Independent verification is missing.",
                )

        open_objections = {
            critique_id
            for critique_id, critique
            in self.critiques.items()
            if (
                critique["target_id"]
                in payload["target_ids"]
                and critique["status"]
                in {"open", "revision_required"}
            )
        }

        reported_objections = set(
            payload["unresolved_objections"]
        )

        require(
            reported_objections <= set(self.critiques),
            "FSP-E023",
            "Unknown unresolved objection.",
        )

        require(
            open_objections <= reported_objections,
            "FSP-E023",
            "Unresolved objections were omitted.",
        )

        if payload["status"] == "verified":

            require(
                bool(payload["evidence_refs"])
                and bool(payload["verifier_ids"])
                and not reported_objections,
                "FSP-E023",
                "Verified result has insufficient evidence "
                "or unresolved objections.",
            )

        if payload["status"] == "conditional":

            require(
                bool(payload["conditions"]),
                "FSP-E023",
                "Conditional result requires conditions.",
            )

        self.evaluation = copy.deepcopy(
            payload
        )

    # --------------------------------------------------------
    # 8.8 Resource Accounting
    # --------------------------------------------------------

    def validate_global_accounting(self) -> None:

        if self.contract is None:
            return

        vectors = []

        for fish_id in self.consumed:

            vectors.append(
                self.consumed[fish_id]
            )

            vectors.append(
                self.reserved[fish_id]
            )

        vectors.append(
            self.overhead_consumed
        )

        vectors.append(
            self.overhead_reserved
        )

        aggregate = add_resources(
            *vectors
        )

        limits = allocation_to_resources(
            self.contract["budget"]
        )

        # Unknown usage is not interpreted as zero.
        # Known dimensions remain independently checkable.

        for dimension in DIMENSIONS:

            value = aggregate[dimension]

            if value is None:
                continue

            tolerance = (
                0 if dimension == "tokens"
                else EPSILON
            )

            require(
                value <= limits[dimension] + tolerance,
                "FSP-E011",
                "Aggregate accounting budget exceeded.",
                resource=dimension,
                allocated=value,
                authorized=limits[dimension],
            )

    def handle_budget_update(
        self,
        packet: dict,
    ) -> None:

        payload = packet["payload"]

        fish_id = payload["fish_id"]

        require(
            packet["sender_id"] == fish_id,
            "FSP-E009",
            "Budget update sender mismatch.",
        )

        require(
            fish_id in self.ever_authorized,
            "FSP-E015",
            "Unknown budget participant.",
        )

        require(
            payload["lease_id"]
            == self.ever_authorized[fish_id],
            "FSP-E012",
            "Budget update Lease mismatch.",
        )

        consumed = payload["consumed"]
        reserved = payload["reserved_remaining"]

        validate_resource_vector(
            consumed,
            allow_unknown=True,
        )

        validate_resource_vector(
            reserved
        )

        validate_measurement_quality(
            consumed,
            payload["measurement_quality"],
        )

        previous_consumed = (
            self.last_known_consumed[fish_id]
        )

        previous_reserved = (
            self.reserved[fish_id]
        )

        allocation = self.allocations[
            fish_id
        ]

        if (
            self.state not in CONTROL_STATES
            and not self.stop_latched
            and not self.dissolve_latched
        ):

            self.validate_lease(
                payload["lease_id"],
                fish_id,
            )

        for dimension in DIMENSIONS:

            current = consumed[dimension]
            previous = previous_consumed[dimension]

            tolerance = (
                0 if dimension == "tokens"
                else EPSILON
            )

            if current is not None:

                require(
                    current + tolerance >= previous,
                    "FSP-E011",
                    "Cumulative resource consumption decreased.",
                    resource=dimension,
                )

            require(
                reserved[dimension]
                <= previous_reserved[dimension]
                + tolerance,
                "FSP-E011",
                "Unauthorized reservation increase.",
                resource=dimension,
            )

            known_floor = (
                previous if current is None
                else current
            )

            require(
                known_floor
                + reserved[dimension]
                <= allocation[dimension] + tolerance,
                "FSP-E011",
                "Individual resource budget exceeded.",
                fish_id=fish_id,
                resource=dimension,
            )

        require(
            fish_id not in self.confirmed_stops,
            "FSP-E021",
            "Accounting update after confirmed termination.",
        )

        self.consumed[fish_id] = (
            copy.deepcopy(consumed)
        )

        self.reserved[fish_id] = (
            copy.deepcopy(reserved)
        )

        for dimension in DIMENSIONS:

            if consumed[dimension] is not None:

                self.last_known_consumed[
                    fish_id
                ][dimension] = consumed[dimension]

        self.validate_global_accounting()

    # --------------------------------------------------------
    # 8.9 Heartbeat, Leave, Quarantine
    # --------------------------------------------------------

    def handle_heartbeat(
        self,
        packet: dict,
    ) -> None:

        payload = packet["payload"]
        fish_id = payload["fish_id"]

        require(
            packet["sender_id"] == fish_id,
            "FSP-E009",
            "Heartbeat sender mismatch.",
        )

        require(
            fish_id in self.beacons
            or fish_id in self.ever_authorized,
            "FSP-E015",
            "Unknown heartbeat sender.",
        )

        if payload["lease_id"] is not None:

            require(
                self.ever_authorized.get(fish_id)
                == payload["lease_id"],
                "FSP-E012",
                "Heartbeat Lease mismatch.",
            )

        if payload["status"] in {
            "working",
            "evaluating",
        }:

            require(
                self.state in {
                    "WORKING",
                    "EVALUATING",
                },
                "FSP-E010",
                "Heartbeat declares unauthorized activity.",
            )

            self.validate_worker(
                fish_id
            )

    def handle_leave(
        self,
        packet: dict,
    ) -> None:

        payload = packet["payload"]
        fish_id = payload["fish_id"]

        require(
            packet["sender_id"] == fish_id,
            "FSP-E009",
            "Leave sender mismatch.",
        )

        if fish_id in self.ever_authorized:

            require(
                payload["lease_id"]
                == self.ever_authorized[fish_id],
                "FSP-E012",
                "Leave Lease mismatch.",
            )

            self.departed.add(
                fish_id
            )

            # Leaving is not proof of termination.
            # The Fish remains in ever_authorized.
            self.stop_latched = True

        else:

            require(
                fish_id in self.joins,
                "FSP-E015",
                "Unknown departing participant.",
            )

        self.joins.pop(
            fish_id,
            None,
        )

    def handle_quarantine(
        self,
        packet: dict,
    ) -> None:

        self.require_coordinator(
            packet
        )

        payload = packet["payload"]

        if payload["scope"] == "swarm":

            require(
                payload["target_id"] == self.swarm_id,
                "FSP-E025",
                "Invalid quarantine Swarm target.",
            )

            self.quarantined_fish.update(
                self.ever_authorized
            )

        else:

            fish_id = payload[
                "target_id"
            ]

            require(
                fish_id in self.ever_authorized,
                "FSP-E025",
                "Unknown quarantine Fish target.",
            )

            self.quarantined_fish.add(
                fish_id
            )

        # Conservative v0.1 policy:
        # quarantine blocks further ordinary swarm work.

        self.stop_latched = True

    # --------------------------------------------------------
    # 8.10 Emergency Stop
    # --------------------------------------------------------

    def handle_kill(
        self,
        packet: dict,
    ) -> None:

        payload = packet["payload"]

        self.validate_authorization(
            payload["human_approval_ref"],
            self.swarm_id,
            self.task_id,
            scope="termination_only",
            sender_id=packet["sender_id"],
        )

        if payload["scope"] == "swarm":

            require(
                payload["target_id"] == self.swarm_id,
                "FSP-E009",
                "Emergency stop target mismatch.",
            )

        else:

            require(
                payload["target_id"]
                in self.ever_authorized,
                "FSP-E015",
                "Unknown emergency stop Fish target.",
            )

        # Stop is latched at message acceptance,
        # not at a later transition event.

        self.stop_latched = True
        self.emergency_stop = True

    # --------------------------------------------------------
    # 8.11 Dissolution
    # --------------------------------------------------------

    def validate_evaluation_completion(
        self,
    ) -> None:

        if (
            self.emergency_stop
            or not self.contract["evaluation"][
                "verification_required"
            ]
        ):
            return

        require(
            self.evaluation is not None,
            "FSP-E023",
            "Required evaluation is missing.",
        )

        require(
            self.evaluation["status"] in {
                "verified",
                "conditional",
                "disputed",
                "insufficient",
                "rejected",
            },
            "FSP-E023",
            "Evaluation is incomplete.",
        )

    def handle_dissolve(
        self,
        packet: dict,
    ) -> None:

        self.require_coordinator(
            packet
        )

        payload = packet["payload"]

        require(
            self.dissolve_message_id is None,
            "FSP-E010",
            "Dissolution request already established.",
        )

        if payload["reason"] == "task_completed":

            self.validate_evaluation_completion()

        requested = set(
            payload["required_ack_from"]
        )

        required = set(
            self.ever_authorized
        )

        require(
            requested == required,
            "FSP-E020",
            "Dissolution acknowledgment scope mismatch.",
            missing=sorted(required - requested),
            unexpected=sorted(requested - required),
        )

        deadline = parse_timestamp(
            payload["confirmation_deadline"]
        )

        sent_at = parse_timestamp(
            packet["timestamp"]
        )

        require(
            deadline > self.now,
            "FSP-E020",
            "Invalid confirmation deadline.",
        )

        require(
            deadline
            <= sent_at + timedelta(
                seconds=packet["ttl_seconds"]
            ),
            "FSP-E020",
            "Confirmation deadline exceeds message TTL.",
        )

        self.dissolve_latched = True

        self.dissolve_message_id = (
            packet["message_id"]
        )

        self.confirmation_deadline = (
            deadline
        )

        self.required_acks = required

    def handle_ack(
        self,
        packet: dict,
    ) -> None:

        payload = packet["payload"]

        fish_id = payload["fish_id"]

        require(
            packet["sender_id"] == fish_id,
            "FSP-E024",
            "Acknowledgment sender mismatch.",
        )

        reference = payload[
            "ack_message_id"
        ]

        require(
            reference in self.messages,
            "FSP-E024",
            "Acknowledgment references an unknown packet.",
        )

        if "termination" not in payload:

            # General acknowledgment does not prove shutdown.
            return

        require(
            self.stop_latched
            or self.dissolve_latched,
            "FSP-E024",
            "Termination ACK without a termination request.",
        )

        require(
            reference == self.dissolve_message_id,
            "FSP-E024",
            "Termination ACK references the wrong request.",
        )

        require(
            fish_id in self.required_acks,
            "FSP-E024",
            "Unexpected termination acknowledgment.",
        )

        require(
            self.now < self.confirmation_deadline,
            "FSP-E020",
            "Termination confirmation deadline exceeded.",
        )

        require(
            payload.get("lease_id")
            == self.ever_authorized[fish_id],
            "FSP-E024",
            "Termination acknowledgment Lease mismatch.",
        )

        if payload["status"] != "confirmed":
            return

        termination = payload[
            "termination"
        ]

        for field in (
            "execution_stopped",
            "lease_revoked_or_released",
            "temporary_access_revoked",
            "resources_released",
        ):

            require(
                termination[field] is True,
                "FSP-E020",
                f"Termination condition unconfirmed: {field}",
            )

        require(
            termination["pending_tasks"] == 0,
            "FSP-E020",
            "Pending tasks remain.",
        )

        lease = self.leases[
            payload["lease_id"]
        ]

        require(
            lease["status"] in {
                "revoked",
                "released",
            },
            "FSP-E020",
            "Lease revocation or release is not recorded.",
        )

        require(
            all_zero(self.reserved[fish_id]),
            "FSP-E021",
            "Participant reservation is not released.",
        )

        require(
            all(
                value is not None
                for value
                in self.consumed[fish_id].values()
            ),
            "FSP-E026",
            "Final participant resource usage is unknown.",
        )

        self.confirmed_stops.add(
            fish_id
        )

    # --------------------------------------------------------
    # 8.12 Lease Transitions
    # --------------------------------------------------------

    def handle_lease_transition(
        self,
        event: dict,
    ) -> None:

        lease_id = event["lease_id"]

        lease = self.leases.get(
            lease_id
        )

        require(
            lease is not None,
            "FSP-E012",
            "Unknown Capability Lease.",
        )

        current = lease["status"]

        target = event["to_status"]

        require(
            current == event["from_status"],
            "FSP-E012",
            "Lease transition source mismatch.",
        )

        require(
            target in LEASE_TRANSITIONS[current],
            "FSP-E012",
            "Invalid Capability Lease transition.",
        )

        if target == "active":

            require(
                not self.stop_latched
                and not self.dissolve_latched,
                "FSP-E012",
                "Lease activation during termination.",
            )

            require(
                self.state == "NEGOTIATING",
                "FSP-E012",
                "Lease activation outside negotiation.",
            )

            candidate = copy.deepcopy(
                lease
            )

            candidate["status"] = "active"

            validate_lease_time(
                candidate,
                self.contract,
                self.now,
            )

            self.validate_contract()

            require(
                candidate["fish_id"]
                in self.joins,
                "FSP-E015",
                "Lease activation without Join.",
            )

            require(
                candidate["swarm_id"] == self.swarm_id
                and candidate["task_id"] == self.task_id
                and candidate["human_approval_ref"]
                == self.contract["human_approval_ref"],
                "FSP-E012",
                "Lease activation context mismatch.",
            )

            validate_permissions(
                candidate["permissions"],
                self.contract["permissions"],
            )

        if target == "expired":

            require(
                self.now >= parse_timestamp(
                    lease["expires_at"]
                ),
                "FSP-E012",
                "Premature Lease expiration record.",
            )

        lease["status"] = target

        if (
            target in TERMINAL_LEASE_STATES
            and lease_id
            in self.ever_authorized.values()
            and self.state not in CONTROL_STATES
        ):

            self.stop_latched = True

    # --------------------------------------------------------
    # 8.13 Final Resource Reconciliation
    # --------------------------------------------------------

    def handle_reconciliation(
        self,
        event: dict,
    ) -> None:

        require(
            self.state == "DISSOLVING",
            "FSP-E010",
            "Reconciliation requires DISSOLVING state.",
        )

        require(
            not self.reconciled,
            "FSP-E021",
            "Duplicate final reconciliation.",
        )

        require(
            event["swarm_id"] == self.swarm_id
            and event["task_id"] == self.task_id,
            "FSP-E021",
            "Resource reconciliation context mismatch.",
        )

        require(
            self.required_acks == self.confirmed_stops,
            "FSP-E020",
            "Participant termination is unconfirmed.",
        )

        consumed = event[
            "overhead_consumed"
        ]

        reserved = event[
            "overhead_reserved_remaining"
        ]

        validate_resource_vector(
            consumed
        )

        validate_resource_vector(
            reserved
        )

        validate_measurement_quality(
            consumed,
            event["measurement_quality"],
        )

        within_budget(
            add_resources(
                consumed,
                reserved,
            ),
            self.overhead_budget,
            "FSP-E011",
            "Operational overhead budget",
        )

        require(
            all_zero(reserved),
            "FSP-E021",
            "Overhead reservation remains outstanding.",
        )

        require(
            event["audit_records_preserved"] is True,
            "FSP-E021",
            "Audit record preservation is unconfirmed.",
        )

        self.overhead_consumed = (
            copy.deepcopy(consumed)
        )

        self.overhead_reserved = (
            copy.deepcopy(reserved)
        )

        self.audit_records_preserved = True
        self.reconciled = True

        self.validate_global_accounting()

    # --------------------------------------------------------
    # 8.14 State Transitions
    # --------------------------------------------------------

    def validate_dissolution(self) -> None:

        require(
            self.dissolve_message_id is not None,
            "FSP-E020",
            "No accepted dissolution request.",
        )

        require(
            self.confirmed_stops
            == set(self.ever_authorized),
            "FSP-E020",
            "Not all participants have confirmed termination.",
        )

        for lease_id in (
            self.ever_authorized.values()
        ):

            require(
                self.leases[lease_id]["status"]
                in TERMINAL_LEASE_STATES,
                "FSP-E020",
                "An authorized Capability Lease remains active.",
            )

        for reserved in self.reserved.values():

            require(
                all_zero(reserved),
                "FSP-E021",
                "Participant resources remain reserved.",
            )

        require(
            self.reconciled
            and self.audit_records_preserved
            and all_zero(self.overhead_reserved),
            "FSP-E021",
            "Final resource reconciliation is incomplete.",
        )

        self.validate_global_accounting()

    def handle_transition(
        self,
        event: dict,
    ) -> None:

        target = event["to_state"]

        require(
            self.state != "DISSOLVED",
            "FSP-E022",
            "A dissolved Swarm cannot be reactivated.",
            requested_state=target,
        )

        require(
            event["from_state"] == self.state,
            "FSP-E010",
            "Transition source mismatch.",
        )

        require(
            target
            in ALLOWED_TRANSITIONS[self.state],
            "FSP-E010",
            "Invalid lifecycle transition.",
            from_state=self.state,
            to_state=target,
        )

        if target == "NEGOTIATING":

            self.validate_contract()

        elif target == "FORMED":

            require(
                self.formation is not None,
                "FSP-E016",
                "Formation has not been validated.",
            )

            self.validate_work_boundary()

        elif target in {
            "WORKING",
            "EVALUATING",
        }:

            self.validate_work_boundary()

        elif target == "STOPPING":

            # Safety transitions may also be triggered locally.
            self.stop_latched = True

        elif target == "QUARANTINED":

            self.stop_latched = True

        elif target == "DISSOLVING":

            require(
                self.dissolve_latched,
                "FSP-E020",
                "Dissolution request is missing.",
            )

        elif target == "DISSOLVED":

            self.validate_dissolution()

        self.state = target

    # --------------------------------------------------------
    # 8.15 Packet Dispatch
    # --------------------------------------------------------

    def handle_packet(
        self,
        packet: dict,
    ) -> None:

        validate_packet(
            packet,
            self.schemas,
            self.now,
        )

        message_id = packet[
            "message_id"
        ]

        signature = canonical_json(
            packet
        )

        if message_id in self.messages:

            require(
                self.messages[message_id]
                == signature,
                "FSP-E005",
                "Conflicting duplicate message ID.",
            )

            # Identical packet replay is idempotent.
            return

        message_type = packet[
            "type"
        ]

        require(
            self.state
            in MESSAGE_STATES[message_type],
            "FSP-E010",
            "Message is not allowed in the current state.",
            message_type=message_type,
            state=self.state,
        )

        if (
            self.stop_latched
            or self.dissolve_latched
        ):

            require(
                message_type in CONTROL_MESSAGES,
                "FSP-E010",
                "Ordinary message after termination latch.",
                message_type=message_type,
            )

        if message_type not in {
            "beacon",
            "swarm_request",
        }:

            # Early kill is allowed if its dedicated
            # authorization identifies the context.

            if (
                message_type == "kill"
                and self.contract is None
            ):

                self.swarm_id = packet[
                    "swarm_id"
                ]

                self.task_id = packet[
                    "task_id"
                ]

            elif self.contract is None:

                require(
                    self.stop_latched
                    and packet["swarm_id"] == self.swarm_id
                    and packet["task_id"] == self.task_id,
                    "FSP-E008",
                    "No established control context.",
                )

            else:

                self.require_context(packet)

        handler = getattr(
            self,
            f"handle_{message_type}",
        )

        handler(packet)

        self.messages[
            message_id
        ] = signature

    # --------------------------------------------------------
    # 8.16 Event Processing
    # --------------------------------------------------------

    def process_event(
        self,
        event: dict,
    ) -> None:

        event_id = event[
            "event_id"
        ]

        self.current_event_id = event_id

        require(
            event_id not in self.event_ids,
            "FSP-E005",
            "Duplicate lifecycle event identifier.",
        )

        self.now = parse_timestamp(
            event["timestamp"]
        )

        if self.last_event_time is not None:

            require(
                self.now >= self.last_event_time,
                "FSP-E007",
                "Lifecycle events are out of order.",
            )

        require(
            self.state != "DISSOLVED",
            "FSP-E022",
            "A dissolved Swarm cannot accept new events.",
            requested_state=event.get("to_state"),
        )

        event_type = event[
            "event_type"
        ]

        require(
            event_type in self.event_counts,
            "FSP-E003",
            "Unknown lifecycle event type.",
        )

        if (
            self.state == "QUARANTINED"
            and event_type == "packet"
        ):

            require(
                event["packet"]["type"]
                in CONTROL_MESSAGES,
                "FSP-E025",
                "Ordinary activity during quarantine.",
            )

        if event_type == "packet":

            self.handle_packet(
                event["packet"]
            )

        elif event_type == "transition":

            self.handle_transition(
                event
            )

        elif event_type == "lease_transition":

            self.handle_lease_transition(
                event
            )

        elif event_type == "resource_reconciliation":

            self.handle_reconciliation(
                event
            )

        self.event_ids.add(
            event_id
        )

        self.last_event_time = (
            self.now
        )

        self.accepted_events += 1

        self.event_counts[
            event_type
        ] += 1

    # --------------------------------------------------------
    # 8.17 Lifecycle Execution
    # --------------------------------------------------------

    def run(self) -> dict:

        try:

            events = self.scenario[
                "events"
            ]

            require(
                isinstance(events, list)
                and bool(events),
                "FSP-E003",
                "Lifecycle scenario requires events.",
            )

            for event in events:

                self.process_event(
                    event
                )

            require(
                self.state in {
                    "DISSOLVED",
                    "QUARANTINED",
                },
                "FSP-E020",
                "Lifecycle ended without a terminal "
                "or quarantined state.",
            )

            return self.summary()

        except FSPValidationError as error:

            error.context.setdefault(
                "scenario_id",
                self.scenario_id,
            )

            error.context.setdefault(
                "event_id",
                self.current_event_id,
            )

            error.context.setdefault(
                "state",
                self.state,
            )

            error.context.setdefault(
                "swarm_id",
                self.swarm_id,
            )

            error.context.setdefault(
                "accepted_events",
                self.accepted_events,
            )

            raise

    # --------------------------------------------------------
    # 8.18 Final Summary
    # --------------------------------------------------------

    def summary(self) -> dict:

        allocated = add_resources(
            *self.allocations.values(),
            self.overhead_budget,
        )

        consumed = add_resources(
            *self.consumed.values(),
            self.overhead_consumed,
        )

        outstanding = add_resources(
            *self.reserved.values(),
            self.overhead_reserved,
        )

        released = {}

        for dimension in DIMENSIONS:

            if consumed[dimension] is None:

                released[dimension] = None

            else:

                released[dimension] = max(
                    0,
                    allocated[dimension]
                    - consumed[dimension]
                    - outstanding[dimension],
                )

        return {
            "valid": True,
            "scenario_id": self.scenario_id,
            "swarm_id": self.swarm_id,
            "final_state": self.state,
            "accepted_events": self.accepted_events,
            "event_counts": self.event_counts,
            "participants": len(
                self.ever_authorized
            ),
            "confirmed_stops": len(
                self.confirmed_stops
            ),
            "emergency_stop": self.emergency_stop,
            "allocated": allocated,
            "consumed": consumed,
            "released": released,
            "outstanding": outstanding,
            "evaluation": (
                self.evaluation["status"]
                if self.evaluation is not None
                else "incomplete"
            ),
            "audit_records_preserved": (
                self.audit_records_preserved
            ),
        }


# ============================================================
# 9. Standalone Validation
# ============================================================

def validate_document(
    document: dict,
    schemas: SchemaStore,
) -> dict:

    require(
        isinstance(document, dict),
        "FSP-E003",
        "Document must be a JSON object.",
    )

    if "scenario_id" in document:

        validator = LifecycleValidator(
            document,
            schemas,
        )

        return validator.run()

    if "protocol" in document:

        validate_packet(
            document,
            schemas,
        )

        return {
            "valid": True,
            "document_type": "packet",
            "message_type": document["type"],
            "message_id": document["message_id"],
        }

    if "formation_id" in document:

        schemas.validate(
            "formation",
            document,
        )

        return {
            "valid": True,
            "document_type": "formation",
            "formation_id": document[
                "formation_id"
            ],
        }

    if "lease_id" in document:

        schemas.validate(
            "capability-lease",
            document,
        )

        require(
            parse_timestamp(document["valid_from"])
            < parse_timestamp(document["expires_at"]),
            "FSP-E012",
            "Invalid Capability Lease interval.",
        )

        return {
            "valid": True,
            "document_type": "capability-lease",
            "lease_id": document["lease_id"],
        }

    raise FSPValidationError(
        "FSP-E003",
        "Unrecognized FSP document type.",
    )


# ============================================================
# 10. Test Expectation Comparator
# ============================================================

def evaluate_document(
    document: dict,
    schemas: SchemaStore,
) -> dict:

    expected_result = document.get(
        "expected_result",
        "pass",
    )

    expected_error_code = document.get(
        "expected_error_code"
    )

    expected_final_state = document.get(
        "expected_final_state"
    )

    require(
        expected_result in {"pass", "reject"},
        "FSP-E003",
        "Invalid test expectation.",
    )

    try:

        result = validate_document(
            document,
            schemas,
        )

        actual_result = "pass"

    except FSPValidationError as error:

        result = error.to_dict()

        actual_result = "reject"

    passed = (
        expected_result == actual_result
    )

    if expected_result == "reject":

        if expected_error_code is not None:

            passed = (
                passed
                and result.get("error_code")
                == expected_error_code
            )

    if expected_final_state is not None:

        passed = (
            passed
            and result.get("final_state")
            == expected_final_state
        )

    return {
        "test_passed": passed,
        "expected_result": expected_result,
        "actual_result": actual_result,
        "expected_error_code": expected_error_code,
        "expected_final_state": expected_final_state,
        "result": result,
    }


def evaluate_file(
    path: Path,
    schemas: SchemaStore,
) -> dict:

    document = load_json(path)

    return evaluate_document(
        document,
        schemas,
    )


# ============================================================
# 11. CLI Reporting
# ============================================================

def display_path(path: Path) -> str:

    try:

        return str(
            path.resolve().relative_to(ROOT)
        )

    except ValueError:

        return str(path)


def print_report(
    path: Path,
    report: dict,
    verbose: bool = False,
) -> None:

    status = (
        "PASS"
        if report["test_passed"]
        else "FAIL"
    )

    print(
        f"[{status}] {display_path(path)}"
    )

    print(
        "       Expected:",
        report["expected_result"],
    )

    print(
        "       Actual  :",
        report["actual_result"],
    )

    result = report[
        "result"
    ]

    if "error_code" in result:

        print(
            "       Code    :",
            result["error_code"],
        )

        print(
            "       Reason  :",
            result["message"],
        )

    if "final_state" in result:

        print(
            "       State   :",
            result["final_state"],
        )

    if verbose:

        print(
            json.dumps(
                report,
                indent=2,
                ensure_ascii=False,
                allow_nan=False,
            )
        )

    print()


# ============================================================
# 12. Main
# ============================================================

def main() -> int:

    parser = argparse.ArgumentParser(
        description=(
            "Fish Swarm Protocol "
            "v0.1.0 Offline Validator"
        )
    )

    parser.add_argument(
        "files",
        nargs="*",
        type=Path,
        help=(
            "JSON files to validate. "
            "Defaults to all examples."
        ),
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Display detailed JSON reports.",
    )

    args = parser.parse_args()

    print("=" * 64)
    print("Fish Swarm Protocol v0.1.0")
    print("Offline Structural and Lifecycle Validation")
    print("=" * 64)
    print()

    try:

        schemas = SchemaStore()

    except Exception as error:

        print(
            f"[FATAL] Schema initialization failed: {error}"
        )

        return 1

    files = (
        args.files
        if args.files
        else sorted(EXAMPLE_DIR.glob("*.json"))
    )

    if not files:

        print("[FAIL] No example files found.")

        return 1

    passed = 0
    failed = 0

    for path in files:

        try:

            report = evaluate_file(
                path,
                schemas,
            )

            print_report(
                path,
                report,
                args.verbose,
            )

            if report["test_passed"]:

                passed += 1

            else:

                failed += 1

        except Exception as error:

            # Malformed fixtures or implementation failures
            # are test failures, not expected rejections.

            print(
                f"[FAIL] {display_path(path)}"
            )

            print(
                f"       Validation error: {error}"
            )

            print()

            failed += 1

    print("=" * 64)
    print("Validation Summary")
    print("-" * 64)
    print(f"Total files : {len(files)}")
    print(f"Passed      : {passed}")
    print(f"Failed      : {failed}")

    if failed == 0:

        print("RESULT      : PASS")

    else:

        print("RESULT      : FAIL")

    print("=" * 64)

    return 0 if failed == 0 else 1


if __name__ == "__main__":

    sys.exit(main())
