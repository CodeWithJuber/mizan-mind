# How Mizan Mind weighs a request

The assistant reads a portable set of instructions. Its host provides the model, files, authority and tools. For an interactive walkthrough, download [the offline explorer](explorer.html) and open it in a browser. It uses the router's recorded plans for the public examples and makes no network requests.

## 1. Where the method runs

```mermaid
flowchart TD
    S["Canonical skill"] --> G["Build and check"]
    R["Reference modules"] --> G
    G --> P["Mini and lite prompts"]
    G --> A["Host adapters and skill copies"]
    P --> H["Host model"]
    A --> H
    U["User request"] --> H
    H --> V{"Action permitted by host?"}
    V -->|Yes| T["Use available tools and inspect the result"]
    V -->|No| L["Explain the limit and finish permitted work"]
    T --> O["Report evidence and uncertainty"]
    L --> O
```

The optional Python tools take explicit observations. They neither execute the proposed action nor authenticate the caller's reports. The host can use the skill without Python.

## 2. Choose the lightest sufficient mode

```mermaid
flowchart TD
    S["Observe stakes, uncertainty and authority"] --> W{"Dependent work or external effects?"}
    W -->|Yes| F["Workflow"]
    F --> M{"Disputed evidence too?"}
    M -->|Yes| B["Keep workflow checks and add research"]
    M -->|No| C["Check scope, state and final outcome"]
    W -->|No| R{"Current facts, proof or investigation?"}
    R -->|Yes| E["Research"]
    R -->|No| G{"Risk, missing input or uncertainty?"}
    G -->|Yes| D["Guided with applicable checks"]
    G -->|No| L{"Kind of task"}
    L -->|Routine| A["Answer directly"]
    L -->|Simple decision| Q["Quick"]
    L -->|Other| D
```

Brief wording changes presentation. A missing observation leaves the affected claim open in every mode. Reassess when the situation changes. See [routing](../skills/generic-deep-thinking/references/routing.md).

## 3. Seven steps and two transfer rules

```mermaid
flowchart TD
    A["Aim • R1–R3"] --> B["Understand • R4–R6"]
    B --> C["Verify • R7–R13"]
    C --> D["Weigh • R14–R22"]
    D --> E["Decide • R23–R28"]
    E --> F["Act on a small case • R29–R32"]
    F --> G["Tell and review • R33–R38"]
    G -->|New observation| C
    G -->|Reuse elsewhere| H{"Shared cause and matching context? R39–R40"}
    H -->|Yes| I["Test on the new case"]
    H -->|No| J["Mark weak fit"]
```

The [40 rules](../skills/generic-deep-thinking/references/rules-40.md) are available on demand. An answer can stay short even when careful verification was necessary.

## 4. From a source to an experiment

The [Basis](../skills/generic-deep-thinking/references/basis.md) records the source, its context and the rule it inspired. For example, [An-Nisa 4:135 with Ibn Kathir](https://quran.com/an-nisa/135/tafsirs/en-tafisr-ibn-kathir) concerns justice in testimony, even against oneself. Keeping a failed experiment visible is an application of that principle. The experiment supplies the technical evidence.

```mermaid
flowchart TD
    A["Read the source in context"] --> B["State the original meaning"]
    B --> C{"Does the analogy fit?"}
    C -->|Weak or absent| D["Describe the gap"]
    C -->|Plausible| E["Form a testable question"]
    D --> F["Use domain evidence"]
    E --> F
    F --> G{"Independent test available?"}
    G -->|Yes| H["Report the observed result and scope"]
    G -->|No| I["State the missing evidence"]
```

## 5. Inspect the report itself

```mermaid
flowchart TD
    R["R7 • A claim arrives"] --> A["Trace to the original source"]
    A --> B["Assess trustworthiness"]
    B --> C["Check accuracy"]
    C --> D["Examine stronger conflicting evidence"]
    D --> E["Look for hidden defects"]
    E --> F{"What is recorded?"}
    F -->|Failed check| G["Blocked • investigate the failure"]
    F -->|Missing check| H["Incomplete • state the gap"]
    F -->|All recorded| I["Human or independent source review"]
```

Repeated articles citing the same source count once. A completed record cannot tell whether its contents are true.

## 6. Research with six specialist roles

```mermaid
flowchart TD
    Q["1 • Smallest faithful case"] --> A["Independent inventor • predict first"]
    A --> B["Prior-work researcher • 2–4 • recover earlier results and failures"]
    B --> C["Established-method advocate • reproduce the baseline"]
    C --> D["Counterexample researcher • challenge both methods"]
    B --> E["Historical and Qur'anic sources researcher • 5–6 • identify a useful analogy"]
    D --> T["7 • Choose a fresh test with different predictions"]
    E --> T
    T --> V["Experiment or proof verifier • check before seeing proposed result"]
    V --> L["Lead • 8 • report the result and reopening condition"]
    L -->|Still tied| T
```

These are role briefs. A single model can take separate passes. Only a separate check supports a claim of independent replication. If no new test exists, leave the tie open. See the [scientific procedure](../skills/generic-deep-thinking/references/scientific-research-agent-prompts.md).

## 7. Turn a blocker into a smaller question

```mermaid
flowchart TD
    P["Save the original question and acceptance test"] --> B{"Missing measurement or lemma?"}
    B -->|No| T["Run the saved test"]
    B -->|Yes| Q["Open a child with its own test"]
    Q --> C{"Repeated question and test?"}
    C -->|Yes| S["Seek new evidence or a different test"]
    S -->|Unavailable| U["Pause with a reopening condition"]
    S -->|New test| Q
    C -->|No| I["Investigate the child"]
    I -->|Deeper blocker| Q
    I -->|Evidence unavailable| U
    I -->|Supported or refuted| R["Return observation to immediate parent"]
    R --> T
    T -->|More parents| R
    T -->|Root reached| V["Report the original outcome"]
```

Example from the supply scenario: three units arrive on day one, one is consumed and day two requires two. Enough storage and no overnight loss would satisfy the arithmetic. The actual field outcome needs capacity and retention observations. The discussion in [the research guide](../skills/generic-deep-thinking/references/research.md) separates an analogy from a measured result.

## 8. Change perspective when explanations tie

```mermaid
flowchart TD
    A["Two explanations fit"] --> B{"What could change a prediction?"}
    B --> C["Frame 10°–60° or evidence 70°–120°"]
    B --> D["Assumptions 130°–180° or conditions 190°–240°"]
    B --> E["Explanations 250°–300° or transfer 310°–360°"]
    C --> F{"New observation can distinguish them?"}
    D --> F
    E --> F
    F -->|Yes| G["Test it and return to the original claim"]
    F -->|No| H["Mark duplicate or unavailable"]
    H -->|Other options remain| B
    H -->|Exhausted| I["Report the limit"]
```

The [36 prompts](../skills/generic-deep-thinking/references/research.md#change-perspective-when-two-answers-still-fit) are identifiers. They carry no probability or confidence score.

## 9. Who helped whom?

```mermaid
flowchart TD
    A["Mina helps Ali • helper Mina"] --> X["Same counts • Ali, helps, Mina"]
    B["Ali helps Mina • helper Ali"] --> X
    X --> C["Counts alone cannot always recover the helper"]
    C --> D["Try the first name instead"]
    D --> E["Ali is helped by Mina"]
    E --> F["First name predicts Ali"]
    E --> G["The helper is Mina"]
    F --> H["Counterexample • test grammatical roles next"]
    G --> H
```

The first pair disproves a guarantee for deterministic word counts. The third sentence defeats the replacement shortcut. A new parser requires fresh cases before any accuracy claim.

## 10. Verify outcomes after an ambiguous retry

```mermaid
flowchart TD
    Q["Order request timed out"] --> S{"What does the provider show?"}
    S -->|Already exists| V["Reconcile the existing order"]
    S -->|Unknown| H["Hold and request the missing observation"]
    S -->|Absent| A{"Authorized and deduplicated?"}
    A -->|No| H
    A -->|Yes| T["Host may try once within scope"]
    V --> O["Check actual service and billing state"]
    T --> O
    O --> P{"Exactly one expected outcome?"}
    P -->|Yes| D["Report observed evidence"]
    P -->|No| R["Stop and investigate"]
```

The repository example is a simulation. No orders or live tools are involved.
