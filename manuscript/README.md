# FARE-Dengue manuscript project

Original methodological simulation research, journal-neutral LaTeX. Compile main.tex with pdfLaTeX + BibTeX (Overleaf handles this automatically). supplementary.tex compiles separately. All numerical results in the manuscript come from the supplied execution logs or original generator; full local CSVs were not available for inspection. The figure PDFs themselves have not been supplied; the manuscript includes exact filenames, captions and cross-references with a visible missing-file fallback so it can compile now. No fabricated figures or results are included.

## Assemble with your local results
Extract this ZIP into E:\Dengue\FARE_Dengue_Manuscript (the directory containing main.tex). Run the included PowerShell script from that directory, or manually copy the 12 PDF files from E:\Dengue\Publication_Figures into figures/ and the contents of E:\Dengue\Publication_Tables into tables/. Zip the assembled folder and upload to Overleaf. No new simulation or model fitting is needed.

## Before submission
- Inspect all figures and reconcile tables and individual-policy confidence intervals with the full local outputs. The main text contains the logged paired confidence intervals; the individual-policy intervals are available in your existing CSV and figure, not reconstructed.
- Confirm author list, affiliations, funding, conflicts, CRediT contributions and institutional ethics requirements. No author roles, funding declarations or approval numbers have been invented.
- Deposit the complete frozen analysis scripts, manifests, data and output files in a suitable public repository and replace the draft availability statement with its real link. The generator in this package is the original supplied file, not the complete analysis pipeline.
- Literature review is targeted rather than systematic; no first-of-kind claim is made. The work is entirely synthetic and does not demonstrate clinical effectiveness or national representativeness.
- Verify the precise logistic regularisation/solver settings and package versions against your Step 6 script before submission; these were not fully documented in the available logs.
