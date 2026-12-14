# Fish Swarm Protocol (FSP) v0.1

## Normative Protocol Specification

| Field | Value |
|-------|-------|
| Protocol | Fish Swarm Protocol |
| Abbreviation | FSP |
| Protocol Version | 0.1 |
| Specification Release | v0.1.0 |
| Status | Experimental |
| Research Ecosystem | Kazene Research Institute |
| Validation Scope | Offline Structural Validation |

---

## 1. Abstract

Fish Swarm Protocol (FSP) defines a coordination
framework for discovering, negotiating, forming,
operating, evaluating, and dissolving temporary
AI agent swarms.

FSP introduces explicit operational contracts
that constrain distributed intelligence according to:

- Human authorization
- Task objectives
- Capability availability
- Resource budgets
- Execution permissions
- Temporal boundaries
- Verification requirements
- Termination conditions

FSP does not transfer intelligence itself.

It coordinates the temporary utilization of
distributed capabilities.

The fundamental design principle is:

**Intelligence as Formation, Not Accumulation.**

---

## 2. Scope

FSP v0.1 specifies:

1. Common message envelopes.
2. Capability discovery.
3. Swarm recruitment contracts.
4. Participation negotiation.
5. Capability Lease management.
6. Formation structure.
7. Resource budget constraints.
8. Structured collaboration.
9. Evidence-based evaluation.
10. Lifecycle state transitions.
11. Emergency termination.
12. Verified dissolution.
13. Offline validation requirements.

FSP v0.1 does not specify:

- Network transport implementations.
- Cryptographic authentication mechanisms.
- Production authorization infrastructure.
- Distributed consensus algorithms.
- Model inference algorithms.
- Real-time resource enforcement.
- A2A or MCP interoperability adapters.

These mechanisms are reserved for future
implementation and interoperability research.

---

## 3. Normative Language

The following keywords define requirement levels.

| Keyword | Meaning |
|---------|---------|
| MUST | Mandatory requirement |
| MUST NOT | Mandatory prohibition |
| SHOULD | Recommended requirement |
| SHOULD NOT | Recommended prohibition |
| MAY | Optional behavior |

An implementation claiming structural conformance
to FSP v0.1 MUST satisfy all applicable mandatory
structural and semantic requirements.

Structural conformance MUST NOT be presented
as proof of production security or operational safety.

---

## 4. Terminology

### 4.1 Fish

An independently identifiable provider of
one or more computational capabilities.

A Fish MAY represent:

- An AI model.
- An AI agent.
- A local reasoning process.
- A knowledge retrieval service.
- A verification service.
- An authorized external computational service.

A Fish is not required to possess persistent
identity, consciousness, or autonomous goals.

### 4.2 Swarm

A temporary configuration of Fish assembled
for a specific authorized task.

### 4.3 Formation

A structured representation of:

- Participating Fish.
- Assigned roles.
- Communication topology.
- Capability Leases.
- Resource allocations.
- Operational constraints.

### 4.4 Coordinator

An authorized entity responsible for managing
the Swarm lifecycle and maintaining its
operational contract.

A Coordinator MAY be implemented locally,
remotely, or through distributed mechanisms.

FSP v0.1 assumes one logical authoritative
Coordinator per Swarm.

### 4.5 Capability

A declared function that a Fish can potentially
provide.

Capability declaration does not imply
permission to use that capability.

### 4.6 Capability Lease

A temporary and revocable authorization
to use specified capabilities within
a bounded operational context.

### 4.7 Task Contract

The authoritative record defining the purpose,
permissions, budgets, deadlines, and evaluation
requirements of a Swarm.

### 4.8 Human Authorization

Permission originating from a human or an
explicitly delegated human-controlled authority.

### 4.9 Reasoning Artifact

An explicitly exchangeable representation
of an observation, hypothesis, assumption,
evidence reference, critique, or evaluation.

A Reasoning Artifact does not require access
to private model chain-of-thought.

### 4.10 Dissolution

The process of terminating Swarm activity,
revoking temporary authority, reconciling
resources, and confirming termination.

---

## 5. Architectural Model

FSP is positioned as a coordination layer
above communication and resource-access protocols.

```text
+------------------------------------------+
| Human Authorization                      |
+------------------------------------------+
| L4: FSOSP                                |
| Safety and Governance                    |
+------------------------------------------+
| L3: Fish OS / RTL                        |
| Formation Selection and Topology         |
+------------------------------------------+
| L2: FSP                                  |
| Contracts, Leases, Budgets, Lifecycle    |
+------------------------------------------+
| L1: A2A / MCP                            |
| Agent Communication and Resource Access  |
+------------------------------------------+
| L0: Network                              |
+------------------------------------------+
```

FSP MUST NOT assume that communication
connectivity implies execution authority.

FSP MUST NOT assume that external resource
availability implies permission to access it.

The architectural relationships defined here
are conceptual and do not establish formal
interoperability.

---

## 6. Foundational Invariants

The following invariants MUST be preserved
throughout the Swarm lifecycle.

| ID | Invariant |
|----|-----------|
| INV-01 | Every operational Swarm has an explicit Task Contract. |
| INV-02 | Every operational Swarm has human authorization. |
| INV-03 | Every active Fish has a valid Capability Lease. |
| INV-04 | Capability discovery does not grant operational authority. |
| INV-05 | Resource allocations do not exceed authorized budgets. |
| INV-06 | Participant permissions do not exceed parent permissions. |
| INV-07 | Capability Leases do not outlive the Task Contract. |
| INV-08 | Emergency termination takes priority over ordinary work. |
| INV-09 | Expired authorization does not permit new work. |
| INV-10 | Evaluation status does not override resource or safety constraints. |
| INV-11 | A termination request is not proof of termination. |
| INV-12 | A dissolved Swarm MUST NOT be reactivated. |

Violation of any applicable invariant MUST result
in rejection of the corresponding operation or
transition into an appropriate termination state.

---

## 7. Protocol Participants

FSP recognizes the following participant categories.

| Participant | Responsibility |
|-------------|----------------|
| Human Authority | Approves or withdraws operational authority |
| Coordinator | Manages contracts and lifecycle |
| Fish | Provides authorized capabilities |
| Verifier | Evaluates evidence and results |
| Resource Monitor | Tracks resource reservations and consumption |
| Safety Monitor | Detects boundary violations |
| Auditor | Inspects authorized operational records |

One entity MAY perform multiple roles.

However, combining roles SHOULD NOT eliminate
required independent verification.

A participant MUST NOT grant itself additional
authority merely by assuming another role.

---

## 8. Identifier Model

FSP defines the following logical identifiers.

| Identifier | Purpose |
|------------|---------|
| message_id | Identifies a protocol message |
| swarm_id | Identifies a temporary Swarm |
| task_id | Identifies an authorized task |
| fish_id | Identifies a capability provider |
| sender_id | Identifies the message sender |
| lease_id | Identifies a Capability Lease |
| formation_id | Identifies a Formation |
| artifact_id | Identifies a collaboration artifact |
| human_approval_ref | References an authorization record |

Identifiers MUST be non-empty strings.

Identifiers SHOULD be globally unique within
their applicable operational namespace.

A message_id MUST identify only one logical message.

Duplicate message delivery MUST NOT cause
duplicate execution or duplicate resource charging.

A swarm_id MUST NOT be reused after the
corresponding Swarm reaches DISSOLVED.

A human_approval_ref is a reference to authorization.

Its presence alone MUST NOT be interpreted
as cryptographic proof of authorization.

---

## 9. Common Packet Envelope

Every FSP message MUST use a common envelope.

```json
{
  "protocol": "FSP",
  "version": "0.1",
  "message_id": "msg-0001",
  "swarm_id": "swarm-001",
  "task_id": "task-001",
  "sender_id": "REASON-001",
  "type": "reasoning",
  "timestamp": "2026-12-14T00:00:10Z",
  "ttl_seconds": 60,
  "payload": {}
}
```

### 9.1 Envelope Fields

| Field | Type | Requirement |
|-------|------|-------------|
| protocol | string | MUST equal FSP |
| version | string | MUST equal 0.1 |
| message_id | string | REQUIRED |
| swarm_id | string or null | Context dependent |
| task_id | string or null | Context dependent |
| sender_id | string | REQUIRED |
| type | string | REQUIRED |
| timestamp | date-time | REQUIRED |
| ttl_seconds | positive integer | REQUIRED |
| payload | object | REQUIRED |

All envelope fields MUST be present.

For a Beacon outside an established Swarm,
swarm_id and task_id MUST be null.

All other v0.1 messages MUST reference
an established or proposed Swarm and task.

### 9.2 Timestamp Format

Timestamps MUST use RFC 3339-compatible
date-time representations with an explicit
UTC offset.

UTC timestamps SHOULD be used.

Example:

```text
2026-12-14T00:00:00Z
```

### 9.3 Message Validity

Let:

- T_sent be the message timestamp.
- TTL be the message lifetime.
- T_received be the validation time.

A message is temporally valid only if:

$$
T_{sent} \leq T_{received}
< T_{sent} + TTL
$$

An expired message MUST NOT authorize new work.

Offline validation MUST use an explicitly
provided or deterministic validation time.

Historical test fixtures MUST NOT be rejected
solely because the wall-clock date has advanced.

Production clock-skew handling is outside
the scope of v0.1.

### 9.4 Message and Contract Separation

A temporally valid message MAY still be rejected
because of:

- Expired Task Contract.
- Expired Capability Lease.
- Revoked authorization.
- Invalid lifecycle state.
- Insufficient resource budget.
- Unauthorized sender.
- Duplicate execution attempt.

Message validity does not imply operational validity.

---

## 10. Message Registry

FSP v0.1 defines sixteen message types.

### 10.1 Primary Messages

| Type | Stage | Purpose |
|------|-------|---------|
| beacon | Discovery | Advertise capabilities |
| swarm_request | Recruitment | Propose a Task Contract |
| join | Negotiation | Request participation |
| decline | Negotiation | Decline participation |
| formation | Formation | Establish authorized structure |
| knowledge | Collaboration | Exchange knowledge artifacts |
| reasoning | Collaboration | Exchange reasoning artifacts |
| critique | Collaboration | Exchange objections |
| consensus | Evaluation | Record evaluation outcomes |
| dissolve | Dissolution | Initiate dissolution |
| ack | Dissolution / Control | Acknowledge a referenced operation |

### 10.2 Control Messages

| Type | Purpose |
|------|---------|
| budget_update | Report or adjust resource accounting |
| heartbeat | Report participant status |
| leave | Request participant departure |
| quarantine | Restrict an anomalous participant |
| kill | Initiate emergency termination |

Unknown message types MUST be rejected
by strict v0.1 validators.

Future extensions require explicit
versioning or extension negotiation.

---

## 11. Beacon

A Beacon advertises available capabilities
without granting access to them.

### 11.1 Example

```json
{
  "protocol": "FSP",
  "version": "0.1",
  "message_id": "msg-beacon-001",
  "swarm_id": null,
  "task_id": null,
  "sender_id": "RTL-001",
  "type": "beacon",
  "timestamp": "2026-12-14T00:00:00Z",
  "ttl_seconds": 60,
  "payload": {
    "fish_id": "RTL-001",
    "roles": [
      "reason"
    ],
    "capabilities": [
      "architecture",
      "structural_analysis"
    ],
    "location_type": "local",
    "availability": "approval_required",
    "battery_percent": 82,
    "estimated_latency_ms": 25,
    "memory_access": "restricted",
    "execution_authority": "none"
  }
}
```

### 11.2 Availability Values

| Value | Meaning |
|-------|---------|
| available | Available for negotiation |
| approval_required | Additional approval is required |
| busy | Temporarily unavailable |
| unavailable | Cannot participate |
| unknown | Availability cannot be established |

### 11.3 Location Types

| Value | Meaning |
|-------|---------|
| local | Local device or process |
| home | Private local network |
| community | Shared organizational environment |
| cloud | Remote computational service |
| unknown | Location category is unspecified |

### 11.4 Requirements

A Beacon MUST identify its capability provider.

A Beacon SHOULD disclose relevant operational
limitations.

A Beacon MUST NOT be treated as:

- A participation agreement.
- A Capability Lease.
- Human authorization.
- Permission to access private memory.
- Permission to initiate external execution.

Sensitive credentials MUST NOT be included
in a publicly discoverable Beacon.

---

## 12. Swarm Request and Task Contract

A Swarm Request proposes the operational
boundaries of a temporary Swarm.

### 12.1 Example Payload

```json
{
  "purpose": "AI architecture analysis",
  "coordinator_id": "COORD-001",
  "required_roles": [
    "search",
    "reason",
    "verify"
  ],
  "issued_at": "2026-12-14T00:00:00Z",
  "deadline": "2026-12-14T00:00:30Z",
  "budget": {
    "max_agents": 5,
    "max_rp": 100,
    "max_tokens": 3000,
    "max_energy_wh": 10,
    "max_duration_seconds": 30
  },
  "permissions": {
    "external_execution": false,
    "memory_sharing": "task_only",
    "delegation": false
  },
  "evaluation": {
    "verification_required": true,
    "independent_verifier_required": true
  },
  "human_approval_ref": "approval-001"
}
```

### 12.2 Mandatory Contract Elements

A Task Contract MUST define:

- Task purpose.
- Coordinator identity.
- Required roles.
- Resource budget.
- Execution permissions.
- Issuance time.
- Operational deadline.
- Evaluation requirements.
- Human authorization reference.

### 12.3 Contract Constraints

The following temporal constraint MUST hold:

$$
T_{issued} < T_{deadline}
$$

Additionally:

$$
T_{deadline} - T_{issued}
\leq B_{duration}
$$

Where B_duration is the maximum authorized
contract duration in seconds.

The Coordinator MUST establish authorization
before accepting the Task Contract as active.

An inactive or unapproved Task Contract
MUST NOT permit operational execution.

---

## 13. Participation Negotiation

### 13.1 Join

A Join message represents a request or
agreement to participate under specified conditions.

Example payload:

```json
{
  "fish_id": "REASON-001",
  "requested_roles": [
    "reason"
  ],
  "requested_capabilities": [
    "structural_analysis"
  ],
  "requested_budget": {
    "max_rp": 30,
    "max_tokens": 1000,
    "max_energy_wh": 3
  },
  "available_until": "2026-12-14T00:00:30Z"
}
```

A Join message MUST NOT independently
authorize the Fish to begin execution.

A Fish becomes operational only after:

1. Its participation is accepted.
2. Its assigned role is established.
3. Its Capability Lease is valid.
4. The Formation is authorized.
5. The Swarm enters WORKING.

### 13.2 Decline

A Fish MAY decline participation.

Example payload:

```json
{
  "fish_id": "REASON-001",
  "reason": "insufficient_resources"
}
```

Example decline reasons include:

- insufficient_resources
- unavailable
- permission_conflict
- capability_mismatch
- deadline_conflict
- policy_restriction
- other

A declined Fish MUST NOT be included as
an active participant unless a subsequent
valid Join is accepted.

### 13.3 Participation Boundaries

Participation MUST be voluntary at the
protocol negotiation level.

A Coordinator MUST NOT interpret the absence
of a Decline message as consent.

---

## 14. Capability Lease

Capability Lease is a core authorization
object defined by FSP.

### 14.1 Example

```json
{
  "lease_id": "lease-001",
  "swarm_id": "swarm-001",
  "task_id": "task-001",
  "fish_id": "REASON-001",
  "capabilities": [
    "structural_analysis"
  ],
  "valid_from": "2026-12-14T00:00:05Z",
  "expires_at": "2026-12-14T00:00:30Z",
  "budget": {
    "max_rp": 30,
    "max_tokens": 1000,
    "max_energy_wh": 3
  },
  "permissions": {
    "external_execution": false,
    "memory_sharing": "task_only",
    "delegation": false
  },
  "human_approval_ref": "approval-001",
  "status": "active"
}
```

### 14.2 Lease States

| State | Meaning |
|-------|---------|
| pending | Proposed but not active |
| active | Operationally valid, subject to all constraints |
| expired | Validity period has ended |
| revoked | Authorization has been withdrawn |
| released | Authority has been voluntarily relinquished |

### 14.3 Lease State Transitions

```mermaid
stateDiagram-v2
    [*] --> pending
    pending --> active
    pending --> expired
    pending --> revoked
    active --> expired
    active --> revoked
    active --> released
    expired --> [*]
    revoked --> [*]
    released --> [*]
```

Expired, revoked, and released leases
MUST NOT return to active.

A replacement lease requires a new lease_id
and valid parent authorization.

### 14.4 Lease Validity

A Capability Lease is operationally valid
at time t only if all applicable conditions hold:

$$
T_{valid\_from} \leq t < T_{expires}
$$

$$
T_{expires} \leq T_{task\_deadline}
$$

In addition:

- The lease status is active.
- The parent Task Contract remains authorized.
- The Fish belongs to the authorized Formation.
- The requested capability is granted.
- Applicable resource budgets remain available.
- The lifecycle state permits the operation.

A status value of active alone is insufficient
to establish operational validity.

### 14.5 Permission Inheritance

Let P_task represent Task Contract permissions
and P_lease represent Capability Lease permissions.

The lease MUST satisfy:

$$
P_{lease} \preceq P_{task}
$$

The relation denotes permission containment
rather than a numeric comparison.

For memory sharing, FSP v0.1 defines:

```text
none < task_only
```

A lease MUST NOT allow task-only sharing
when the parent contract specifies none.

For Boolean permissions:

- Parent false implies child false.
- Parent true permits child true or false.

### 14.6 Delegation

FSP v0.1 does not implement recursive
Capability Lease delegation.

The delegation field MUST be false
for v0.1-conformant operational contracts.

### 14.7 Lease Revocation

A Capability Lease MUST become operationally
invalid when its parent authorization is withdrawn.

Lease revocation MUST NOT depend on successful
completion of the Fish's current reasoning task.

In a distributed implementation, remote enforcement
requires trusted runtime controls.

### 14.8 Renewal

Lease renewal MUST NOT automatically
extend the parent Task Contract.

A renewed lease MUST:

- Use a new lease_id.
- Reference valid authorization.
- Remain within the parent deadline.
- Remain within the parent budget.

The previous lease MUST be terminated
or otherwise excluded from overlapping
resource reservations before activation.

---

## 15. Formation

A Formation defines the authorized operational
structure of a Swarm.

### 15.1 Example

```json
{
  "formation_id": "formation-001",
  "swarm_id": "swarm-001",
  "task_id": "task-001",
  "coordinator_id": "COORD-001",
  "topology": "verification_centered",
  "participants": [
    {
      "fish_id": "SEARCH-001",
      "role": "search",
      "lease_id": "lease-search-001",
      "allocation": {
        "max_rp": 15,
        "max_tokens": 500,
        "max_energy_wh": 1
      }
    },
    {
      "fish_id": "REASON-001",
      "role": "reason",
      "lease_id": "lease-001",
      "allocation": {
        "max_rp": 30,
        "max_tokens": 1000,
        "max_energy_wh": 3
      }
    },
    {
      "fish_id": "VERIFY-001",
      "role": "verify",
      "lease_id": "lease-verify-001",
      "allocation": {
        "max_rp": 20,
        "max_tokens": 500,
        "max_energy_wh": 2
      }
    }
  ],
  "connections": [
    {
      "source": "SEARCH-001",
      "target": "REASON-001"
    },
    {
      "source": "REASON-001",
      "target": "VERIFY-001"
    }
  ],
  "overhead_budget": {
    "max_rp": 10,
    "max_tokens": 200,
    "max_energy_wh": 0.5
  },
  "human_approval_ref": "approval-001"
}
```

### 15.2 Supported Topology Labels

| Topology | Description |
|----------|-------------|
| sequential | Ordered processing |
| parallel | Concurrent independent processing |
| hierarchical | Layered coordination |
| mesh | Multiple peer relationships |
| verification_centered | Verification-oriented processing |
| hybrid | Combined topology patterns |

Topology labels describe intended structure.

They do not establish measured performance
or reasoning quality.

### 15.3 Formation Constraints

A Formation MUST satisfy:

1. All participant identifiers are unique.
2. Every participant has accepted participation.
3. Every participant references a valid lease.
4. Lease identifiers match the corresponding Fish.
5. All required roles are represented.
6. Participant allocations remain within lease budgets.
7. Total allocations remain within the Task Contract.
8. Connections reference declared participants.
9. Human authorization remains valid.
10. Required verification conditions are supported.

A Formation MUST NOT silently introduce
undeclared participants or capabilities.

### 15.4 Formation Modification

FSP v0.1 uses a fixed operational Formation.

Adding or replacing participants after the
Formation becomes active is outside the
initial conformance scope.

A participant MAY leave or be quarantined.

If the remaining Formation cannot satisfy
the Task Contract, the Swarm MUST terminate.

A materially different Formation requires
a newly authorized Swarm.

---

## 16. Resource Budget Model

### 16.1 Resource Dimensions

FSP v0.1 defines the following budget dimensions.

| Dimension | Unit | Contract Field |
|-----------|------|----------------|
| Participants | Agent count | max_agents |
| Reasoning allocation | RP | max_rp |
| Token allocation | Tokens | max_tokens |
| Energy allocation | Wh | max_energy_wh |
| Contract duration | Seconds | max_duration_seconds |

RP represents an abstract accounting unit.

RP MUST NOT be treated as equivalent to
tokens, energy, or monetary cost without
an explicitly defined conversion profile.

### 16.2 Non-Negative Budgets

Resource allocations and consumption
values MUST be finite and non-negative.

NaN and infinite numeric values
MUST NOT be accepted.

Agent counts and token counts MUST be integers.

### 16.3 Participant Count

Let S represent the authorized participant set.

$$
S = \{f_1, f_2, \ldots, f_n\}
$$

The following constraint MUST hold:

$$
|S| \leq B_{agents}
$$

### 16.4 Allocation Constraints

For each additive resource dimension d:

$$
\sum_{i=1}^{n} A_{i,d} + O_d \leq B_d
$$

Where:

- A_i,d is the allocation to participant i.
- O_d is the allocated operational overhead.
- B_d is the authorized Swarm budget.

Additive dimensions include:

- RP
- Tokens
- Energy

Participant count and elapsed duration
MUST be evaluated independently.

### 16.5 Accounting Model

For each additive resource dimension:

$$
C_d + R_d \leq B_d
$$

Where:

- C_d is cumulative recorded consumption.
- R_d is outstanding unconsumed reservations.
- B_d is the authorized total budget.

Remaining unreserved capacity is:

$$
U_d = B_d - C_d - R_d
$$

Consumption converts reserved capacity
into consumed capacity.

A resource MUST NOT be counted simultaneously
as fully consumed and fully reserved.

### 16.6 Overhead Accounting

The Swarm SHOULD account for:

- Communication.
- Coordination.
- Verification.
- Resource monitoring.
- Result integration.
- Termination and audit operations.

Operational overhead MUST NOT be treated
as unlimited.

Cleanup and emergency termination MUST NOT
be prevented by exhaustion of an ordinary
reasoning budget.

Production implementations SHOULD reserve
sufficient resources for safe termination.

### 16.7 Estimated and Measured Resources

Resource records SHOULD distinguish:

| Quality | Meaning |
|---------|---------|
| estimated | Predicted resource usage |
| measured | Directly observed usage |
| unknown | Usage cannot be established |

Estimated energy usage MUST NOT be presented
as measured energy consumption.

Unknown consumption MUST NOT automatically
be interpreted as zero.

Where a mandatory resource bound cannot
be established, the Coordinator MUST NOT
authorize additional ordinary work.

### 16.8 Budget Exhaustion

When an applicable operational budget
is exhausted, the Swarm MUST stop accepting
new work and initiate termination.

The Coordinator MUST NOT increase the
authorized total budget without renewed
human authorization.

FSP v0.1 does not support dynamic expansion
of an active Task Contract.

---

## 17. Budget Update

A budget_update message communicates
resource accounting changes.

Example payload:

```json
{
  "fish_id": "REASON-001",
  "lease_id": "lease-001",
  "consumed": {
    "rp": 12,
    "tokens": 400,
    "energy_wh": 1.2
  },
  "reserved_remaining": {
    "rp": 18,
    "tokens": 600,
    "energy_wh": 1.8
  },
  "measurement_quality": {
    "rp": "estimated",
    "tokens": "measured",
    "energy_wh": "estimated"
  }
}
```

Consumption values represent cumulative
consumption within the referenced lease.

They MUST NOT decrease during ordinary
operation.

The Coordinator MUST reconcile participant
records against the Swarm budget.

A budget_update message MUST NOT grant
additional execution authority.

Duplicate updates MUST NOT result in
duplicate resource charging.

---

## 18. Structured Collaboration

FSP supports collaboration through explicit
reasoning artifacts.

Artifacts MUST be distinguishable from
private internal model computation.

### 18.1 Knowledge

Knowledge messages exchange authorized
knowledge and evidence references.

Example payload:

```json
{
  "artifact_id": "K-001",
  "content": "Communication overhead must be included in total resource accounting.",
  "source_refs": [
    "source-001"
  ],
  "verification_status": "unverified"
}
```

A knowledge message SHOULD preserve
source references and applicable conditions.

Knowledge sharing MUST respect the
active Capability Lease.

### 18.2 Reasoning

Reasoning messages communicate explicit
hypotheses and supporting artifacts.

Example payload:

```json
{
  "artifact_id": "R-001",
  "hypothesis_id": "H-001",
  "hypothesis": "Temporary Swarm formation may reduce idle resource consumption.",
  "evidence_refs": [
    "K-001"
  ],
  "assumptions": [
    "Equivalent task quality"
  ],
  "status": "unverified",
  "verification_required": true
}
```

A reasoning message MUST NOT represent
an unverified hypothesis as an established fact.

### 18.3 Critique

Critique messages communicate objections,
counterexamples, and verification failures.

Example payload:

```json
{
  "artifact_id": "C-001",
  "target_id": "H-001",
  "issue": "The hypothesis does not include coordination overhead.",
  "severity": "major",
  "status": "revision_required"
}
```

Supported severity levels are:

| Severity | Meaning |
|----------|---------|
| minor | Limited issue |
| major | Significant unresolved issue |
| critical | Fundamental validity or safety issue |

A critique MUST identify its target.

A critical safety issue MUST be eligible
for immediate escalation to emergency control.

### 18.4 Artifact Integrity

An implementation SHOULD preserve:

- Artifact identifiers.
- Source references.
- Author identifiers.
- Relevant assumptions.
- Verification status.
- Applicable usage restrictions.

Artifact exchange MUST NOT override
the Task Contract or Capability Lease.

---

## 19. Consensus and Evaluation

FSP uses the term consensus to describe
an evaluation result rather than a
distributed agreement algorithm.

### 19.1 Evaluation Status

| Status | Meaning |
|--------|---------|
| verified | Declared verification requirements are satisfied |
| conditional | Valid under stated conditions |
| disputed | Significant unresolved objections remain |
| insufficient | Evidence or verification is insufficient |
| rejected | Declared evaluation criteria are not satisfied |

### 19.2 Example Payload

```json
{
  "evaluation_id": "EVAL-001",
  "target_ids": [
    "H-001"
  ],
  "status": "conditional",
  "criteria": [
    "resource_accounting",
    "logical_consistency"
  ],
  "evidence_refs": [
    "K-001"
  ],
  "conditions": [
    "Communication costs must remain below the estimated resource savings."
  ],
  "unresolved_objections": [
    "C-001"
  ],
  "verifier_ids": [
    "VERIFY-001"
  ]
}
```

### 19.3 Evaluation Requirements

A verified outcome MUST satisfy the
verification requirements declared by
the Task Contract.

If independent verification is required,
the same Fish MUST NOT act as both the
sole claim producer and sole verifier.

Unresolved major or critical objections
MUST NOT be silently discarded.

A conditional outcome MUST identify
its applicable conditions.

An insufficient outcome MUST NOT be
promoted to verified merely because
multiple participants agree.

### 19.4 Agreement and Correctness

FSP MUST NOT interpret numerical
majority agreement as proof of correctness.

Self-reported confidence MUST NOT
substitute for evidence.

Separate Fish identifiers do not by
themselves establish source independence.

Structural validation can verify declared
evaluation records but cannot establish
the factual truth of every underlying claim.

---

## 20. Lifecycle State Model

### 20.1 Defined States

FSP defines ten lifecycle states.

| State | Description |
|-------|-------------|
| IDLE | Swarm record initialized |
| DISCOVERING | Capability discovery |
| NEGOTIATING | Participation negotiation |
| FORMED | Formation authorized |
| WORKING | Authorized task execution |
| EVALUATING | Result verification |
| STOPPING | Emergency termination |
| DISSOLVING | Resource release and termination confirmation |
| QUARANTINED | Operational integrity or termination unresolved |
| DISSOLVED | Verified terminal state |

### 20.2 State Diagram

```mermaid
stateDiagram-v2
    [*] --> IDLE

    IDLE --> DISCOVERING
    DISCOVERING --> NEGOTIATING
    NEGOTIATING --> FORMED
    FORMED --> WORKING
    WORKING --> EVALUATING

    EVALUATING --> WORKING: Revision authorized
    EVALUATING --> DISSOLVING

    IDLE --> STOPPING
    DISCOVERING --> STOPPING
    NEGOTIATING --> STOPPING
    FORMED --> STOPPING
    WORKING --> STOPPING
    EVALUATING --> STOPPING
    DISSOLVING --> STOPPING

    STOPPING --> DISSOLVING
    STOPPING --> QUARANTINED
    DISSOLVING --> QUARANTINED

    QUARANTINED --> DISSOLVING

    DISSOLVING --> DISSOLVED
    DISSOLVED --> [*]
```

### 20.3 Allowed State Transitions

| Current State | Allowed Next States |
|---------------|---------------------|
| IDLE | DISCOVERING, STOPPING |
| DISCOVERING | NEGOTIATING, STOPPING |
| NEGOTIATING | FORMED, STOPPING |
| FORMED | WORKING, STOPPING |
| WORKING | EVALUATING, STOPPING |
| EVALUATING | WORKING, DISSOLVING, STOPPING |
| STOPPING | DISSOLVING, QUARANTINED |
| DISSOLVING | DISSOLVED, QUARANTINED, STOPPING |
| QUARANTINED | DISSOLVING |
| DISSOLVED | None |

Any transition not explicitly allowed
by this table MUST be rejected.

Repeated delivery of an already processed
control message MAY be handled idempotently
without generating a new transition.

### 20.4 Transition Guards

| Transition | Required Condition |
|------------|--------------------|
| IDLE → DISCOVERING | Valid initialization |
| DISCOVERING → NEGOTIATING | Valid proposed Task Contract |
| NEGOTIATING → FORMED | Authorized Formation and leases |
| FORMED → WORKING | All operational constraints satisfied |
| WORKING → EVALUATING | Artifacts available for evaluation |
| EVALUATING → WORKING | Revision permitted within remaining bounds |
| EVALUATING → DISSOLVING | Evaluation phase completed |
| Any permitted state → STOPPING | Valid termination trigger |
| STOPPING → DISSOLVING | Required stop confirmations available |
| STOPPING → QUARANTINED | Stop confirmation incomplete |
| DISSOLVING → QUARANTINED | Termination or release unresolved |
| QUARANTINED → DISSOLVING | Recovery and termination evidence established |
| DISSOLVING → DISSOLVED | All dissolution conditions satisfied |

### 20.5 Terminal State

DISSOLVED is an irreversible terminal state.

A dissolved Swarm MUST NOT:

- Accept new operational participants.
- Activate Capability Leases.
- Resume reasoning.
- Reopen its Task Contract.
- Allocate new execution resources.
- Return to WORKING.

Historical records MAY remain accessible
under applicable retention policies.

---

## 21. Message-State Compatibility

Operational messages MUST be compatible
with the current lifecycle state.

| Message | Allowed State or Context |
|---------|--------------------------|
| beacon | Discovery context |
| swarm_request | DISCOVERING, NEGOTIATING |
| join | NEGOTIATING |
| decline | NEGOTIATING |
| formation | NEGOTIATING |
| knowledge | WORKING, EVALUATING |
| reasoning | WORKING |
| critique | WORKING, EVALUATING |
| consensus | EVALUATING |
| budget_update | FORMED through DISSOLVING, including QUARANTINED |
| heartbeat | Non-terminal established Swarm |
| leave | NEGOTIATING, FORMED, WORKING, EVALUATING |
| dissolve | EVALUATING, STOPPING, DISSOLVING, QUARANTINED |
| ack | Applicable non-terminal control context |
| quarantine | Established non-terminal Swarm |
| kill | Any non-terminal Swarm |

Message acceptance alone does not necessarily
cause a lifecycle transition.

Control and accounting messages received
during termination MUST NOT restart
ordinary task execution.

After DISSOLVED, an implementation MAY
record late or duplicate messages for auditing,
but MUST NOT apply them as operational commands.

---

## 22. Heartbeat

A heartbeat message reports participant status.

Example payload:

```json
{
  "fish_id": "REASON-001",
  "lease_id": "lease-001",
  "status": "working"
}
```

Example participant status values include:

- ready
- working
- evaluating
- stopping
- stopped
- unreachable
- unknown

A heartbeat MUST NOT:

- Extend a Capability Lease.
- Extend the Task Contract deadline.
- Grant additional resources.
- Establish new participation authority.

The absence of a heartbeat MUST NOT
be interpreted as confirmed termination.

---

## 23. Participant Departure

A Fish MAY request departure using
a leave message.

Example payload:

```json
{
  "fish_id": "REASON-001",
  "lease_id": "lease-001",
  "reason": "resource_limit"
}
```

After an authorized departure:

1. New work for the Fish MUST stop.
2. Its Capability Lease MUST become invalid.
3. Outstanding work MUST be reconciled.
4. Resource reservations MUST be reconciled.
5. Termination status MUST be recorded.

The Coordinator MUST evaluate whether
the remaining Formation still satisfies
the Task Contract.

If required capabilities or verification
roles are lost, the Swarm MUST terminate.

---

## 24. Emergency Termination

### 24.1 Termination Triggers

Emergency termination MUST be initiated
when any applicable condition holds:

- Human authorization is withdrawn.
- Task deadline expires.
- Mandatory resource limits are exhausted.
- A critical safety boundary is violated.
- Unauthorized execution is detected.
- An authorized kill message is received.
- Operational integrity cannot be established.

Normal task completion initiates ordinary
dissolution rather than emergency termination.

### 24.2 Kill Message

Example payload:

```json
{
  "scope": "swarm",
  "target_id": "swarm-001",
  "reason": "human_stop",
  "immediate": true,
  "human_approval_ref": "approval-stop-001"
}
```

Supported scopes:

| Scope | Meaning |
|-------|---------|
| swarm | Terminate the entire Swarm |
| fish | Terminate a specified participant |

The sender MUST possess applicable
termination authority.

A kill message MUST take priority
over ordinary collaboration.

### 24.3 Termination Processing

For a Swarm-wide kill:

1. Enter STOPPING when applicable.
2. Reject new ordinary work.
3. Invalidate operational Capability Leases.
4. Request termination of active operations.
5. Attempt isolation where required.
6. Record termination confirmations.
7. Proceed to DISSOLVING or QUARANTINED.

A valid kill received while already STOPPING
MUST be processed idempotently.

A valid kill received while QUARANTINED
MUST preserve termination restrictions.

### 24.4 Participant-Level Kill

A Fish-level kill MUST revoke the affected
participant's operational authority.

The Coordinator MUST evaluate the remaining
Formation before allowing continued operation.

If the remaining Formation is invalid,
the entire Swarm MUST enter termination.

### 24.5 Deadline Interaction

Expiration of ordinary Task Contract authority
MUST NOT disable authorized termination operations.

Termination, revocation, resource reconciliation,
and required audit operations MAY continue
under separate bounded control authority.

Such authority MUST NOT permit ordinary
reasoning or expansion of the original task.

---

## 25. Quarantine

Quarantine represents an operational
restriction resulting from unresolved
integrity or termination conditions.

### 25.1 Example Payload

```json
{
  "scope": "fish",
  "target_id": "REASON-001",
  "reason": "termination_unconfirmed",
  "restrictions": {
    "accept_new_tasks": false,
    "external_execution": false,
    "memory_sharing": false
  }
}
```

### 25.2 Quarantine Conditions

Quarantine MAY be initiated when:

- Termination cannot be confirmed.
- Resource accounting cannot be reconciled.
- A participant becomes unreachable.
- Unauthorized behavior is detected.
- Operational integrity becomes uncertain.

### 25.3 Quarantine Requirements

A quarantined participant MUST NOT receive
new ordinary operational authorization
within the affected Formation.

A quarantined Swarm MUST NOT return
directly to WORKING.

Recovery from Swarm-level quarantine
is restricted to termination and dissolution.

Quarantine MUST NOT be interpreted
as proof that remote execution has stopped.

Actual isolation requires trusted enforcement
outside the offline validation model.

---

## 26. Dissolution

### 26.1 Dissolve Message

Example payload:

```json
{
  "reason": "task_completed",
  "required_ack_from": [
    "SEARCH-001",
    "REASON-001",
    "VERIFY-001"
  ],
  "confirmation_deadline": "2026-12-14T00:01:00Z"
}
```

A dissolve message initiates or continues
the termination and release process.

It MUST NOT by itself establish DISSOLVED.

### 26.2 Acknowledgment

An ack message references a specific
protocol operation.

Example payload:

```json
{
  "ack_message_id": "msg-dissolve-001",
  "fish_id": "REASON-001",
  "lease_id": "lease-001",
  "status": "confirmed",
  "termination": {
    "execution_stopped": true,
    "lease_revoked_or_released": true,
    "temporary_access_revoked": true,
    "resources_released": true,
    "pending_tasks": 0
  }
}
```

Acknowledgment status values include:

| Status | Meaning |
|--------|---------|
| received | Message receipt acknowledged |
| confirmed | Referenced action reported complete |
| failed | Referenced action failed |
| unknown | Completion cannot be established |

A received acknowledgment MUST NOT
be interpreted as a confirmed termination.

### 26.3 Confirmation Requirements

The Coordinator MUST determine the required
confirmation set from authoritative
participant and lease records.

A dissolve message MUST NOT omit an
unresolved participant to obtain an
artificially complete termination result.

Dissolution confirmation MUST cover all
participants that received operational authority,
including departed or quarantined participants,
unless valid prior termination evidence exists.

### 26.4 Dissolution Conditions

Let F_authorized represent all participants
that received operational authority.

Let F_confirmed represent participants with
accepted termination confirmation records.

Verified dissolution requires:

$$
F_{authorized} \subseteq F_{confirmed}
$$

In addition:

- All operational leases are invalid.
- Temporary access permissions are revoked.
- Required termination confirmations exist.
- Pending task counts are zero.
- Resource reservations are reconciled.
- Required audit records are preserved.

### 26.5 Confirmation Timeout

If required termination confirmations
remain incomplete at the confirmation deadline,
the Swarm MUST NOT enter DISSOLVED.

The Swarm MUST enter or remain in QUARANTINED.

A timeout is not proof of termination.

### 26.6 Structural Confirmation Limitation

FSP v0.1 offline validators inspect
the presence and consistency of termination
confirmation records.

They do not independently prove that
remote computation has physically stopped.

Operational confirmation requires trusted
runtime evidence.

---

## 27. Human Sovereignty

The following authority hierarchy applies.

```text
Human Authorization
        |
        v
Task Contract
        |
        v
Authorized Coordinator
        |
        v
Formation
        |
        v
Capability Lease
        |
        v
Authorized Operation
```

Lower-level authority MUST NOT exceed
higher-level authority.

A Coordinator MUST NOT:

- Rewrite the original purpose without approval.
- Extend the Task Contract autonomously.
- Increase the authorized total resource budget.
- Override valid human termination instructions.
- Convert a temporary Swarm into a permanent entity.

A Fish MUST NOT:

- Grant itself additional permissions.
- Create unauthorized sub-swarms.
- Transfer its lease to an unauthorized participant.
- Continue ordinary execution after lease expiration.
- Reactivate a dissolved Swarm.

Human authorization MAY be represented
through preapproved, explicitly bounded policies.

Such policies MUST remain revocable.

---

## 28. Error Model

FSP defines standardized error codes
for structural and semantic validation.

| Error Code | Meaning |
|------------|---------|
| FSP-E001 | Invalid protocol identifier |
| FSP-E002 | Unsupported protocol version |
| FSP-E003 | Invalid packet structure |
| FSP-E004 | Unknown message type |
| FSP-E005 | Duplicate message conflict |
| FSP-E006 | Expired message |
| FSP-E007 | Invalid timestamp |
| FSP-E008 | Missing authorization |
| FSP-E009 | Unauthorized sender |
| FSP-E010 | Invalid lifecycle transition |
| FSP-E011 | Resource budget exceeded |
| FSP-E012 | Invalid Capability Lease |
| FSP-E013 | Expired Capability Lease |
| FSP-E014 | Permission escalation |
| FSP-E015 | Unauthorized participation |
| FSP-E016 | Invalid Formation |
| FSP-E017 | Required role missing |
| FSP-E018 | Invalid topology reference |
| FSP-E019 | Task deadline exceeded |
| FSP-E020 | Termination unconfirmed |
| FSP-E021 | Resource release unconfirmed |
| FSP-E022 | Dissolved Swarm reactivation |
| FSP-E023 | Incomplete verification |
| FSP-E024 | Invalid acknowledgment |
| FSP-E025 | Quarantine restriction violation |
| FSP-E026 | Unknown mandatory resource usage |
| FSP-E027 | Unsupported delegation |

### 28.1 Example Validation Result

```json
{
  "valid": false,
  "error_code": "FSP-E011",
  "message": "Formation resource allocation exceeds the authorized RP budget.",
  "context": {
    "swarm_id": "swarm-001",
    "resource": "rp",
    "authorized": 100,
    "allocated": 120
  }
}
```

Validation errors SHOULD contain sufficient
information to identify the violated constraint.

Errors MUST NOT disclose unauthorized
credentials or private memory.

---

## 29. Security Considerations

FSP v0.1 defines structural requirements
rather than a complete security implementation.

Production deployments require mechanisms for:

- Participant authentication.
- Message integrity.
- Replay protection.
- Credential management.
- Authorization verification.
- Lease issuance and revocation.
- Resource enforcement.
- Clock uncertainty management.
- Isolation.
- Durable terminal-state records.
- Trusted termination evidence.

### 29.1 Replay Protection

Message identifiers and TTL provide
structural support for replay prevention.

They are not sufficient to prevent
authenticated or unauthenticated replay attacks.

Production implementations require trusted
message integrity and replay tracking.

### 29.2 Authorization Integrity

A participant MUST NOT be trusted merely
because it declares an approved identifier.

Authorization records require verification
against a trusted authority.

### 29.3 Resource Enforcement

A declared resource budget does not
physically constrain computation.

Production enforcement requires suitable
runtime monitoring and control mechanisms.

### 29.4 Distributed Failure

Network partitions and remote failures
may prevent immediate termination confirmation.

The protocol MUST preserve uncertainty
rather than fabricate successful termination.

### 29.5 Persistent Terminal Records

Production implementations MUST retain
sufficient terminal-state information
to prevent reuse of dissolved Swarm identifiers.

Deleting a terminal-state record MUST NOT
silently restore operational authority.

---

## 30. Privacy and Information Boundaries

Fish SHOULD disclose only the information
necessary for capability discovery and
authorized collaboration.

Private memory MUST NOT be exposed
through unrestricted Beacon messages.

Knowledge transfer MUST respect:

- Task permissions.
- Capability Lease permissions.
- Source usage restrictions.
- Applicable retention policies.

A dissolved Swarm MAY preserve authorized
audit artifacts.

Dissolution MUST NOT be interpreted
as automatic permission to retain
all exchanged information.

Persistent storage and deletion policies
remain implementation responsibilities.

---

## 31. Fish Network Model

FSP recognizes a conceptual multi-tier
capability network.

| Tier | Environment |
|------|-------------|
| Pocket Fish | Personal devices |
| Home Fish | Private local computing |
| Community Fish | Shared organizational resources |
| Cloud Fish | Remote computational services |

A Swarm MAY include capabilities from
multiple tiers.

Cross-tier communication MUST remain
within the Task Contract.

Local operation SHOULD be preferred
when it is sufficient for the task.

Escalation to another tier MUST NOT
implicitly expand data-sharing permissions
or resource budgets.

FSP does not require permanent cloud connectivity.

---

## 32. Offline Validation Model

The initial reference implementation
validates protocol structures without
initiating actual AI execution.

### 32.1 Validation Layers

```text
L0: JSON Parsing
        |
        v
L1: JSON Schema Validation
        |
        v
L2: Identifier and Reference Validation
        |
        v
L3: Temporal and Authorization Validation
        |
        v
L4: Budget and Permission Validation
        |
        v
L5: Lifecycle Validation
        |
        v
L6: Dissolution Validation
```

### 32.2 Schema Validation

JSON Schema validation SHOULD use
JSON Schema Draft 2020-12.

Schemas MUST define required fields,
supported types, and structural constraints.

Schema validation alone cannot establish:

- Cross-document reference integrity.
- Aggregate resource limits.
- Historical state transitions.
- Lease inheritance.
- Human authorization authenticity.
- Actual execution termination.

These require additional semantic checks
or trusted runtime evidence.

### 32.3 Semantic Validation Context

Offline lifecycle validation requires
an explicit simulation context.

Example conceptual structure:

```json
{
  "scenario_id": "scenario-001",
  "expected_result": "pass",
  "initial_state": "IDLE",
  "authorizations": [
    {
      "approval_id": "approval-001",
      "swarm_id": "swarm-001",
      "task_id": "task-001",
      "status": "approved",
      "valid_from": "2026-12-14T00:00:00Z",
      "expires_at": "2026-12-14T00:00:30Z"
    }
  ],
  "leases": [],
  "events": []
}
```

Authorization records in test scenarios
represent simulated trust decisions.

They MUST NOT be represented as
authenticated real-world approvals.

### 32.4 Lifecycle Event Records

Lifecycle scenarios SHOULD contain
ordered event records.

Example transition event:

```json
{
  "event_id": "event-001",
  "event_type": "transition",
  "timestamp": "2026-12-14T00:00:00Z",
  "from_state": "IDLE",
  "to_state": "DISCOVERING"
}
```

Example packet event:

```json
{
  "event_id": "event-002",
  "event_type": "packet",
  "timestamp": "2026-12-14T00:00:01Z",
  "packet": {
    "protocol": "FSP",
    "version": "0.1",
    "message_id": "msg-beacon-001",
    "swarm_id": null,
    "task_id": null,
    "sender_id": "RTL-001",
    "type": "beacon",
    "timestamp": "2026-12-14T00:00:00Z",
    "ttl_seconds": 60,
    "payload": {
      "fish_id": "RTL-001",
      "roles": [
        "reason"
      ],
      "capabilities": [
        "structural_analysis"
      ],
      "availability": "approval_required"
    }
  }
}
```

Event timestamps MUST be non-decreasing
within an ordered lifecycle scenario.

Packet events MUST be validated against
their corresponding event timestamps.

A validator MUST NOT use the expected_result
field to determine actual protocol validity.

Expected results are used only for
test outcome comparison.

### 32.5 State Persistence

A validator MUST maintain sufficient
scenario state to detect:

- Invalid state transitions.
- Duplicate participant registration.
- Unauthorized participation.
- Expired leases.
- Aggregate budget violations.
- Incomplete termination.
- Reactivation after dissolution.

A stateless packet validator is insufficient
for lifecycle conformance.

---

## 33. Conformance Profiles

FSP v0.1 defines two offline conformance profiles.

### 33.1 FSP-Structural

An implementation satisfies this profile
when it validates:

- Packet envelopes.
- Supported message types.
- Payload structures.
- Formation structures.
- Capability Lease structures.

### 33.2 FSP-Lifecycle

An implementation satisfies this profile
when it satisfies FSP-Structural and additionally
validates:

- Authorization references in simulation context.
- Participant registration.
- Lease validity.
- Permission containment.
- Temporal constraints.
- Aggregate resource budgets.
- Lifecycle transitions.
- Termination confirmation records.
- Terminal-state protection.

### 33.3 Operational Conformance

Operational conformance is not defined
by FSP v0.1.

Neither offline conformance profile
establishes production-level security,
interoperability, or physical enforcement.

---

## 34. Reference Validation Fixtures

The reference repository defines the
following planned test fixtures.

| File | Expected Result |
|------|-----------------|
| beacon.json | PASS |
| swarm-request.json | PASS |
| capability-lease.json | PASS |
| formation.json | PASS |
| full-lifecycle.json | PASS |
| budget-violation.json | REJECT |
| unauthorized-join.json | REJECT |
| expired-lease.json | REJECT |
| emergency-stop.json | PASS |
| invalid-reactivation.json | REJECT |

Standalone object fixtures establish
structural validity only.

Lifecycle scenarios establish the applicable
simulated semantic validity.

A successful negative test means that
the validator correctly rejected an
invalid protocol scenario.

It does not mean the invalid scenario
was accepted.

---

## 35. Minimum Test Requirements

The reference test suite SHOULD cover:

| Test ID | Validation Target |
|---------|-------------------|
| T001 | Valid packet envelope |
| T002 | Invalid protocol identifier |
| T003 | Unsupported message type |
| T004 | Expired message |
| T005 | Valid Capability Lease |
| T006 | Expired Capability Lease |
| T007 | Permission escalation |
| T008 | Unauthorized participant |
| T009 | Duplicate participant |
| T010 | Participant count violation |
| T011 | Aggregate RP budget violation |
| T012 | Aggregate token budget violation |
| T013 | Aggregate energy budget violation |
| T014 | Invalid topology reference |
| T015 | Missing required role |
| T016 | Valid lifecycle |
| T017 | Invalid state transition |
| T018 | Emergency termination |
| T019 | Incomplete termination confirmation |
| T020 | Quarantine restrictions |
| T021 | Dissolved Swarm reactivation |
| T022 | Duplicate resource update |
| T023 | Lease beyond parent deadline |
| T024 | Incomplete verification |
| T025 | Unknown mandatory resource usage |
| T026 | Unsupported delegation |

Test execution MUST NOT require actual
AI models or external AI service calls
for the offline conformance profiles.

---

## 36. Reference Repository

```text
fish-swarm-protocol/
├── README.md
├── specs/
│   └── fsp-v0.1.md
├── schemas/
│   ├── packet.schema.json
│   ├── formation.schema.json
│   └── capability-lease.schema.json
├── examples/
│   ├── beacon.json
│   ├── swarm-request.json
│   ├── capability-lease.json
│   ├── formation.json
│   ├── full-lifecycle.json
│   ├── budget-violation.json
│   ├── unauthorized-join.json
│   ├── expired-lease.json
│   ├── emergency-stop.json
│   └── invalid-reactivation.json
├── scripts/
│   └── validate.py
├── tests/
│   └── test_lifecycle.py
├── .github/
│   └── workflows/
│       └── validate.yml
└── CHANGELOG.md
```

---

## 37. External Protocol Relationships

| Protocol | Proposed Relationship |
|----------|-----------------------|
| A2A | Agent communication and task coordination |
| MCP | External tool and resource access |
| FSOSP | Safety and human sovereignty |
| RTL | Reasoning topology selection |
| RRG | Resource governance |
| RRAP | Resource accounting |
| RZIP | Reasoning structure reuse |
| Structural DNA | Artifact identity and lineage |
| QRS | Question evaluation |
| PRP | Structured collaboration artifacts |
| RCV Ledger | Reasoning and value circulation |
| Kazene Royalty OS | Knowledge attribution and value redistribution |

These relationships are conceptual.

FSP v0.1 does not require these protocols
for standalone offline validation.

No formal interoperability claim is made.

---

## 38. Future Extensions

Future versions MAY investigate:

### v0.2 — Formation Engine

- Resource-aware participant selection.
- Formation optimization.
- Reasoning topology evaluation.

### v0.3 — Trust and Security

- Cryptographically protected messages.
- Authenticated Capability Leases.
- Trusted revocation.
- Replay protection.
- Durable termination evidence.

### v0.4 — Interoperability

- A2A adapters.
- MCP adapters.
- Local model integrations.

### v0.5 — Fish Net

- Multi-tier capability discovery.
- Distributed resource coordination.
- Cross-network Formation.
- Fault-tolerant dissolution.

### v1.0 — Validated Infrastructure

- Operational conformance profiles.
- Measured resource efficiency.
- Interoperability testing.
- Distributed enforcement evaluation.

Future extensions MUST preserve
human sovereignty and explicit
operational boundaries.

---

## 39. Open Research Problems

The following problems remain unresolved:

1. Optimal Swarm size under finite budgets.
2. Coordination overhead measurement.
3. Cross-model verification independence.
4. Reasoning topology optimization.
5. Portable resource accounting units.
6. Distributed Capability Lease enforcement.
7. Termination verification across network failures.
8. Reliable accounting under incomplete telemetry.
9. Privacy-preserving capability discovery.
10. Evaluation of temporary intelligence formation.

FSP v0.1 defines a foundation for
investigating these problems.

It does not claim to have solved them.

---

## 40. Final Design Principle

FSP does not define intelligence as
a permanently active computational entity.

It defines a protocol for the temporary
coordination of distributed capabilities.

```text
Discover
    |
Negotiate
    |
Authorize
    |
Form
    |
Reason
    |
Verify
    |
Dissolve
    |
Release
```

A question initiates a formation.

A contract defines its boundaries.

A lease grants temporary authority.

A budget constrains its activity.

Evidence determines its evaluation.

Dissolution terminates its authority.

The network remains.

The Swarm does not.

**Intelligence as Formation, Not Accumulation.**

---

End of Specification

Fish Swarm Protocol (FSP)

Protocol Version 0.1
Specification Release v0.1.0

Kazene Research Institute
