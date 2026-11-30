SYNTHETIC BANGLADESH DENGUE CLINICAL SCENARIO DATASET
100,000 fictional symptomatic dengue encounters, all assumed dengue cases. No actual patients, hospitals, diagnostic tests or surveillance observations are included. No calendar year is represented. Not nationally representative. No controls; cannot evaluate dengue diagnosis or prevalence. No ethics approval is asserted.

Generation: fixed-seed NumPy simulation; see generate.py for every numerical assumption. Geography, age, seasonality, comorbidities, latent risk, laboratory distributions and outcomes are illustrative, not fitted or calibrated to Bangladesh patient data. The literature informed variable selection and qualitative direction only. WHO-inspired severity uses simulated follow-up events; warning signs are incomplete because serial blood counts are absent. Outcomes are imposed by the generator, not discovered. Zero missing values by design; real-world missingness is not modelled. Quality checks are structural only, not clinical validation.

Sources for variable selection:
https://doi.org/10.1186/s12879-025-10792-y (Bangladesh clinical study, 1,313 patients; platelet and ALT relevance)
https://www.who.int/emergencies/outbreak-toolkit/disease-outbreak-toolboxes/dengue-outbreak-toolbox (warning signs and severe dengue categories)

Open CSV in Jamovi, SPSS or Excel. Set binary fields to nominal, continuous measures to scale, identifiers to ID. Use presentation features only for simulated prognostic analyses; do not use follow-up outcomes or derived severity classes as predictors. Suitable for demonstrating methods or scenario comparisons, not estimating actual Bangladesh risk factors, clinical efficacy, mortality, or diagnostic accuracy. For publication, predefine a simulation question, justify/calibrate parameters, compare with independent real evidence, and perform sensitivity analyses across parameter settings and seeds. Synthetic sample size is not real evidence. Do not use for patient care.

Reproduce: Python 3 with NumPy, run python generate.py. All files are UTF-8 CSV or plain text.
