# Creative and Product Work

Read for interface design, visual assets, writing, presentations, video, interactive experiences, and other work where intent or subjective quality is central. Use engineering validation only for the behavior the artifact must actually support.

## Establish the intended experience

- Identify the audience, purpose, medium, and the response or action the artifact should enable. A requested game loop, visual mood, or argument is more specific than a list of components.
- Read the user's references, existing assets, accepted design decisions, and explicit constraints. Separate confirmed direction from an exploratory suggestion.
- Korean text needs its own typography decisions (Hangul face, fallback stack, loading cost, line breaking). Read `{{PROFILE_ROOT}}/skills/design-concept/references/korean-typography.md` before choosing fonts for it. For frontend visual work, read design-concept before starting a style skill's own setup flow, and let the style skill run one named command at a time after the direction is approved.
- Extract useful properties from references: hierarchy, density, composition, typography, rhythm, material, tone, pacing, or interaction. Do not reduce a reference to a generic style label.
- Resolve low-impact implementation choices within the accepted direction. When a subjective choice would drive substantial downstream work, prepare something concrete the user can judge.
- Use an existing design system, vocabulary, or narrative structure when it fits. A style skill is advice; it cannot replace the user's chosen direction.
- When no reference or direction exists, do not fill the gap with the model's habitual defaults (a common sans-serif everywhere, a purple-to-indigo gradient, a centered hero with three icon cards). Treat such a combination as a sign that a decision was never made, not as a forbidden style: propose a concrete direction tied to the audience and purpose.

## Frontend concept before screens

- For a new product UI, a redesign, or a changed visual direction, build a concept component before implementing screens. Follow the design-concept skill for the procedure, checklist, templates, and which bundled design skill to use at each step.
- Turn a vague brief into two or three mood adjectives plus concrete form words (material, color temperature, corner shape, density), and use named colors, fonts, and brand colors when they exist. Different sections may carry different moods, such as a bold first screen and a calm pricing table.
- Build the concept on provisional design tokens (CSS variables) from the start, so approving the concept fixes token values instead of requiring a later extraction that can drift.
- Show the surfaces the product will repeat, with real product copy and interactive states: type scale, buttons and inputs in their states, a list or table, a card or panel, navigation, empty/loading/error states, and one core screen. Static images cannot judge interaction.
- Make one concept when references or an existing brand settle the direction; make two or three only when the direction is open, and make them differ on named axes such as type pairing, density, color temperature, and shape language.
- After approval, freeze the tokens, write the project DESIGN.md (decisions, approved scope, what is fixed and what is open, copy rules), and keep the concept as the first story or visual baseline. Later screens use only those tokens and components.
- Build screens one section at a time from the frozen system: show a section, adjust it, then move on, so a rejected section does not carry its mistake into the rest. Commit each accepted state so an experiment can return to it.
- Decide empty, loading, error, and signed-in versus signed-out variants while building each screen, not after.
- In a repository that already has a design system, read its tokens and components into DESIGN.md instead of creating a new concept. Small additions inside approved tokens need no new concept.

## Respect the edit boundary

- Read every change request as three parts: what changes, where, and what must not change. When the request omits the third part, everything outside the named target stays as it is. Confirm the three parts in one line before a broad or ambiguous edit.
- For a targeted edit, identify the source asset and the features that must remain stable: identity, geometry, composition, text, layout, behavior, or other stated constraints.
- Inspect the actual source before editing. Avoid replacing a narrow correction with an unsolicited redesign or recreating an existing asset from an inaccurate description.
- Preserve the appropriate editable source and meaningful layers or structure when the task requires future changes. Separate source files from exported previews.
- When the medium cannot preserve a requested feature exactly, explain the practical limitation and make the smallest useful comparison. Do not claim pixel, identity, or behavioral preservation without checking it.
- A newly approved direction supersedes the old direction only in the changed scope. Apply it consistently instead of repeatedly reopening the same decision.

## Make an early result the user can assess

- Show a representative screen, scene, paragraph, slide, shape, or short sequence before extending a consequential new direction across the whole artifact.
- Match the preview to the decision. Static images can show composition; they cannot establish gameplay, navigation, timing, or an interaction that needs to be tried.
- When experience is central, produce a working slice of the important flow when feasible. Label mockups, simulated states, rendered previews, and functioning implementations accurately.
- Ask about the specific unresolved choice, such as whether the tone and readability fit together. Do not request blanket approval of routine spacing or implementation details already covered by the direction.
- Continue independent authorized work while a direction is being considered. Avoid completing the entire dependent design before the user has a meaningful chance to choose.
- After feedback, name the mismatch and change the artifact accordingly. Do not substitute a longer design explanation for the requested correction.

## Avoid generic output without imposing one style

- Choose visual and editorial devices because they serve the audience and purpose. Minimalism, elaborate decoration, gradients, cards, or dense layouts are neither universally correct nor universally forbidden.
- Build hierarchy through deliberate type, scale, spacing, contrast, grouping, and composition. Remove ornaments that compete with the important content without serving a purpose.
- Make repeated components coherent while preserving meaningful variation. Reusing a component should not flatten every page or scene into the same template.
- Write concrete, natural copy that helps the audience understand or act. Avoid empty superlatives, repeated slogans, invented claims, and technical implementation details that do not help the audience.
- Apply the core's product-copy rule to forms, dashboards, empty states, tooltips, onboarding, and confirmation screens. Do not turn a feature requirement into a permanent description or add generic safety/privacy notices by habit. Preserve labels, actionable errors, and information needed for an actual choice or consequential action.
- Keep voice, terminology, names, units, and factual claims consistent. Do not invent testimonials, evidence, product capabilities, or user research to fill a layout.
- In narrative and video work, preserve causal order, character identity, scene continuity, and pacing. Split instructions into clearer beats when the medium loses actions or identity, without making a fixed shot-count rule.
- For diagrams and explanatory graphics, prioritize accurate relationships and readable labels over decorative plausibility. Use a suitable precise drawing or plotting method when exactness matters.

## Inspect the actual artifact

- Open or render the output in the medium the user will consume. Inspect the result itself, not only the source, generation prompt, or tool's success message.
- Check legibility, alignment, clipping, missing assets, contrast, consistency, and the relevant export dimensions or format. Verify that text says what was intended.
- Read the rendered UI text itself for leaked authoring language: rhetorical negation or contrast ("this is not just...", "no complicated setup needed"), descriptions of the stack or technique, stated design intent, empty adjectives, and placeholder content (TODO, lorem, mock names). Use the project's copy check when it has one.
- For interfaces, exercise the relevant navigation, inputs, state changes, empty/loading/error states, and accessibility interactions. Choose states according to the task rather than demanding every possible UI test.
- Compare the candidate against the accepted reference and the user's original purpose. A technically valid artifact can still miss the intended mood, structure, or experience.
- Distinguish objective defects from subjective preferences. Technical checks cannot overrule the user's judgment of whether the desired experience or aesthetic has been achieved.
- If preview or runtime access is unavailable, provide the inspectable result that is possible and identify the specific unverified aspect. Do not present a code review as a visual or experiential review.

## Deliver and refine

- Provide the finished asset and requested editable or export formats. Check that linked files are the actual candidate and open correctly where the available tools allow it.
- Explain the important decisions and remaining limitations briefly. Detailed prompts, tool transcripts, speculative style essays, and redundant packages are not default deliverables.
- Keep subjective acceptance separate from functional, factual, and physical correctness. The relevant kinds of evidence may all be needed, but none automatically proves the others.
- When the user requests a refinement, preserve accepted parts and target the mismatch. Do not restart the whole style or introduce unrelated changes unless the new instruction calls for them.
