[![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/UCB-stat159-f26/final-project-team-18/HEAD?urlpath=lab)

# When Does Berkeley Police Activity Happen?

*STAT 159, Fall 2026 · Team 18*

Police work in Berkeley gets started in two very different ways. Sometimes a resident calls for help, and sometimes an officer decides to stop someone. We wanted to know whether these two kinds of activity happen at the same times of day and week, and where arrests and traffic collisions fit in.

Put simply: **does police activity follow when the public needs help, or when officers choose to act?**

Access our website here: https://ucb-stat159-f26.github.io/final-project-team-18/

## What we looked at

We used four datasets from the [Berkeley Police Transparency Hub](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/) and broke each one down by hour of day, day of week, and month so we could compare them side by side.

- **`01_calls.ipynb`**: when residents call the police, and whether the kinds of calls change over the day
- **`02_stops.ipynb`**: when officers make stops, and whether stop outcomes change by time
- **`03_collisions.ipynb`**: when collisions happen, and whether stops line up with them
- **`04_arrests.ipynb`**: whether arrests look more like the call pattern or the stop pattern

**`main.ipynb`** pulls everything together into one write-up, and **`contributions.ipynb`** covers who did what and what we learned.

One caveat up front: BPD only publishes the last few weeks of arrests, so our arrests data covers just Oct 31 – Nov 25, 2026. The other datasets go back much further.

## Running it yourself

The easiest way is to click the **launch binder** badge above. It opens everything in your browser, no setup needed.

To run it on your own machine or a JupyterHub:

```bash
git clone https://github.com/UCB-stat159-f26/final-project-team-18.git
cd final-project-team-18
make env     # builds the proj03 environment and Jupyter kernel (takes a few minutes)
make all     # runs every notebook from start to finish
make test    # runs the tests for our shared functions
```

When you open a notebook, pick the **Python (proj03)** kernel.

## How the repo is organized

- `data/raw/`: the original BPD files
- `data/processed/`: cleaned versions with time columns added
- `figures/`: every saved chart (the main notebook reads them from here)
- `src/timeutils.py`: shared helper functions every notebook uses
- `tests/`: tests for those functions

## License and AI use

See [LICENSE](LICENSE) and [ai-documentation.txt](ai-documentation.txt).
