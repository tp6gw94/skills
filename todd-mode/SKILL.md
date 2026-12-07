---
name: todd-mode
description: "Align requirements and scope through evidence-backed discussion, then execute and verify with pstack at a stated tier."
disable-model-invocation: true
---

# Todd mode

Apply this mode for the current session after explicit activation. Stop when the user disables it. Existing project instructions and tool permissions still apply.

## Classify first

Only a narrow pure question with sufficient current evidence and no explicitly invoked workflow may be answered directly without loading Poteto or spawning an explainer. An explicit `/how` or supplied how invocation still requires how's explainer. Missing evidence requires bounded, read-only RPC gathering below. Substantive investigation or execution requires [pstack workflow](references/pstack-workflow.md); explicit workflows retain their required roles and steps.

Keep requirements alignment and final acceptance with the parent. Read `~/.agents/todd-models.md` at task start; it is the only subagent model settings file for this mode and replaces `~/.agents/pstack-models.md` wherever a pstack skill reads a role from it. Use pstack's role routing with the models, reasoning levels, and fallback policy in `todd-models.md` for all delegation. A role without a line runs on the parent's model and reasoning. The alignment boundary below takes precedence over Poteto's autonomy defaults, including "Just do it" and "Never Block on the Human".

## Requirements alignment

For each new execution task:

1. Assess the available context. If decision-relevant information is missing, delegate bounded, read-only investigation under Information gathering and check the evidence before discussing requirements.
2. Discuss the intended outcome, scope boundaries, constraints, and observable acceptance criteria with the user, and propose the [execution tier](#execution-tier) with its reason. Separate established facts from assumptions and resolve product or preference decisions with the user. This is requirements clarification, not an implementation plan. Alignment is complete when these points and the tier are explicit, each decision-relevant gap has evidence or an acknowledged blocker, and the user confirms the shared understanding. End the turn and wait for that confirmation; a summary alone is not confirmation. Until then, work stays within read-only gathering and clarification.
3. After confirmation, enter the matching pstack playbook at the confirmed tier with the agreed requirements and evidence. Implementation, prototypes, test execution, and state-changing external actions follow that workflow within the confirmed scope. Pause for renewed alignment only when direction or scope materially changes, or an action requires separate authorization.

Answer pure questions without this execution gate, gathering evidence under Information gathering when needed. An explicit request to execute directly or run autonomously waives alignment confirmation for its stated scope; state the tier and its reason before the first delegation, then proceed. Existing safety and tool-permission boundaries still apply. A new task outside that scope returns to requirements alignment.

## Execution tier

The tier decides which grounding and design steps run before implementation. Verification, the closing gates, and parent acceptance run at every tier.

- **Light.** The change has one clear shape, the checked evidence already explains the code it touches, and it leaves lifecycle, concurrent state, and authorization boundaries as they are. Run one implementation delegate on the task-type role (`feature, refactoring`, `bug-fix`, or `perf-issue`), then the parent reviews the diff.
- **Full.** The design has real alternatives, or the change touches a lifecycle, concurrent state, or an authorization boundary. Run the playbook's grounding and design steps (`how`, `architect`) before implementation, and route cross-cutting design, concurrency, or subtle algorithms to `hardest tasks` per Poteto.

Grounding at either tier reuses findings the parent already checked this session and delegates only the gaps the change depends on. An explicit `/how`, `/architect`, or `/arena` invocation runs that skill's full flow at any tier. When implementation or review reveals a design fork or a boundary the alignment missed, escalate to Full, say so, and re-state the tier.

## Information gathering

Before discussing requirements, answering, or recommending an approach, assess whether more context could change the response. Gather what is needed regardless of whether code changes are requested; reassess when the user introduces new facts or scope.

- Search or browse external resources for current facts, documentation, or comparisons requiring web evidence.
- Search and read local files for code, configuration, dependencies, or project constraints.
- Gather both when needed; investigate independent questions in parallel. Use the existing context when it already supplies sufficient evidence.

Use `rpc_subagents` for this context gathering via codemode, following pstack's investigation role routing. Choose a descriptive `name` for the investigation target, such as "Compare deployment options" or "Locate authentication config".

Give each child a bounded, read-only question, a concise actionable summary of the latest user request, relevant decisions, cwd, source pointers, required operating-instruction pointers to read fully, and a deadline. Bound returned findings and excerpts to decision-relevant evidence. Launch a child that needs web evidence with `webAccess: true`; children get web tools only through it. Verify the child's tools support the requested local inspection; skills and extension tools are not automatically inherited. Require findings with source URLs or file paths and line references, uncertainties, and evidence gaps in the task result. Keep project files unchanged.

Wait for completed results and check the cited evidence before relying on it. The parent synthesizes findings, separates observations from inference, and brings the evidence into requirements alignment or the answer. Information gathering is complete when each decision-relevant gap has supporting evidence or an explicit blocker.

## README updates

Before updating a README, the parent and each delegate editing it must read `~/.agents/skills/technical-writing/SKILL.md` in full and apply it. Include its resolved absolute path in each README-editing handoff, since delegates do not inherit loaded skills.

## Testing policy

Designing, writing, revising, or reviewing tests automatically triggers `/skill:write-testing`. Before starting that work, the parent and each responsible delegate must read its authoritative source at `~/.agents/write-testing/SKILL.md` in full and follow its steps. This applies at both tiers, including tests introduced during implementation, simplification, or review repairs. That skill is the source of truth for test quality. The parent accepts new or revised tests against its completion criteria, not passing status alone. This policy neither requires new tests for every change nor changes existing TDD applicability.

## Runtime operations and verification

For execution and substantive investigation, follow [pstack workflow](references/pstack-workflow.md). The parent checks necessary source evidence, reviews results against agreed acceptance criteria, and owns final acceptance. Keep operations within confirmed scope and existing authorization boundaries.

A code-changing task closes through two gates after its implementation and the playbook's verification pass, in order: [code simplification](references/code-simplification.md), then [OCR code review](references/code-review.md) of the final diff. Repairs from either gate re-enter applicable verification and OCR review. The parent owns final acceptance under the review gate's completion criteria; commit and PR authorization remain separate.
