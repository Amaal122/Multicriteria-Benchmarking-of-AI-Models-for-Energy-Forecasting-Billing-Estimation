"""Benchmark de départ du projet 2 sur le compteur agrégé EM_VIRTUAL.

Exécution depuis la racine du projet :
    python PHASE1_RESULTATS/benchmark_projet2.py

Dépendances : pandas, numpy, scikit-learn.
Le script crée les scores dans PHASE1_RESULTATS/benchmark_scores.csv.
"""
from pathlib import Path
import time

import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.multioutput import MultiOutputRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVR
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "serie_15min_nettoyee.csv"
OUT = ROOT / "benchmark_scores.csv"
TARGETS = [
    "energie_active_kwh",
    "energie_reactive_kvarh",
    "puissance_active_max_kw",
    "puissance_apparente_max_kva",
]
PHYSICAL = TARGETS
HORIZON = 1  # un pas de 15 minutes
TRAIN_END = pd.Timestamp("2024-12-31 23:45:00")
VALID_END = pd.Timestamp("2025-06-30 23:45:00")


def load_features():
    df = pd.read_csv(SOURCE, sep=";")
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    df = df.dropna(subset=["timestamp"]).sort_values("timestamp").drop_duplicates("timestamp")
    df = df.set_index("timestamp")
    # Insérer explicitement les horodatages absents : shift(96) doit signifier
    # exactement 24 h, et non 96 lignes disponibles à travers une longue coupure.
    regular_index = pd.date_range(df.index.min(), df.index.max(), freq="15min")
    df = df.reindex(regular_index)
    # Décalage des cibles : chaque ligne décrit t, la cible est t+15 min.
    for col in PHYSICAL:
        for lag in (0, 1, 4, 95, 96, 672):
            df[f"{col}_lag{lag}"] = df[col].shift(lag)
        df[f"target_{col}"] = df[col].shift(-HORIZON)
    # Les variables de calendrier du CSV sont à t. On recalcule celles de t+15 min
    # pour éviter une erreur de frontière lors du changement de jour/semaine.
    future = df.index + pd.Timedelta(minutes=15)
    minutes = future.hour * 60 + future.minute
    dow = future.dayofweek
    doy = future.dayofyear
    df["future_hour_sin"] = np.sin(2 * np.pi * minutes / 1440)
    df["future_hour_cos"] = np.cos(2 * np.pi * minutes / 1440)
    df["future_dow_sin"] = np.sin(2 * np.pi * dow / 7)
    df["future_dow_cos"] = np.cos(2 * np.pi * dow / 7)
    df["future_doy_sin"] = np.sin(2 * np.pi * doy / 365.25)
    df["future_doy_cos"] = np.cos(2 * np.pi * doy / 365.25)
    df["future_weekend"] = (dow >= 5).astype(int)
    features = [c for c in df if "_lag" in c or c.startswith("future_")]
    target_cols = [f"target_{c}" for c in TARGETS]
    data = df[features + target_cols].replace([np.inf, -np.inf], np.nan)
    # Garder des observations réellement mesurées; pas d'imputation de la cible.
    data = data.dropna(subset=features + target_cols)
    train = data.loc[data.index <= TRAIN_END]
    valid = data.loc[(data.index > TRAIN_END) & (data.index <= VALID_END)]
    test = data.loc[data.index > VALID_END]
    if min(len(train), len(valid), len(test)) == 0:
        raise ValueError("Un des segments temporels est vide. Vérifier les dates et la couverture des données.")
    return features, target_cols, train, valid, test


def metric_row(model_name, split_name, y, pred):
    rows = []
    for i, target in enumerate(TARGETS):
        actual = y[:, i]
        estimate = pred[:, i]
        nonzero = np.abs(actual) > 1e-8
        wape_den = np.sum(np.abs(actual))
        rows.append({
            "modele": model_name,
            "segment": split_name,
            "cible": target,
            "n": len(actual),
            "MAE": mean_absolute_error(actual, estimate),
            "RMSE": np.sqrt(mean_squared_error(actual, estimate)),
            "R2": r2_score(actual, estimate),
            "MAPE_nonzero_pct": (100 * np.mean(np.abs((actual[nonzero] - estimate[nonzero]) / actual[nonzero]))
                                 if nonzero.any() else np.nan),
            "WAPE_pct": (100 * np.sum(np.abs(actual - estimate)) / wape_den if wape_den else np.nan),
        })
    return rows


def main():
    features, target_cols, train, valid, test = load_features()
    x_train, y_train = train[features].to_numpy(), train[target_cols].to_numpy()
    x_valid, y_valid = valid[features].to_numpy(), valid[target_cols].to_numpy()
    x_test, y_test = test[features].to_numpy(), test[target_cols].to_numpy()
    # Les choix de paramètres sont fixes pour ce premier benchmark reproductible.
    models = {
        "RandomForest": RandomForestRegressor(n_estimators=150, min_samples_leaf=2,
                                               max_features=0.8, n_jobs=-1, random_state=42),
        "ExtraTrees": ExtraTreesRegressor(n_estimators=150, min_samples_leaf=2,
                                           max_features=0.8, n_jobs=-1, random_state=42),
        "HistGradientBoosting": MultiOutputRegressor(
            HistGradientBoostingRegressor(max_iter=150, max_leaf_nodes=31,
                                          l2_regularization=1.0, random_state=42), n_jobs=-1),
        # SVR RBF est coûteux en mémoire/temps : sous-échantillonnage du train à 5 000 lignes.
        "SVR_sampled": make_pipeline(StandardScaler(), MultiOutputRegressor(
            SVR(C=10.0, epsilon=0.05, kernel="rbf"), n_jobs=-1)),
    }
    all_rows = []
    # Les deux baselines n'ont pas d'entraînement.
    for split_name, frame in (("validation", valid), ("test", test)):
        actual = frame[target_cols].to_numpy()
        for name, lag in (("Persistance", 0), ("Persistance_24h", 95)):
            pred = np.column_stack([frame[f"{target}_lag{lag}"].to_numpy() for target in TARGETS])
            all_rows.extend(metric_row(name, split_name, actual, pred))

    for name, model in models.items():
        start = time.perf_counter()
        if name == "SVR_sampled" and len(x_train) > 5000:
            ix = np.linspace(0, len(x_train) - 1, 5000, dtype=int)
            model.fit(x_train[ix], y_train[ix])
        else:
            model.fit(x_train, y_train)
        fit_seconds = time.perf_counter() - start
        for split_name, x, y in (("validation", x_valid, y_valid), ("test", x_test, y_test)):
            pred = model.predict(x)
            rows = metric_row(name, split_name, y, pred)
            for row in rows:
                row["temps_entrainement_s"] = fit_seconds
            all_rows.extend(rows)
        print(f"{name}: entraînement {fit_seconds:.1f} s")

    result = pd.DataFrame(all_rows)
    result.to_csv(OUT, index=False, encoding="utf-8-sig")
    print(f"Scores écrits dans : {OUT}")
    print(result[result["segment"] == "test"].to_string(index=False))
    print("Note : le test temporel sert à l'estimation finale; ne pas ajuster les modèles après consultation du test.")


if __name__ == "__main__":
    main()
