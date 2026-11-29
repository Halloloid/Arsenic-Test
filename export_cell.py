# ===== Paste as the LAST cell of your Colab notebook and run it =====
import joblib, json
from google.colab import files

joblib.dump(final_model, "model.pkl")

keep = [c for c in ["lat", "lon", "depth", "arsenic", "unsafe", "zone"] if c in df.columns]
df[keep].to_csv("wells.csv", index=False)

meta = {
    "features": list(FEATURES),
    "threshold": float(thr),
    "best_model": str(best),
    "medians": {f: float(df[f].median()) for f in FEATURES},
    "lat_range": [float(df.lat.min()), float(df.lat.max())],
    "lon_range": [float(df.lon.min()), float(df.lon.max())],
    "depth_range": [float(df.depth.min()), float(df.depth.max())] if "depth" in df.columns else None,
    "n_wells": int(len(df)),
    "roc_auc": float(roc_auc_score(y, oof[best])),
    "pr_auc": float(average_precision_score(y, oof[best])),
    "baseline_acc": float(max(y.mean(), 1 - y.mean())),
    "metrics": acc.reset_index().rename(columns={"index": "Cut-off"}).to_dict(orient="records"),
    "budget": [int(b) for b in budget],
    "curves": {k: [float(v) for v in c] for k, c in curves.items()},
    "bandit_summary": summary.reset_index().rename(columns={"index": "Policy"}).to_dict(orient="records"),
}
json.dump(meta, open("meta.json", "w"), indent=2)

for f in ["model.pkl", "wells.csv", "meta.json"]:
    files.download(f)
