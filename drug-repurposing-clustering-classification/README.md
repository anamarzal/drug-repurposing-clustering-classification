# Drug Repositioning via Clustering and Classification of Molecular Physicochemical Descriptors

This project presents a machine learning approach for drug repositioning based on molecular physicochemical descriptors retrieved from the ChEMBL database, combining unsupervised clustering and supervised classification.

## Project Summary

1. **Data Source**: Physicochemical descriptors and therapeutic indications of pharmaceutical compounds were extracted from ChEMBL (https://www.ebi.ac.uk/chembl/).
2. **Clustering Analysis**: Four clustering algorithms (K-Means, GMM, MeanShift, and DBSCAN) were applied to analyze how compounds group within the physicochemical feature space.
3. **Indication Profiling**: For each resulting cluster, the most predominant therapeutic indications were identified.
4. **Classification & Repositioning**:
   - A Random Forest classifier was trained on the identified predominant therapeutic indications.
   - The trained model was applied to the compounds within each cluster that did NOT originally carry that predominant indication.
   - Compounds predicted positive by the model were identified as potential candidates for drug repositioning.

## Repository structure

```
database/
  farmacos_preparadosCOMPROBACION.xlsx   prepared dataset used in the article (2960 compounds, normalized, with fingerprints)
  compound_names.csv                     ChEMBL ID -> compound name
  raw/BD.json, raw/BD_indicaciones.json  ChEMBL data before preparation (indications retrieved via the ChEMBL API)
preprocessing/   steps 01-05: from the ChEMBL export to the prepared dataset
clustering/      K-Means, GMM, Mean-Shift and DBSCAN (each script has a section with and a section without fingerprints)
classification/  classify.py (Tables 2-4, Figure 3 and the candidate list); clasificacion_original_commented.py is the original exploratory code
models/          Random Forest models used by the demonstration app
results_expected/  outputs of classify.py obtained when re-running everything, to compare with your own run
```

## How to reproduce the results

Tested with Python 3.13 and the package versions in `requirements-analysis.txt` (`pip install -r requirements-analysis.txt`).
Run every script from the repository root; paths are resolved automatically.

1. **Clustering** (uses `database/farmacos_preparadosCOMPROBACION.xlsx`):
   ```
   python clustering/clusteringKmeans.py
   python clustering/clusteringGMM.py
   python clustering/clusteringMeanShift.py
   python clustering/clusteringHDBSCAN.py
   ```
   Each script writes `results/farmacos_clusterizados_*_{CON_F,SIN_F}.xlsx` (with / without fingerprints). The sections
   with fingerprints (2058 columns) are slow, especially GMM and Mean-Shift (tens of minutes). The article's results
   use the `SIN_F` files, i.e. the second section of each script. Plots open with `plt.show()`; set
   `MPLBACKEND=Agg` to run without windows.
2. **Classification:**
   ```
   python classification/classify.py
   ```
   It writes `results/classification_results.csv` (Tables 2-4), `results/candidates.csv` (compounds predicted as positive,
   with probability), `results/confusion_matrices.png` and the trained models in `results/models/`.
   Compare with `results_expected/`.

Seeds are fixed (`random_state=42`) in K-Means, GMM, train/test split and Random Forest. The classifier uses a stratified
80/20 split, 100 trees and the default 0.5 decision threshold.

### Choices that determine the article's numbers
- GMM: the number of components is chosen by the best Silhouette score (2 components).
- Mean-Shift: bandwidth 1 (3 clusters, 2891 / 38 / 31 compounds).
- DBSCAN: eps = 0.5, min_samples = 10 (one cluster of 2908 compounds and 52 noise points).
- Predominant indication of a cluster = its most frequent indication; no minimum frequency. For Mean-Shift, four frequent
  indications of Cluster 0 are analyzed separately.
- A compound is labelled positive if the target indication appears in any of its seven indication columns, with an exact
  string match (so labels such as "Antibacterial (veterinary)" count as negative; see the discussion in the article).

## Rebuilding the prepared dataset (optional)

`database/farmacos_preparadosCOMPROBACION.xlsx` is provided, so this is only needed to audit the preparation:

| Step | Script | Input | Output |
|---|---|---|---|
| 01 | `preprocessing/01_filter_missing_values.py` | ChEMBL export `database/raw/BD.xlsx` (not included) | `database/raw/BD.json` (9928 compounds, provided) |
| 02 | `preprocessing/02_get_indications_chembl_api.py` | `BD.json` | `BD_indicaciones.json` (provided; the API step takes about 1.5 h) |
| 03 | `preprocessing/03_remove_compounds_without_indications.py` | `BD_indicaciones.json` | `database/intermediate/farmacos.json` |
| 04 | `preprocessing/04_clean_empty_indication_fields.py` | `farmacos.json` | `database/intermediate/farmacos_limpios.json` (2960 compounds) |
| 05 | `preprocessing/05_normalize_and_fingerprints.py` | `farmacos_limpios.json` | `database/farmacos_preparadosCOMPROBACION.xlsx` |

Steps 03 to 05 reproduce the provided prepared dataset exactly. Normalization: Min-Max for all descriptors except AlogP
(Z-score); QED weighted is used unscaled. Fingerprints are 2048-bit RDKit topological fingerprints (`RDKFingerprint`).
