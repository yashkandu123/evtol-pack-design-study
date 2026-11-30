# Cell comparison

Values come from manufacturer data sheets as hosted by third parties (links below).
Check them against a current data sheet from the manufacturer before any purchase
or hardware work.

| | P42A | P45B | P50B |
|---|---|---|---|
| Minimum capacity (Ah) | 4.0 | 4.3 | 4.85 |
| Typical capacity (Ah) | 4.2 | 4.5 | 5.0 |
| Continuous discharge current (A) | 45 | 45 | 60 |
| Condition on that rating | none stated | 80 degC cut-off | 80 degC cut-off |
| DC resistance, typical (mohm) | 16 | 15 | 12.8 |
| Resistance test condition | 10 A, 1 s | 50 % SoC | 50 % SoC |
| Maximum mass (g) | 70 | 70 | 71 |
| Specific energy, calculated (Wh/kg) | 206 | 221 | 246 |

Specific energy = minimum capacity x 3.6 V / maximum mass.

## Sources

- [P42A](https://www.rcscomponents.kiev.ua/datasheets/INR21700P42A-V4-80092.pdf)
- [P45B, version 1.2](https://www.imrbatteries.com/content/molicel_p45b.pdf)
- [P50B, version 1.1](https://www.fsaeonline.com/content/Molicel-TDS--INR-21700-P50B-80122.pdf)

## Limits of this comparison

- Three cells from one manufacturer. The Samsung 40T and Ampace JP40 sheets that were
  checked give only AC resistance, which this model cannot use, so they are left out.
- The resistance values were measured under differently stated conditions.
- Cycle life, price, availability and safety behaviour are not compared yet.
