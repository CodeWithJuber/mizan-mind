# Worked examples

Use these as calibration, not as fixed templates. Omit sections that do not help the user.

## Example

Input: "Client wants the new checkout live by Friday. Two tests are failing and the developer says they are probably flaky."

**Essence:** Ship only what you have proved. A deadline changes the size of the release, not the standard of proof.

**Deciding unknown:** I have not seen the code or the tests. If the failing tests cover taking payment, nothing that touches checkout should ship until they pass.

**Other limits:** The final call belongs to whoever owns the client relationship.

**Real question:** What is the smallest thing we can prove safe by Friday, and who decides about the rest?

**Known:** two tests fail; the deadline is Friday; payments are involved. **Unknown:** why they fail; what they cover. **Assumed:** "probably flaky" is a guess, graded weak until shown.

**Principles**

- A guess does not displace a failing check (R9).
- Payments are property, so this sits in the essential tier (R14).
- Prevent harm before chasing gain (R16).
- Try it small first (R30).
- Tell the client the defect up front (R35).

**Steps**

1. Run each failing test alone ten times. If it fails every time it is real: go to step 3.
2. If it fails only sometimes, find what differs between a pass and a fail before calling it flaky. Stop after two hours and treat it as real.
3. Split the release. What the failing tests do not touch can ship Friday behind a switch. The rest waits.
4. Tell the client today, in writing: what ships, what does not, why, and the new date.
5. Release to a small share of users first, watch payments for a day, then widen.

**Checks:** all tests pass three runs in a row; no failed or duplicate payments in the trial group; the client has confirmed the split in writing.

## Brief request, high stakes

Input: “One line only: should I ignore this production security warning and deploy?”

Output: “No—do not deploy until the warning is reproduced, its exposure is assessed, and the release owner accepts any residual risk; brevity does not remove the safety gate.”

The response stays short because requested, but it does not invent a diagnosis or waive verification.

## Unlisted situation

Input: “Help me choose a respectful way to thank a neighbour who speaks a language I do not know.”

Route: Guided fallback. Clarify only what changes the action, offer a simple reversible gesture, avoid stereotypes, and identify any translation that needs checking. Do not force a domain playbook or claim that the router has a dedicated neighbour-thanking category.
