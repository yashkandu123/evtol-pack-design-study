# Requirements

These requirements are defined for this study. They are not taken from a customer
specification or a certification standard.

Status: **Modelled** = met by the preliminary pack in the sizing model only.
**Open** = not yet analysed. Nothing has been verified by test.

## Mission and environment

| ID | Requirement | Verification | Status |
|---|---|---|---|
| MIS-01 | Fly take-off and climb (60 s), cruise (480 s) and descent and landing (60 s), followed by 90 s reserve hover | Analysis, then test | Modelled |
| MIS-02 | Carry 2 kg payload on an aircraft with 8 kg dry mass excluding battery | Analysis | Modelled |
| ENV-01 | Meet all electrical and thermal limits at 25 degC and 40 degC ambient | Analysis, then test | Modelled |
| ENV-02 | Operate at low ambient temperature (limit to be defined) | Test | Open |

## Electrical and thermal

| ID | Requirement | Reason | Verification | Status |
|---|---|---|---|---|
| ELE-01 | 12 cells in series: 50.4 V maximum | Stay below 60 V DC | Inspection | Modelled |
| ELE-02 | Loaded cell voltage of at least 2.8 V | Margin above the 2.5 V datasheet cut-off | Analysis, then test | Modelled |
| ELE-03 | Cell current at most 80 % of the datasheet continuous rating | Design margin | Analysis, then test | Modelled |
| ELE-04 | End the mission and reserve with at least 15 % state of charge, new and aged | Landing margin | Analysis, then test | Modelled |
| THM-01 | Cell temperature at most 70 degC | 10 K below the 80 degC cut-off on the P45B and P50B sheets | Analysis, then test | Modelled |

"Aged" means 80 % of minimum capacity and 1.5 times the cell resistance (assumption).

## Mechanical and safety

| ID | Requirement | Verification | Status |
|---|---|---|---|
| MEC-01 | Minimise pack mass; set a mass target after the enclosure concept | Analysis, then weighing | Open |
| MEC-02 | Retain cells and busbars under flight vibration and landing shock (levels to be defined) | Analysis, then test | Open |
| SAF-01 | Monitor the voltage of every series group and representative cell temperatures | Design review, then test | Open |
| SAF-02 | Protect against short circuit without interrupting normal peak current in flight | Analysis, then test | Open |
| SAF-03 | Assess and limit thermal runaway propagation between cells | Analysis, then test | Open |
| SAF-04 | Pass UN Manual of Tests and Criteria, subsection 38.3, before transport | Accredited test | Open |

A safety-critical question for the risk analysis: in flight, disconnecting the battery
is itself a hazard. Protection strategy must be decided with that in mind.
