# Third-party notices

`src/sentinel/simulator.py` adapts code from *Reproducible Machine Learning for Credit Card Fraud Detection — Practical Handbook* by Yann-Aël Le Borgne, Wissam Siblini, Bertrand Lebichot, and Gianluca Bontempi.

Source: https://github.com/Fraud-Detection-Handbook/fraud-detection-handbook
Commit: `81cf7d1714bb7b2f5b496407d9055d91dc68dc25`
Notebook: `Chapter_3_GettingStarted/SimulatedDataset.ipynb`
Notebook SHA-256: `3906c03740e37ecf1606f548fa937a2e8664127f76a54edad43d1bd64e9a731b`

Adapted 2026-12-04: extracted six reviewed functions, replaced pandas groupby.apply with explicit profile iteration, and forwarded start_date to transaction generation. Upstream fraud scenarios retained. No downloaded pickle files are executed. The notebook itself is not run. Source distributions include the adapted Python and full upstream LICENSE.

Sentinel code is distributed under GPL-3.0-only. The preserved upstream LICENSE also specifies separate terms for upstream prose; no upstream prose is reproduced as Sentinel documentation. Generated data describes fictional activity and contains no real customer records. Existing upstream raw datasets are not redistributed.
