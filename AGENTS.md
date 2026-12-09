# Working in this repository

Use the existing checkout. Start by inspecting its status, HEAD, handoff, plan,
checklist, traceability, latest verification record and migration state. Preserve user
changes and accepted contracts. Follow the authorized phase/subphase only. Ask for
acceptance before advancing unless a bounded multi-phase run has been authorized.
Use Python 3.12.14, uv 0.13.9 and locked dependency groups. Keep app, migration,
bootstrap and worker identities separate. Treat runtime capability selection as
fail-closed. Preserve failed runs and record commands, artifacts, outcomes, code
identity and outstanding prerequisites in PHASE_HANDOFF.md. Never publish a deployment
or push changes without explicit authorization.
