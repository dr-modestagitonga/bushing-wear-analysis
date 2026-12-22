# Bushing Wear Analysis

[![tests](https://github.com/dr-modestagitonga/bushing-wear-analysis/actions/workflows/tests.yml/badge.svg)](https://github.com/dr-modestagitonga/bushing-wear-analysis/actions/workflows/tests.yml)
[![licence: MIT](https://img.shields.io/badge/licence-MIT-7b1931.svg)](LICENSE)

**Wear rate, clearance growth and uncertainty from replicated bronze bushing tests.**

A finer bore finish costs machining time. Whether it pays depends on how much wear it saves and how sure that saving is. This package turns clearance readings into a wear rate for each specimen, compares two finishes with a confidence interval, and says when more specimens are needed before deciding.

![Result of the example](docs/figure.png)

## Install

```bash
git clone https://github.com/dr-modestagitonga/bushing-wear-analysis.git
cd bushing-wear-analysis
pip install -e ".[dev]"
```

Python 3.10 or later.

## Use

```python
from bushing_wear import clearance_growth, compare_finishes, simulate

km, rough = simulate(rate=1.30, seed=4)
km, fine = simulate(rate=0.95, seed=5)
rates = [[clearance_growth(km, s, running_in_km=4).rate for s in g] for g in (rough, fine)]
result = compare_finishes(*rates)
print(result.verdict(worthwhile=0.10))
```

Run `python examples/demo.py` to redraw the figure. It prints:

```text
rough bore: 1.29 um/km, mean of 6 specimens
fine bore: 0.93 um/km, mean of 6 specimens
difference 0.37 um/km, 95% interval 0.18 to 0.56
finer finish must save 0.10 um/km to pay: justified
finer finish must save 0.30 um/km to pay: undecided: test more specimens
specimens per finish to detect 0.20 um/km: 10
```

## How it is checked

- Specific wear rate matches a hand calculation.
- Leaving running-in out removes a known bias.
- The 95% interval contains the true difference in 92% to 98% of 400 simulated studies.
- The specimen count matches the standard table value of 17 per group.

Run the checks with `pytest`.

## Limits

- **The example data is simulated.** It is not a result from my bushing tests.
- Clearance growth is treated as steady after running-in. Check the plot before trusting the rate.
- It compares wear only. It does not tell abrasive from adhesive wear, which needs a microscope.

## Background

This project relates to my current study of locally machined bronze bushings. It is new code written in 2026 with simulated examples. It does not contain thesis code, plant records or research data.

## References

- Archard, J. F. (1953). Contact and rubbing of flat surfaces. *Journal of Applied Physics*, 24(8), 981-988.
- JCGM 100:2008, *Guide to the expression of uncertainty in measurement*.

## Author

**Dr. Modesta Gitonga**, Senior Lecturer in Mechanical Engineering, JKUAT, Kenya
[ORCID](https://orcid.org/0009-0000-1687-0674) · [GitHub](https://github.com/dr-modestagitonga) · [LinkedIn](https://www.linkedin.com/in/dr-modesta-nkatha-b49b52457/)

Code, tests and documentation were prepared with help from Claude, an AI assistant by Anthropic. The author is responsible for the work.

To cite it, use the "Cite this repository" button on GitHub or [CITATION.cff](CITATION.cff). Released under the [MIT Licence](LICENSE).


## Related paper

M. Gitonga, "Detecting wear in steam turbine journal bearings: hydrodynamic modelling of film, stability and the smallest wear depth that shaft-position and vibration sensors can reveal," preprint, December 2026. DOI: [10.6084/m9.figshare.35466931](https://doi.org/10.6084/m9.figshare.35466931). [Read the PDF](paper/Gitonga_2026_Journal_Bearing_Wear.pdf).

The preprint has not been peer reviewed. It is shared under CC BY 4.0; the code in this repository keeps its own licence. The paper's own simulation and analysis scripts are not in this repository.

