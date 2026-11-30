# Bangladesh Dengue

This study uses 100,000 synthetic records to evaluate severe-dengue risk prediction and compare triage policies when referral capacity is limited. FARE evaluates the trade-off between identifying severe cases and reducing geographic disparities in sensitivity.

## Study workflow

```mermaid
flowchart TD
    A["Synthetic Bangladesh dengue dataset"] --> B["Development and validation cohorts"]
    A --> C["Held-out test cohort (2022–2024)"]
    B --> D["Fit and validate a logistic regression risk model"]
    D --> E["Compare risk-based allocation and FARE under capacity limits"]
    C --> F["Evaluate risk prediction and triage on held-out data"]
    E --> F
    F --> G["Report discrimination, calibration, sensitivity and geographic gaps"]
    E --> H["Repeat the evaluation on 30 independently generated synthetic cohorts"]
```

The development, validation and held-out test cohorts contain 60,000, 20,000 and 20,000 records, respectively. The study evaluates a 29-predictor logistic regression model and compares allocation policies at a range of capacity and equity targets. All study results are based on synthetic data.

## Repository contents

- [Dataset documentation and generator](dataset/README.txt)
- [Synthetic dataset archive parts](dataset/archive-parts)
- [FARE manuscript and supplementary LaTeX sources](manuscript/README.md)

## Extract the synthetic dataset

After cloning the repository, run this command from its root with Python 3. It reassembles the original archive, verifies its SHA-256 checksum and extracts the CSV and supporting files to `dataset/`.

```console
python dataset/extract_dataset.py
```
