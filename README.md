# Color Conversions

Convert color codes from various color systems to RGB. No dependencies, Python 3.12+.

## Supported systems

| System | Example code | Source |
| --- | --- | --- |
| NCS | `NCS S 0580-Y10R` | Computed (approximation) |
| RAL | `RAL 1000` | Lookup table (216 colors) |
| Profel | `P692RM` | Lookup table |
| DB (Deutsche Bahn) | `DB701` | Lookup table |
| BS (British Standard) | `BS18B25` | Lookup table |
| Granit | `G01` | Lookup table |

## Installation

```bash
pip install .
# or
uv pip install .
```

## Usage

```python
from color_conversions import ncs_to_rgb, load_ral_colors, ral_to_rgb

ncs_to_rgb("NCS S 0580-Y10R")   # {'r': 255, 'g': 202, 'b': 32}
ncs_to_rgb("not a code")        # False

ral = load_ral_colors()         # load once, reuse
ral_to_rgb("RAL 1000", ral)     # (0.8, 0.772..., 0.560...)
ral_to_rgb("1000", ral)         # same; "RAL1000" works too
ral_to_rgb("RAL 9999", ral)     # (None, None, None)
```

Every lookup system works the same way: `load_<system>_colors()` returns a dict, and
`<system>_to_rgb(code, colors)` looks a code up in it, ignoring case and surrounding whitespace.
The systems are `ral`, `profel`, `db`, `bs` and `granit`.

### Return formats differ

- `ncs_to_rgb` returns a dict of **0–255 ints**, or `False` if the code is invalid.
- The lookup functions return a tuple of **0–1 floats**, or `(None, None, None)` if the code is unknown.

### NCS input

`NCS`, the `S` prefix, spaces and parentheses are optional: `NCS S 0580-Y10R`, `S0580-Y10R`
and `0580-Y10R` all give the same result. Neutral colors use `N` (`S 9000-N`). The hue must
follow the NCS order Y→R→B→G→Y, so `Y10B` is rejected.

## Adding colors

The tables are in `src/color_conversions/data/*.csv`, with semicolon-separated columns
`code; R-G-B; description` and a header row.

## Tests

```bash
uv run --with pytest pytest
```
