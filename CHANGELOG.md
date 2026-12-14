# Changelog

All notable changes to the Fish Swarm Protocol (FSP)
will be documented in this file.

This project follows Semantic Versioning.

## [0.1.0] - 2026-12-14

### Added

Initial experimental release of the Fish Swarm Protocol.

FSP defines a bounded lifecycle for temporary AI agent
formations, from capability discovery and participation
negotiation to collaborative reasoning, evaluation,
termination, and irreversible dissolution.

### Core Specification

- Defined the Fish Swarm Protocol v0.1.
- Introduced capability-based agent discovery.
- Separated capability discovery from execution authority.
- Defined explicit participation negotiation.
- Introduced time-bounded Capability Leases.
- Established human-authorized Task Contracts.
- Defined temporary Swarm formations.
- Introduced bounded collaborative reasoning.
- Established independent verification requirements.
- Defined emergency termination and quarantine states.
- Established irreversible Swarm dissolution.

### Protocol Messages

Defined 16 protocol message types:

- beacon
- swarm_request
- join
- decline
- formation
- knowledge
- reasoning
- critique
- consensus
- dissolve
- ack
- budget_update
- heartbeat
- leave
- quarantine
- kill

### JSON Schemas

Added three machine-readable JSON Schemas:

- `schemas/packet.schema.json`
- `schemas/formation.schema.json`
- `schemas/capability-lease.schema.json`

All schemas use JSON Schema Draft 2020-12.

### Resource Governance

Introduced independent resource constraints for:

- Reasoning Points (RP)
- Token consumption
- Energy consumption (Wh)
- Participant count
- Maximum task duration
- Coordination and termination overhead

Established resource accounting rules covering:

- Individual Capability Lease allocation.
- Aggregate Swarm allocation.
- Cumulative resource consumption.
- Outstanding resource reservations.
- Reservation release.
- Unknown resource consumption.
- Final resource reconciliation.

Unknown consumption must not be interpreted as zero.

### Lifecycle Management

Defined ten lifecycle states:

- IDLE
- DISCOVERING
- NEGOTIATING
- FORMED
- WORKING
- EVALUATING
- STOPPING
- DISSOLVING
- QUARANTINED
- DISSOLVED

The DISSOLVED state is terminal and cannot be reactivated.

### Safety and Authorization

Introduced the following safeguards:

- Explicit human authorization.
- Participation authorization.
- Capability Lease expiration.
- Permission inheritance.
- Prohibition of unauthorized delegation.
- Aggregate resource budget enforcement.
- Emergency stop priority.
- Immediate ordinary-work termination latch.
- Termination acknowledgment validation.
- Temporary access revocation records.
- Resource release confirmation.
- Audit record preservation.
- Prohibition of dissolved Swarm reactivation.

### Examples

Added ten JSON examples.

#### Standalone Examples

- `examples/beacon.json`
- `examples/swarm-request.json`
- `examples/capability-lease.json`
- `examples/formation.json`

#### Lifecycle Scenarios

- `examples/full-lifecycle.json`
- `examples/budget-violation.json`
- `examples/unauthorized-join.json`
- `examples/expired-lease.json`
- `examples/emergency-stop.json`
- `examples/invalid-reactivation.json`

The lifecycle scenarios demonstrate both successful
protocol execution and rejection of invalid operations.

### Reference Implementation

Added an offline Python reference validator:

- `scripts/validate.py`

The validator supports:

- JSON integrity validation.
- Local JSON Schema resolution.
- Packet TTL validation.
- Authorization record validation.
- Participation validation.
- Capability Lease validation.
- Formation validation.
- Resource accounting.
- Lifecycle state validation.
- Emergency stop validation.
- Dissolution validation.
- Structured error reporting.
- Independent test expectation comparison.

Defined 27 protocol validation error codes.

### Testing

Added automated lifecycle tests:

- `tests/test_lifecycle.py`

The initial test suite includes 64 test methods covering:

- Structural validation.
- Temporal boundaries.
- Permission inheritance.
- Participation boundaries.
- Formation constraints.
- Resource budget violations.
- Duplicate message handling.
- Unknown resource consumption.
- Emergency termination.
- Quarantine restrictions.
- Termination acknowledgments.
- Irreversible dissolution.
- Test expectation independence.
- Example regression validation.

### Continuous Integration

Added GitHub Actions validation:

- `.github/workflows/validate.yml`

The workflow includes:

- Repository structure validation.
- Python syntax validation.
- JSON Schema validation.
- Example validation.
- Automated unit testing.
- Validation report generation.
- Artifact retention.

The initial CI configuration targets Python:

- 3.11
- 3.12
- 3.13

### Known Limitations

FSP v0.1.0 is an experimental protocol specification
with an offline reference implementation.

The following capabilities are not implemented
or remain outside the current validation scope:

- Real-world distributed agent communication.
- Cryptographic agent authentication.
- Digital signatures.
- Remote execution enforcement.
- Physical shutdown verification.
- Actual energy consumption measurement.
- Dynamic Swarm reformation.
- Dynamic Capability Lease renewal.
- Persistent Swarm tombstone storage.
- Automatic timeout-driven quarantine.
- Complete quarantine recovery procedures.
- Formal topology-specific mathematical validation.
- Production-grade transactional resource accounting.
- Semantic verification of generated knowledge.

Passing automated validation establishes consistency
within the tested offline reference environment.

It does not establish production-grade security,
real-world shutdown guarantees, or measured
energy efficiency.

### Design Principles

- Intelligence as formation, not accumulation.
- Discovery does not imply authorization.
- Connectivity does not imply permission.
- Capability does not imply execution authority.
- Local validity does not imply global validity.
- Unknown consumption is not zero consumption.
- Emergency termination takes priority over task completion.
- Knowledge may persist after authorization expires.
- Dissolution is irreversible.

### Release Status

- Specification version: 0.1
- Release version: 0.1.0
- Maturity: Experimental
- Implementation: Offline reference validator
- Validation: Automated CI
- Production readiness: Not established

---

## Future Directions

Potential future development areas include:

- Distributed transport adapters.
- Cryptographic authorization.
- Persistent lifecycle registries.
- Runtime resource telemetry.
- Capability Lease renewal.
- Dynamic topology selection.
- Fault-tolerant coordination.
- Independent termination evidence.
- Cross-protocol interoperability.
- Integration with Reasoning Topology Lab.
- Integration with Reasoning Resource Accounting Protocol.

These directions are exploratory and are not
commitments to future implementation.

---

Intelligence as Formation, Not Accumulation.
