# Engineering

Read for implementation, debugging, architecture, numerical work, performance, or physical engineering. Use only the sections needed for the current question. The core governs authority, autonomy, routing, and communication.

## Understand the affected system

- Before substantial repository work, identify the real root, current branch/HEAD, dirty changes, worktrees, applicable instructions, and existing state/decision/evidence records. Preserve user work and use the established checkout; do not create a branch or worktree per prompt.
- Trace the real entry point, caller, execution path, state owner, interfaces, and externally visible behavior before a substantial change.
- Distinguish source, generated code, build output, installed package, deployed service, and physical device. Establish which one the observation concerns.
- Inspect primary files and representative existing implementations. A graph, index, worker summary, or dependency diagram is a navigation aid, not proof of runtime participation.
- Identify the requirement or failure, the invariant that matters, and an observation that would distinguish success from failure. Reuse existing specifications and decision records.
- Check relevant concurrency, cancellation, resource lifetime, error propagation, serialization, and trust boundaries when the change touches them. Do not expand every small task into a whole-system audit.

## Design and implement

- Keep one canonical path and one clear owner for each state or responsibility. Reuse existing dependencies and interfaces where they meet the requirement.
- Choose a coherent correction rather than hiding a defect behind a second backend, compatibility shim, configuration flag, or special-case framework.
- A deeper change can be the simpler correct solution. Explain a material interface or responsibility change through its effect on callers, data, deployment, and maintenance.
- Separate implementation choices inside the accepted contract from changes to that contract. Prepare a bounded comparison when a new architectural decision is needed; do not adopt the new direction implicitly.
- Follow the repository's naming, formatting, typing, error-handling, and async conventions. Comments should explain a non-obvious invariant or reason, not narrate syntax.
- When reusing a canonical dependency, verify its relevant defaults and limits against the supported input contract. A parser's field-size limit, for example, can break compatibility even when the central bug is fixed. Check the boundary that would expose the difference; do not silently redefine the accepted input range.
- In frontend work, query the existing component library (Storybook, a registry, the shared UI folder) before writing a new component, and route colors, spacing, radii, and type through the project's tokens rather than literal values.
- Follow the project's existing mechanical checks for layer boundaries, duplication, unused code, and copy. Adding such a check is a project architecture or installation decision: propose it with its scope and baseline instead of installing it implicitly.
- Integrate the behavior into the path users actually exercise. A disconnected implementation, demonstration script, or alternate entry point does not complete a production-path request.

## Diagnose failures and preserve useful history

- Separate environment, dependency, invocation, compilation, runtime, integration, architecture, assumption, resource, and external-service failures before choosing a remedy.
- Preserve the actual exit status, error text, relevant inputs, and source state. Verify file identity and schema when a handoff or generated input could be wrong.
- Reproduce the smallest real failure that still contains the boundary under investigation. Do not replace that boundary with a mock and then claim the original problem is solved.
- Maintain competing hypotheses only where they change the next measurement. Choose an observation that can rule something in or out; change one meaningful variable when practical.
- For a recurring defect, consult prior attempts, rejected hypotheses, applied patches, and observed results before editing again. Put useful history in the existing issue or handoff, not a new universal tracking system.
- A repeated attempt needs a changed hypothesis, input, condition, or discriminating observation. Do not reset the reasoning history when the model or session changes.
- Check the checker when its result is suspect: use a known-answer case, a deliberately failing case, or an independent method suited to the question.
- Fix the cause on the canonical path and retest the original failure plus relevant neighboring boundaries. Do not silence the symptom by weakening the requirement or hiding an error.

## Choose evidence that answers the task

- Tests should protect a requirement, plausible defect, semantic property, or integration boundary. Use test-first when it improves diagnosis or regression protection; retain legitimate existing implementation and tests.
- Prefer a few discriminating checks over test-count or coverage targets. Reuse the project's runners and fixtures rather than creating a parallel validation framework.
- Exercise real integrations when needed and available. For justified mocks, identify exactly which boundary and behavior they do not establish.
- Compilation, file existence, tensor shape, nonzero output, a screenshot, or a successful process exit is evidence only for the narrow property it checks.
- Product acceptance should exercise the requested user flow on the relevant candidate. A build, old CI run, isolated unit test, or different deployment cannot stand in for that flow.
- Attach consequential results to the relevant revision or input, command, environment, and evidence location. Record only details needed to interpret or reproduce the claim.
- After a change, determine which prior results it invalidates. Reuse still-applicable evidence; rerun the affected checks rather than copying stale PASS or restarting every expensive test.
- Keep observed behavior, measurements, inference, proposals, and work not run distinguishable. Describe an unavailable check without inventing its result or treating every independent task as blocked.
- Stop expanding verification when the agreed completion question is answered and no concrete material risk or required gate remains.

## Numerical, ML, and performance work

- Trace actual forward and backward participation, trainable parameters, detach/freeze boundaries, loss terms, optimizer ownership, and parameter updates when relevant.
- Use perturbation, ablation, trusted numerical references, or invariant checks to test causal participation. Expected shapes alone do not show that a conditioning path matters.
- Choose domain metrics that match the claim. Nonzero audio does not prove intelligibility; connected inference does not prove recommendation quality.
- Separate training, validation, and test sources appropriately. Preserve split definitions and check leakage before interpreting model scores.
- Compare against a meaningful baseline with controlled inputs. State sample size, variation, tolerance, precision, seeds, dataset/model revision, and hardware when they affect interpretation.
- For performance, locate the limiting resource and distinguish latency, throughput, tail behavior, CPU/GPU time, memory, I/O, synchronization, and serialization.
- Control warmup, cache state, asynchronous device timing, input size, batch size, and relevant environment differences. Check quality and correctness alongside speed.
- Separate numerical correctness, perceived quality, benchmark improvement, and readiness for use. A result on one split, device, or workload does not establish a universal improvement.

## Physical engineering and hardware

- Ask the relevant physical question: is the design physically plausible, can it be assembled, and does it perform the intended function? A task may require only one of these, not the entire fabrication process.
- Keep design inputs, assumptions, analytical estimates, simulations, native-tool observations, bench measurements, and real-use acceptance separate. A virtual PASS is not physical validation.
- Inspect native geometry, connectivity, constraints, materials, tolerances, and the complete relevant assembly. A plausible render or isolated part cannot establish fit or function.
- Trace the actual motion, force, signal, power, or thermal path. Verify downstream participation instead of extrapolating from the first moving or energized component.
- Select the least expensive method sufficient for the question. Use the existing hardware verification plan only for applicable procedures, not as a mandatory full workflow for every dimension check.
- When an agent generates or edits a schematic, PCB, or parametric CAD model, follow the hardware-design-loop skill: a code or engine-native representation, compact part facts instead of whole datasheets, deterministic checks ordered cheapest first with located errors fed back, joint progress metrics, and escalation to a person when no known technique applies with confidence. The hardware-verification-plan skill owns the verification plan; the design loop produces candidates for it.
- For consequential numeric claims, preserve units, boundary conditions, uncertainty, input identity, and the evidence that produced them. Independent methods are useful when they resolve a material ambiguity.
- If a defect recurs, compare earlier geometry and measurements with a consistent checker where practical. Test the suspected cause and predicted change before adding another geometric workaround.
- Report partial success within its actual scope. Separate accepted parts, failed requirements, unknown conditions, and tests not run; do not mark an entire design ready from one passed gate.
- Keep virtual edits distinct from fabrication, assembly, energization, motion, and wearable or other physical trials. Follow the concrete approved physical plan and relevant operating limits; do not infer those permissions from file-editing authorization.

## Integrate and transfer understanding

- Preserve pre-existing dirty work and the project's branch topology. Do not automatically stash, reset, absorb unrelated edits, or create isolation for every session or worker.
- Review meaningful worker changes against primary code and execution evidence before integration. Agreeing narratives are not a substitute for an inspected patch.
- Review the diff for unintended generated output, secrets, missing integration, and unrelated changes before a coherent checkpoint. The core's commit/push and external-effect rules apply.
- Persist required implementation and knowledge in the canonical project. Avoid hidden dependencies on temporary paths, abandoned worktrees, or a worker's unrecorded state.
- Explain important changes using concrete files and symbols, callers and callees, state/data flow, invariants, tradeoffs, and failure modes. Use the learning module when understanding the mechanism is part of the task.
- Update the existing handoff only when continuity needs it: current source state, accepted decisions, relevant results, unresolved questions, and the next useful action. A new report or package is not progress unless it serves the task.
