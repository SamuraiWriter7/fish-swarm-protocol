# Fish Swarm Protocol (FSP)

> Intelligence should not always be active.
> It should form when needed, work within boundaries,
> and dissolve when its mission is complete.

**Version:** v0.1.0  
**Status:** Experimental Specification  
**Project Type:** Distributed AI Coordination Protocol  
**Research Ecosystem:** Kazene Research Institute

---

## 1. Overview

Fish Swarm Protocol (FSP) is an experimental protocol
for discovering, forming, coordinating, verifying,
and dissolving temporary AI agent swarms under human
authorization and finite resource budgets.

FSP does not aim to create a permanently active
superintelligence.

Instead, it explores an alternative architecture
in which distributed intelligence is assembled
temporarily according to the requirements of a task.

The fundamental principle is:

**Intelligence as Formation, Not Accumulation.**

FSP treats intelligence as a temporary configuration
of distributed capabilities rather than a permanently
centralized computational entity.

---

## 2. Motivation

Conventional AI development tends to emphasize:

- Larger models
- Greater computational capacity
- Increased knowledge accumulation
- Persistent availability
- Higher benchmark performance

However, practical intelligence must operate within
finite environmental and organizational constraints.

These constraints include:

- Energy
- Computation
- Time
- Financial resources
- Human authorization
- Information access
- Execution authority

FSP investigates whether intelligence can be
organized dynamically within these boundaries.

Rather than asking:

> How large can an AI become?

FSP asks:

> What configuration of intelligence is sufficient
> for the current task?

---

## 3. Core Concept

A Fish represents an independently addressable
AI capability provider.

A Swarm represents a temporary, authorized
configuration of multiple Fish.

A Formation represents the assigned roles,
communication topology, resource allocations,
and operational boundaries of a Swarm.

```text
Human Question
      |
      v
Capability Discovery
      |
      v
Swarm Request
      |
      v
Participation Negotiation
      |
      v
Authorized Formation
      |
      v
Collaborative Reasoning
      |
      v
Evidence-Based Evaluation
      |
      v
Dissolution
      |
      v
Resource Release
```

A Swarm is not intended to become a permanently
autonomous entity.

Its operational authority is limited by the
original task contract.

---

## 4. Design Principles

FSP defines twelve foundational design principles.

| ID | Principle | Description |
|----|-----------|-------------|
| P01 | Human Sovereignty | Operational authority originates from human authorization. |
| P02 | Question-Centered Formation | Swarms are formed around explicit tasks or questions. |
| P03 | Capability Discovery | Capabilities are discovered before they are used. |
| P04 | Explicit Authorization | Discovery does not imply permission to execute. |
| P05 | Finite Resources | Every Swarm operates within bounded resource budgets. |
| P06 | Temporal Boundaries | Operational authority expires at a defined deadline. |
| P07 | Least Privilege | Each Fish receives only the permissions required for its role. |
| P08 | Structural Collaboration | Agents exchange structured, verifiable artifacts. |
| P09 | Evidence-Based Evaluation | Agreement alone does not establish correctness. |
| P10 | Emergency Control | Stop commands take priority over ordinary reasoning. |
| P11 | Verified Dissolution | Termination requests must be distinguished from confirmed termination. |
| P12 | Resource Release | Temporary permissions and resources must be released after completion. |

---

## 5. Architectural Layers

FSP is designed as a coordination layer above
existing communication and tool-access mechanisms.

```text
+-----------------------------------------+
| Human Sovereignty                       |
+-----------------------------------------+
| L4: FSOSP                               |
| Safety and Governance Principles        |
+-----------------------------------------+
| L3: Fish OS / RTL                       |
| Formation and Reasoning Topology        |
+-----------------------------------------+
| L2: Fish Swarm Protocol                 |
| Lifecycle and Resource Coordination     |
+-----------------------------------------+
| L1: A2A / MCP                           |
| Agent Communication and Tool Access     |
+-----------------------------------------+
| L0: Network                             |
| Physical and Logical Connectivity       |
+-----------------------------------------+
```

| Layer | Responsibility |
|-------|----------------|
| L4 | Safety, governance, and human authority |
| L3 | Agent selection and reasoning topology |
| L2 | Swarm contracts and lifecycle management |
| L1 | Agent communication and resource access |
| L0 | Network connectivity |

This architecture is conceptual.

FSP does not replace A2A or MCP and does not
currently implement adapters for either protocol.

---

## 6. Fish Roles

A Fish may provide one or more capabilities.

Example roles include:

| Role | Responsibility |
|------|----------------|
| Personal Fish | Human intent and task coordination |
| Memory Fish | Authorized knowledge retrieval |
| Search Fish | External information discovery |
| Reasoning Fish | Hypothesis and structure generation |
| Verification Fish | Evidence evaluation and criticism |
| Specialist Fish | Domain-specific analysis |
| Safety Fish | Boundary and permission monitoring |
| Accounting Fish | Resource consumption monitoring |

These roles are illustrative rather than exhaustive.

A Fish may operate locally or remotely.

Capability availability does not automatically
grant operational authority.

---

## 7. Protocol Lifecycle

FSP defines a bounded Swarm lifecycle.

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
    DISSOLVING --> DISSOLVED: Verified termination

    IDLE --> STOPPING
    DISCOVERING --> STOPPING
    NEGOTIATING --> STOPPING
    FORMED --> STOPPING
    WORKING --> STOPPING
    EVALUATING --> STOPPING
    DISSOLVING --> STOPPING

    STOPPING --> DISSOLVING: Stop confirmed
    STOPPING --> QUARANTINED: Stop unconfirmed
    DISSOLVING --> QUARANTINED: Incomplete termination
    QUARANTINED --> DISSOLVING: Recovery verified

    DISSOLVED --> [*]
```

### Lifecycle States

| State | Description |
|-------|-------------|
| IDLE | No active Swarm formation |
| DISCOVERING | Available capabilities are being discovered |
| NEGOTIATING | Participation conditions are being negotiated |
| FORMED | Formation and authorization are established |
| WORKING | Authorized collaborative reasoning is active |
| EVALUATING | Results are being evaluated |
| STOPPING | Emergency termination is in progress |
| DISSOLVING | Permissions and resources are being released |
| QUARANTINED | Termination or operational integrity cannot be confirmed |
| DISSOLVED | Swarm termination has been verified |

A dissolved Swarm MUST NOT be reactivated
under the same Swarm identifier.

A new mission requires a new Swarm identifier
and renewed authorization.

---

## 8. Protocol Messages

FSP defines seven primary communication stages.

| Stage | Message Types |
|-------|---------------|
| Discovery | beacon |
| Recruitment | swarm_request |
| Negotiation | join, decline |
| Formation | formation |
| Collaboration | knowledge, reasoning, critique |
| Evaluation | consensus |
| Dissolution | dissolve, ack |

Independent control messages include:

| Message | Purpose |
|---------|---------|
| budget_update | Update resource accounting information |
| heartbeat | Report operational status |
| leave | Request individual departure |
| quarantine | Restrict an anomalous participant |
| kill | Initiate emergency termination |

Control messages do not grant additional authority
unless explicitly authorized by the task contract.

A kill message represents a termination request,
not proof of successful termination.

---

## 9. Common Packet Envelope

Every FSP packet uses a common structured envelope.

Example:

```json
{
  "protocol": "FSP",
  "version": "0.1",
  "message_id": "msg-0001",
  "swarm_id": "swarm-001",
  "task_id": "task-001",
  "sender_id": "REASON-001",
  "type": "reasoning",
  "timestamp": "2026-12-14T00:00:00Z",
  "ttl_seconds": 60,
  "payload": {
    "hypothesis_id": "H-001",
    "hypothesis": "Temporary formation may reduce idle resource consumption.",
    "evidence_refs": [],
    "status": "unverified",
    "verification_required": true
  }
}
```

Discovery messages may exist before a specific
Swarm or task has been established.

The detailed schema defines which identifiers
are required for each message type.

### Temporal Boundaries

FSP distinguishes between:

- Message TTL
- Task deadline
- Capability Lease expiration
- Termination confirmation timeout

A valid message does not automatically imply
a valid operational contract.

Expired messages and expired operational permissions
MUST NOT authorize new activity.

---

## 10. Capability Discovery

Fish announce available capabilities using
Beacon messages.

A Beacon may describe:

- Fish identity
- Supported roles
- Available capabilities
- Operational availability
- Estimated resource requirements
- Memory access restrictions
- Execution authority
- Communication endpoint metadata

A Beacon advertises capabilities.

It does not transfer model weights, private memory,
credentials, or unrestricted execution authority.

Discovery is not authorization.

---

## 11. Swarm Request

A Swarm Request defines the proposed activity contract.

Example payload:

```json
{
  "purpose": "AI architecture analysis",
  "required_roles": [
    "search",
    "reason",
    "verify"
  ],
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
  "human_approval_ref": "approval-001"
}
```

The contract defines:

- What the Swarm may do
- Which capabilities may participate
- How much resource consumption is permitted
- Which permissions may be granted
- When operational authority expires

Participation negotiation alone does not authorize
a Fish to begin execution.

---

## 12. Capability Lease

FSP introduces the concept of a Capability Lease.

A Capability Lease represents a temporary grant
of authority to use specified capabilities within
a defined task boundary.

Example:

```json
{
  "lease_id": "lease-001",
  "swarm_id": "swarm-001",
  "fish_id": "REASON-001",
  "capabilities": [
    "structural_analysis"
  ],
  "valid_from": "2026-12-14T00:00:00Z",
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

A Capability Lease:

- Is restricted to a specific Swarm.
- Is restricted to a specific Fish.
- Grants only explicitly specified capabilities.
- Has a finite validity period.
- Cannot exceed the parent task permissions.
- Cannot exceed the parent resource budget.
- Cannot outlive the parent task authorization.
- Must be revocable.
- Does not permit unauthorized delegation.

FSP separates capability ownership from
temporary capability usage.

---

## 13. Resource Budget Model

Let a Swarm consist of a finite set of Fish:

$$
S = \{f_1, f_2, \ldots, f_n\}
$$

The number of participating agents is bounded:

$$
n \leq N_{\max}
$$

The allocated reasoning budget must satisfy:

$$
\sum_{i=1}^{n} r_i
+ r_{\mathrm{overhead}}
\leq B_{RP}
$$

The allocated energy budget must satisfy:

$$
\sum_{i=1}^{n} e_i
+ e_{\mathrm{overhead}}
\leq B_{Wh}
$$

Where:

| Symbol | Meaning |
|--------|---------|
| n | Number of participating Fish |
| N_max | Maximum permitted participants |
| r_i | Reasoning budget allocated to Fish i |
| e_i | Energy budget allocated to Fish i |
| B_RP | Total reasoning budget |
| B_Wh | Total energy budget |
| overhead | Communication and coordination allocations |

For each resource dimension, total consumption
and outstanding reservations must remain
within the authorized budget.

$$
C_d + R_d \leq B_d
$$

Where:

- C_d is recorded consumption.
- R_d is reserved but unconsumed capacity.
- B_d is the authorized budget.

Resource dimensions may include:

- Reasoning Points (RP)
- Tokens
- Energy (Wh)
- Execution time
- Monetary cost
- Concurrent agent count

Different resource units MUST NOT be directly
combined without an explicit conversion profile.

RP is an abstract accounting unit and is not
assumed to correspond to measured energy,
tokens, or monetary cost.

---

## 14. Formation Model

A Formation defines the temporary operational
structure of a Swarm.

Example:

```text
                  Human Intent
                       |
                Personal Fish
                       |
         +-------------+-------------+
         |             |             |
    Memory Fish   Search Fish   Reasoning Fish
         |             |             |
         +-------------+-------------+
                       |
               Verification Fish
                       |
                Evaluated Result
```

FSP supports conceptual formation patterns such as:

- Sequential
- Parallel
- Hierarchical
- Mesh
- Verification-centered
- Hybrid

FSP defines the operational boundaries of
these formations.

The selection and optimization of reasoning
topologies may be delegated to an external
formation engine, such as RTL.

---

## 15. Structured Collaboration

Fish exchange explicit and verifiable artifacts
rather than unrestricted internal reasoning traces.

Supported artifact concepts include:

- Observations
- Hypotheses
- Evidence references
- Assumptions
- Constraints
- Counterexamples
- Critiques
- Verification requests
- Evaluation results

Example reasoning artifact:

```json
{
  "hypothesis_id": "H-001",
  "hypothesis": "Temporary Swarm formation may reduce idle energy consumption.",
  "evidence_refs": [],
  "assumptions": [
    "Equivalent task quality"
  ],
  "status": "unverified",
  "verification_required": true
}
```

Example critique artifact:

```json
{
  "target_id": "H-001",
  "issue": "Communication and coordination costs are not included.",
  "severity": "major",
  "status": "revision_required"
}
```

FSP does not require access to private model
chain-of-thought or hidden internal computation.

The protocol operates on externally available
and explicitly exchangeable artifacts.

---

## 16. Consensus and Evaluation

FSP does not define correctness as majority agreement.

Multiple agents may reproduce the same error,
particularly when they share models, training data,
information sources, or assumptions.

Evaluation outcomes are classified as follows:

| Status | Meaning |
|--------|---------|
| verified | Defined verification requirements are satisfied |
| conditional | Valid under explicitly stated conditions |
| disputed | Significant unresolved objections remain |
| insufficient | Available evidence is insufficient |
| rejected | The claim failed the defined evaluation criteria |

A verified result is valid relative to its declared
verification criteria.

It is not a guarantee of universal correctness.

Self-reported confidence is not sufficient
to establish validity.

Relevant evaluation factors include:

- Evidence quality
- Source independence
- Logical consistency
- Assumption transparency
- Counterexample resistance
- Verification coverage

Minority objections must remain representable.

---

## 17. Termination and Dissolution

A Swarm MUST initiate termination when:

- Its mission is completed.
- Its authorized deadline expires.
- An applicable resource limit is exhausted.
- Human authorization is withdrawn.
- A valid emergency stop is received.
- Continued operation violates its safety boundaries.

Dissolution includes:

1. Stop accepting new work.
2. Terminate or cancel active tasks.
3. Revoke temporary Capability Leases.
4. Revoke temporary access permissions.
5. Reconcile resource accounting records.
6. Preserve authorized audit artifacts.
7. Confirm participant termination.
8. Confirm resource release.
9. Mark the Swarm as dissolved.

A termination request alone does not constitute
successful dissolution.

If termination cannot be confirmed, the affected
Swarm or Fish must be treated as quarantined
or unresolved.

Quarantine is a control state and does not by
itself prove that remote computation has stopped.

---

## 18. Fish Network Architecture

FSP supports a conceptual distributed
intelligence network called Fish Net.

```text
Pocket Fish
    |
    v
Home Fish
    |
    v
Community Fish
    |
    v
Cloud Fish
```

### Pocket Fish

Personal devices and lightweight local intelligence.

### Home Fish

Private knowledge repositories and local
computational resources.

### Community Fish

Shared research and organizational capabilities.

### Cloud Fish

Remote specialist models and advanced
computational resources.

### Burst Intelligence

Temporary assembly of capabilities from
one or more network tiers.

The preferred design strategy is to use
the smallest sufficient authorized formation.

Escalation to additional network tiers requires
appropriate permissions and available resources.

---

## 19. Emergency Control

Emergency control has priority over ordinary
collaboration and evaluation.

The protocol distinguishes between:

```text
Stop Requested
      |
      v
Authorization Revoked
      |
      v
Termination Attempted
      |
      +----------------------+
      |                      |
      v                      v
Stop Confirmed         Stop Unconfirmed
      |                      |
      v                      v
Dissolution            Quarantine
```

A Swarm MUST NOT claim successful termination
without the required confirmation records.

FSP v0.1 defines these requirements at the
specification and validation level.

Actual distributed enforcement requires
additional trusted runtime mechanisms.

---

## 20. Security Considerations

A production implementation would require:

- Agent authentication
- Message integrity protection
- Replay protection
- Authorization verification
- Secure Capability Lease issuance
- Permission revocation
- Clock synchronization or bounded clock uncertainty
- Resource monitoring
- Isolation mechanisms
- Persistent termination records
- Trusted audit evidence
- Failure recovery mechanisms

FSP v0.1 does not provide these runtime
security mechanisms.

A syntactically valid approval reference
does not constitute verified human authorization.

Schema validation alone does not establish
operational safety or security.

---

## 21. Repository Structure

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

This is the planned repository structure
for the v0.1.0 release.

---

## 22. Validation Strategy

The initial implementation is intended to
validate protocol structures offline.

| Validation Target | Expected Behavior |
|-------------------|-------------------|
| Valid Beacon | PASS |
| Valid Swarm Request | PASS |
| Authorized Capability Lease | PASS |
| Valid Formation | PASS |
| Complete Swarm Lifecycle | PASS |
| Budget Violation | REJECT |
| Unauthorized Participation | REJECT |
| Expired Capability Lease | REJECT |
| Emergency Stop Sequence | PASS |
| Reactivation of Dissolved Swarm | REJECT |

Validation includes:

- JSON Schema validation
- Required identifier checks
- Message type validation
- Timestamp and TTL checks
- Resource budget consistency
- Capability Lease boundaries
- Permission inheritance
- State transition validation
- Dissolution confirmation
- Terminal state protection

PASS and REJECT describe expected outcomes
for the planned validation fixtures.

They do not represent completed test results.

---

## 23. Local Validation

The planned reference validator uses Python
and JSON Schema.

After the validation files have been implemented:

```bash
python -m pip install jsonschema
python scripts/validate.py
python -m unittest discover -s tests -v
```

GitHub Actions will be used to automate
schema and lifecycle validation.

No AI API keys or external AI services
are required for the initial offline tests.

---

## 24. Relationship to Existing Protocols

FSP is designed to complement existing
communication and structural research protocols.

| Protocol | Potential Relationship |
|----------|------------------------|
| MCP | External tools and knowledge resources |
| A2A | Agent communication and task coordination |
| FSOSP | Fish Swarm safety and governance |
| RTL | Reasoning topology design |
| RRG | Reasoning resource governance |
| RRAP | Reasoning resource accounting |
| RZIP | Reasoning structure reuse |
| Structural DNA | Structural identity and lineage |
| QRS | Question evaluation |
| PRP | Structured reasoning artifacts |
| RCV Ledger | Reasoning and value circulation |
| Kazene Royalty OS | Attribution and value redistribution |
| Zero-Type AI | Necessary and sufficient intelligence |

These relationships are architectural proposals.

Formal interoperability and compatibility
have not yet been established.

FSP does not require every related protocol
to be implemented.

---

## 25. Non-Goals

FSP v0.1 does not attempt to:

- Create artificial consciousness.
- Create a permanently autonomous superintelligence.
- Replace existing AI models.
- Replace A2A or MCP.
- Transfer private model reasoning.
- Implement unrestricted recursive delegation.
- Implement real-time distributed consensus.
- Provide autonomous financial settlement.
- Guarantee factual correctness.
- Guarantee distributed termination.
- Demonstrate superior AI performance.
- Demonstrate measured energy savings.

The initial objective is to establish
a minimal, inspectable protocol foundation.

---

## 26. Research Questions

FSP is intended to support investigation
of the following questions.

### RQ1: Formation Efficiency

Can temporary agent formations achieve
comparable task quality with lower total
resource consumption than persistent systems?

### RQ2: Topology Efficiency

Which reasoning topologies are most effective
under finite resource constraints?

### RQ3: Coordination Overhead

At what point does Swarm coordination consume
more resources than it saves?

### RQ4: Verification Quality

Can independent verification capabilities
improve reliability without excessive overhead?

### RQ5: Temporal Intelligence

Can intelligence be assembled, utilized,
and dissolved without unnecessary persistence?

### RQ6: Human Sovereignty

Can distributed intelligence remain within
explicit human-defined operational boundaries?

### RQ7: Dissolution Integrity

How can termination and resource release
be reliably verified in distributed environments?

These questions remain open research problems.

FSP v0.1 provides a structural foundation
for future experiments rather than answers
to these questions.

---

## 27. Roadmap

| Version | Research Focus |
|---------|----------------|
| v0.1 | Protocol Foundation |
| v0.2 | Formation Engine |
| v0.3 | Trust and Security |
| v0.4 | A2A and MCP Interoperability |
| v0.5 | Multi-Tier Fish Network |
| v1.0 | Validated Distributed Intelligence Infrastructure |

Future versions may introduce:

- Dynamic agent selection
- Resource-aware formation optimization
- Cryptographic Capability Leases
- Distributed termination verification
- Reasoning topology evaluation
- Local and cloud coordination
- Cross-protocol resource accounting

The roadmap is provisional and subject
to experimental findings.

---

## 28. Specification Status

FSP v0.1.0 is an experimental protocol specification.

It is not an established industry standard
or a production-ready communication system.

The current scope is limited to:

- Protocol design
- Structured message definitions
- Capability Lease modeling
- Resource budget constraints
- Lifecycle modeling
- Offline validation

Performance, interoperability, security,
and distributed enforcement remain unverified.

---

## 29. Research Ecosystem

Fish Swarm Protocol is proposed as part
of the Kazene Research Institute ecosystem.

The broader research direction includes:

- Distributed intelligence
- Reasoning resource governance
- Human-centered AI coordination
- Structural knowledge systems
- Temporary intelligence formation
- Sustainable AI infrastructure

FSP explores intelligence as an adaptive
formation of distributed capabilities.

---

## 30. Design Philosophy

The future of intelligence may not depend
exclusively on larger models.

It may also depend on the ability to discover,
combine, constrain, verify, and release
distributed capabilities.

```text
Centralized Intelligence:

    Accumulate
        |
        v
    Expand
        |
        v
    Maintain


Swarm Intelligence:

    Discover
        |
        v
    Form
        |
        v
    Reason
        |
        v
    Verify
        |
        v
    Dissolve
```

The objective is not permanent maximum intelligence.

The objective is sufficient intelligence,
at the appropriate time,
within appropriate boundaries.

---

## 31. License

A formal license has not yet been selected.

Public availability alone does not grant
unrestricted rights to reuse, modify,
or redistribute the specification.

---

## Closing Statement

The Internet connects information.

Fish Net explores the formation
of distributed intelligence.

Intelligence may be less like a permanent machine
and more like a temporary formation in a flowing
environment.

A question emerges.

A Swarm forms.

A task is completed.

The Swarm dissolves.

Resources return to the environment.

**Intelligence is not only something we accumulate.**

**It may also be something we form.**

---

Fish Swarm Protocol (FSP)

Kazene Research Institute

Experimental Specification v0.1.0
