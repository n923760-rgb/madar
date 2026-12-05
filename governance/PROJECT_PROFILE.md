# MADAR governance profile

The project baseline applies through AGENTS.md. Central adoption is pending.

The source reviewed on 2026-12-03 was engineering-governance main
`6c861cb6761148cb3912617279fa95fba4ddeb2f`, version `2.0.0-dev.1`. This
development version changes packet and validation contracts. The published
`v1.0.0` reference points to `cb94238f81e63ba7487b7459be23141550ee94b9`. A
central governance lock requires a qualified version and explicit adoption.

| Profile | Work |
| --- | --- |
| LIGHT | Presentation, prototype wording and documentation |
| STANDARD | Isolated implementation with synthetic data and affected tests |
| HIGH | Identity, authorization, user data, AI actions, storage, sync, production and release |

HIGH work records exact source, acceptance checks, dedicated review, runtime
evidence, applicable migration/rollback and recovery checks. Use synthetic data
for repository and CI. See the [canonical roadmap](../ENGINEERING/MASTER_ROADMAP.md)
for status and [project instructions](../AGENTS.md) for scope.
