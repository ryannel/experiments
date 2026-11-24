# Component accuracy inspection

Use this when creating a mechanism, changing its anatomy or drive, or reviewing an existing model for accuracy. This is an evidence-based inspection, not a request for the user to approve each part.

## Inspect the component inventory

Derive the inventory from the chosen real design and compare it with the scene hierarchy. Include inputs, blocking elements, pivots/guides, springs, drive interfaces, output parts, housing and installation hardware. Identify missing physical connections and unexplained extra parts. Repeated identical hardware may share a review; differently cut keys, levers, pins or wards need individual attention where their differences matter.

For each functional component, inspect an isolated view and enough assembled views to establish:

- **Identity and shape:** Does its silhouette and functional geometry match the selected design? Can it be recognized without its label? Compare the modeled key itself with a real key, not merely its bow or color.
- **Proportions and orientation:** Check thickness, relative scale, axes and installed position against evidence. Distinguish a tall bolt face from its horizontal direction of travel. Do not infer dimensions from a perspective photograph without acknowledging uncertainty.
- **Mounting and freedom of movement:** What supports this part? What is fixed to it? Which translations or rotations are allowed, and what physically prevents the others?
- **Interfaces and force path:** Name the contacting surfaces, what pushes what, and when engagement begins and ends. A connection must exist in the model and in the reference design. Correct endpoint positions alone do not establish a working drive.
- **Variation:** Check that the coding features differ where required, and that the chosen input matches those differences. A wrong input must fail for the modeled mechanical reason, not only because a Boolean disables the animation.
- **Visibility:** Inspect the unlabelled installed view and the contact view. A mechanically valid overlap in projection can still mislead; change the cutaway or viewing angle rather than hiding the relationship with a label.

Use preview images of the actual geometry. Reading object names, code or a test report alone does not satisfy visual inspection. Compare with source illustrations alongside the preview where practical. Record image/frame paths so another reviewer can reproduce the finding.

## Inspect the assembled motion

Follow insertion through release and output movement in slow motion. Check entry orientation, contact transitions, travel limits, contact loss, interpenetration and the physical reason blocked parts stay still. Include the installed frame or keeper when the lesson claims to show opening. Separate any user push, pull or handle movement from key-powered motion.

Use three independent assessments:

| Assessment | Evidence | What it cannot prove |
|---|---|---|
| Mechanical accuracy | Component comparisons and supported contact/drive relationships | That the implemented mesh or animation follows the design |
| Geometric feasibility | Evaluated geometry, contact checks, clearance/sweep checks and relevant wrong-input behavior | That the selected design represents a real lock |
| Explanatory clarity | Unlabelled previews and playback at the delivery size | Manufacturing accuracy or physical forces |

For mesh checks, distinguish intersections from intended contact and containment. Broad-phase bounds, triangle intersections and sampled poses have different blind spots. State exclusions such as curve-based springs and the sampling interval. Measure engagement in the component’s actual working section: end-cap vertices outside a thin plate can give a misleading contact distance. Include relevant curve-based springs in evaluated geometry checks. Inspect clipped key edges entering a curved contact surface; checking only the tip can miss interference between endpoint poses.

Preserve the association between evidence and the exact scene revision. A clearance test should not be weakened merely to make the current model pass.

## Keep a compact inspection record

Use the experiment's existing review file where possible. A useful record contains:

- Chosen subtype/installation, lesson boundary, inspected scene revision and preview paths.
- Sources with figure/page/section and the claims each supports. Separate observed facts, inferred geometry and intentional simplifications.
- A row per functional component or justified identical group:

| Component / scene objects | Supporting evidence | Visual and mechanical observations | Status | Correction / proof |
|---|---|---|---|---|

Use **supported**, **disclosed simplification**, **needs correction** or **unresolved**. A simplification is acceptable only if it preserves the lesson's mechanical truth. Record assembly-level findings separately: a collection of plausible parts may still form an invented mechanism.

End with the actual render decision and remaining work. Identity, drive-path or installation failures mean correct the model before a full render. Proceed autonomously when those findings are resolved; this is an internal quality gate, not a mandatory user handoff.

## Examples of decisions this inspection must catch

- A lever key modeled as a shaft plus a remote crank and roller does not become an accurate key because every collision check passes. Verify the selected design's real bit, talon/curtain or other drive interface, and revise both sides of the interface as needed.
- A narrow gate admitting a small stump does not require the main bolt head to be tiny. Inspect the head, tail, stump and their physical connection separately.
- A spaced-out lever pack may clarify a section but cannot establish that the assembly fits within a door. Check the installed arrangement independently of any exploded view.
- A label-only change needs player review, not an unrelated mechanical rebuild. A corrected key profile requires reinspection of the mating levers and drive, not automatic rerendering of all six families.

## Lessons from installed multi-family studies

Check ownership as well as shape: a wafer's spring and seat belong to the rotating plug, while a pin cylinder's drivers and springs belong to the fixed housing. The key needs finite-width support during insertion; checking only the seated code does not detect blade/window or ramp interference.

Inspect the actual cutaway result. A successful boolean call can leave the near-side shell intact, and a correctly modeled cover can still obscure the working interface. Check arc-coordinate conventions before judging gate alignment. A cutaway must expose the lesson without moving parts into invented positions.

Inspect the locked installation before the door swing. Treat internal working interfaces, parts against their own retained door wood, and the moving assembly against the fixed frame as separate checks: none subsumes the others. Include the whole enclosure and hinge hardware, not just the bolt tip. Case rails, connectors, mounting plates and spring supports must clear the fixed jamb throughout opening.

Parenting is not mounting. Establish a physical support path for each retained component, with positive seating or attachment evidence as well as non-intersection. Check actual bores, mortices, rebates, shoulders and fastener engagement. A shaft that crosses solid wood or a collar floating in an oversized hole is not a valid installation. Distinguish intentional fastener engagement from unintended enclosure penetration.

Use reverse, side and overhead views to expose connections concealed by the teaching camera. Isolated mechanism views should omit the complete unrelated installation hardware group; otherwise detached hinge or receiver fragments can look like defective mechanism parts. Pair disclosed section views with unsectioned installed views. Preserve before/after evidence, and regenerate final inspection images when the saved scene changes; matching filenames do not establish matching geometry.

For a wheel combination lock, distinguish the rotating drive cam, independent wheel pickup, rigid fence/nose lever and bolt-mounted pivot. A fence carried by a sliding bolt needs an unobstructed route out through the peripheral gates. Do not freeze a wheel pack and translate an unrelated fence through it.
