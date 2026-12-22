"""Random Forest classification inside each cluster (Tables 2-4 and Figure 3 of the article).

For every cluster, the compounds that carry the target indication are labelled 1 and
all others 0. A Random Forest is trained on a stratified 80/20 split (100 trees,
random_state=42) and evaluated on the held-out 20 %. The trained model is then applied
to the compounds of the cluster that lack the indication; those predicted as 1 with the
default 0.5 threshold are the candidates for repositioning.

Run the clustering scripts first (they write results/farmacos_clusterizados_*_SIN_F.xlsx).
Outputs (in results/): classification_results.csv, candidates.csv, confusion_matrices.png
and the trained models (results/models/*.pkl).
"""
from pathlib import Path

import joblib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "database"
RES = ROOT / "results"
(RES / "models").mkdir(parents=True, exist_ok=True)

FEATURES = ["Molecular Weight", "Targets", "AlogP", "Polar Surface Area", "HBA", "HBD",
            "#RO5 Violations", "#Rotatable Bonds", "QED Weighted", "Aromatic Rings"]
INDICATIONS = [f"Indicacion{i}" for i in range(1, 8)]

# (algorithm, results file, cluster column, cluster id, target indication or None = most frequent)
RUNS = [
    ("K-Means", "farmacos_clusterizados_kmeans_SIN_F.xlsx", "Cluster_K3", 0, None),
    ("K-Means", "farmacos_clusterizados_kmeans_SIN_F.xlsx", "Cluster_K3", 1, None),
    ("K-Means", "farmacos_clusterizados_kmeans_SIN_F.xlsx", "Cluster_K3", 2, None),
    ("GMM", "farmacos_clusterizados_gmm_SIN_F.xlsx", "GMM_Cluster", 0, None),
    ("GMM", "farmacos_clusterizados_gmm_SIN_F.xlsx", "GMM_Cluster", 1, None),
    ("Mean-Shift", "farmacos_clusterizados_meanshift_SIN_F.xlsx", "MeanShift_Cluster", 0, "Antibacterial"),
    ("Mean-Shift", "farmacos_clusterizados_meanshift_SIN_F.xlsx", "MeanShift_Cluster", 0, "Antineoplastic"),
    ("Mean-Shift", "farmacos_clusterizados_meanshift_SIN_F.xlsx", "MeanShift_Cluster", 0, "Antihypertensive"),
    ("Mean-Shift", "farmacos_clusterizados_meanshift_SIN_F.xlsx", "MeanShift_Cluster", 0, "Anti-Inflammatory"),
]
# Runs shown as confusion matrices in Figure 3 (index into RUNS)
FIGURE3 = [1, 5, 6]

names = pd.read_csv(DB / "compound_names.csv").set_index("ChEMBL ID")["Name"]
rows, candidates, matrices = [], [], {}

for k, (alg, fname, col, cl, ind) in enumerate(RUNS):
    df = pd.read_excel(RES / fname)
    d = df[df[col] == cl].copy()
    if ind is None:  # predominant = most frequent indication in the cluster
        ind = d[INDICATIONS].stack().value_counts().index[0]
    d["y"] = d[INDICATIONS].apply(lambda r: 1 if ind in r.values else 0, axis=1)
    X_tr, X_te, y_tr, y_te = train_test_split(d[FEATURES], d["y"], test_size=0.2,
                                              random_state=42, stratify=d["y"])
    clf = RandomForestClassifier(n_estimators=100, random_state=42).fit(X_tr, y_tr)
    pred = clf.predict(X_te)
    P, R, F, _ = precision_recall_fscore_support(y_te, pred, zero_division=0)
    tag = f"{alg} cluster {cl}"
    for c in (0, 1):
        rows.append({"algorithm": alg, "cluster": cl, "indication": ind, "class": c,
                     "n_cluster": len(d), "n_positive": int(d["y"].sum()),
                     "precision": round(P[c], 2), "recall": round(R[c], 2), "f1": round(F[c], 2)})
    matrices[k] = (tag, ind, confusion_matrix(y_te, pred))
    joblib.dump(clf, RES / "models" / f"rf_{alg.lower().replace('-', '')}_cluster{cl}_{ind.lower()}.pkl")

    # candidates: compounds of the cluster without the indication predicted as positive
    neg = d[d["y"] == 0].copy()
    neg["probability"] = clf.predict_proba(neg[FEATURES])[:, 1]
    hit = neg[clf.predict(neg[FEATURES]) == 1]
    for _, r in hit.iterrows():
        candidates.append({"algorithm": alg, "cluster": cl, "predicted_indication": ind,
                           "ChEMBL ID": r["ChEMBL ID"], "name": names.get(r["ChEMBL ID"]),
                           "original_indications": "; ".join(str(r[c]) for c in INDICATIONS if pd.notna(r[c])),
                           "probability": round(r["probability"], 2)})

pd.DataFrame(rows).to_csv(RES / "classification_results.csv", index=False)
pd.DataFrame(candidates).sort_values(["algorithm", "cluster", "predicted_indication", "probability"],
                                     ascending=[True, True, True, False]).to_csv(RES / "candidates.csv", index=False)

fig, axes = plt.subplots(1, len(FIGURE3), figsize=(12, 4))
for ax, k in zip(axes, FIGURE3):
    tag, ind, cm = matrices[k]
    ax.imshow(cm, cmap="Blues")
    for (i, j), v in np.ndenumerate(cm):
        ax.text(j, i, v, ha="center", va="center")
    ax.set_xticks([0, 1], [f"Not {ind}", ind], rotation=30)
    ax.set_yticks([0, 1], [f"Not {ind}", ind])
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    ax.set_title(f"{tag}: {ind}")
plt.tight_layout()
plt.savefig(RES / "confusion_matrices.png", dpi=200)
print(pd.DataFrame(rows).to_string(index=False))
print(f"\n{len(candidates)} compounds flagged; see results/candidates.csv")
