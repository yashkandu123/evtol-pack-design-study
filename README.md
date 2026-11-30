# eVTOL battery pack design study

Preliminary design of a battery pack for a small unmanned multirotor eVTOL.

**This is a design study. No pack has been built or tested.** All results come from
a simplified model and stated assumptions. Developed with AI assistance (Claude).

## Question

Which series/parallel configuration of a high-power 21700 cell flies the mission,
within electrical and thermal limits, with a new and an aged pack?

## Preliminary result

| Item | Value |
|---|---|
| Lightest passing pack | 12S5P, Molicel INR-21700-P50B |
| Estimated pack mass | 5.75 kg |
| Nominal energy (minimum capacity) | 1048 Wh |
| Lowest state of charge at mission end | 45 % |
| Highest modelled cell temperature | 67 degC (limit 70 degC) |

**Temperature, not energy, sets the size.** The pack ends with far more charge than
the 15 % requirement, and the 12S4P option fails on the aged, 40 degC case because
it overheats (75 degC). Cooling is therefore the first design lever to study.

The result is sensitive to uncertain assumptions: with better cooling
(20 W/m2K) or lower cell resistance (factor 1.0), 12S4P passes at 4.60 kg; with
weaker cooling or higher resistance, 12S6P is needed.
See [all results](results/sizing_results.md).

## Run it

Python 3.11 or newer. The model uses only the standard library.

```
python -m src.report          # regenerate results/sizing_results.md
pip install -r requirements.txt
python -m pytest
```

## Contents

| Path | Content |
|---|---|
| [docs/requirements.md](docs/requirements.md) | Study requirements and their status |
| [docs/cell-comparison.md](docs/cell-comparison.md) | Cell data and sources |
| `config/design.toml` | Aircraft, mission, pack and limit assumptions |
| `data/cells.csv` | Cell parameters used by the model |
| `src/` | Sizing model and report generator |
| `tests/` | Checks against hand calculations and expected behaviour |

## Model

- Rotor power from momentum theory, divided by rotor figure of merit and drive efficiency.
- Pack as a voltage source (generic NMC/NCA curve) with a constant resistance.
- One temperature for all cells: resistive heating minus convection.

## Known limitations

- Resistance does not change with state of charge or temperature.
- The open-circuit voltage curve is generic, not measured for these cells.
- All cells share current and temperature equally; real centre cells run hotter.
- Reversible (entropic) heat is neglected.
- Specific heat, heat transfer, mass overhead and ageing factors are unvalidated.
- Low temperature, vibration and safety requirements are not analysed.

## Next steps

1. Fit cell resistance and thermal parameters to public test data.
2. Study cooling and cell spacing.
3. Electrical architecture: busbars, protection, monitoring.
4. Risk analysis, mechanical concept and test plan.
