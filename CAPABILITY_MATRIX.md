# Capability matrix

The machine-readable [capability inventory](capabilities.json) assigns an ID, tier,
phase, prerequisite list, implementation and verification state, runtime enablement,
deployment eligibility and test gate to each planned capability. The rendered
[requirements traceability](REQUIREMENTS_TRACEABILITY.md) is generated from it.

| Tier | Scope | Enablement |
|---|---|---|
| T1 | Default reference through Phase 10 | Enable only after implementation and required checks for the selected profile. |
| T2 | Optional adapters such as other database, mail, storage, CI or identity providers | Separate work package and provider-specific evidence. |
| T3 | Extension boundaries, including brokered SAML, impersonation and alternate deployment architectures | Explicit promotion plus contract, controls and service evidence. |

Phase 0 exposes no runtime selections. Runtime configuration and later generation
consume the registry and reject unsupported combinations or missing prerequisites.
Packaging modes are independent of provider certification. Mailpit remains local/test.
Single-tenant, local identity and minimal deployments retain mandatory controls. MinIO
protocol validation is independent of Amazon S3 IAM or production deployment approval.

Phase 1A verifies core requirements separately from provider availability. Runtime
enablement in the inventory describes whether a capability can be selected through
the provider settings. Phase 1A offers health probes without any selectable providers.
