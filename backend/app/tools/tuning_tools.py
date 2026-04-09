"""Hyperparameter tuning tools — RandomizedSearchCV with predefined param grids."""

import json
import numpy as np
from sklearn.model_selection import RandomizedSearchCV

from app.tools.ml_tools import (
    _get_model_instance, _prepare_data, CLASSIFIER_TYPES, REGRESSOR_TYPES,
)


PARAM_GRIDS = {
    "random_forest_classifier": {
        "n_estimators": [50, 100, 200, 300, 500],
        "max_depth": [3, 5, 8, 12, 20, None],
        "min_samples_split": [2, 5, 10, 15, 20],
        "min_samples_leaf": [1, 2, 4, 8, 10],
    },
    "random_forest_regressor": {
        "n_estimators": [50, 100, 200, 300, 500],
        "max_depth": [3, 5, 8, 12, 20, None],
        "min_samples_split": [2, 5, 10, 15, 20],
        "min_samples_leaf": [1, 2, 4, 8, 10],
    },
    "gradient_boosting_classifier": {
        "n_estimators": [50, 100, 200, 300, 500],
        "max_depth": [3, 4, 5, 7, 10],
        "learning_rate": [0.01, 0.05, 0.1, 0.15, 0.2, 0.3],
        "subsample": [0.6, 0.7, 0.8, 0.9, 1.0],
    },
    "gradient_boosting_regressor": {
        "n_estimators": [50, 100, 200, 300, 500],
        "max_depth": [3, 4, 5, 7, 10],
        "learning_rate": [0.01, 0.05, 0.1, 0.15, 0.2, 0.3],
        "subsample": [0.6, 0.7, 0.8, 0.9, 1.0],
    },
    "logistic_regression": {
        "C": [0.01, 0.1, 1, 10, 100],
        "penalty": ["l1", "l2"],
        "solver": ["liblinear", "saga"],
    },
    "svm_classifier": {
        "C": [0.1, 1, 10, 50, 100],
        "kernel": ["rbf", "linear", "poly"],
        "gamma": ["scale", "auto"],
    },
    "svr": {
        "C": [0.1, 1, 10, 50, 100],
        "kernel": ["rbf", "linear", "poly"],
        "gamma": ["scale", "auto"],
    },
    "knn_classifier": {
        "n_neighbors": [3, 5, 7, 11, 15, 21, 30],
        "weights": ["uniform", "distance"],
        "metric": ["euclidean", "manhattan"],
    },
    "knn_regressor": {
        "n_neighbors": [3, 5, 7, 11, 15, 21, 30],
        "weights": ["uniform", "distance"],
        "metric": ["euclidean", "manhattan"],
    },
    "linear_regression": {},
}


async def tune_hyperparameters(input_data: dict, context: dict, results: dict) -> str:
    try:
        model_type = input_data["model_type"]
        target_column = input_data.get("target_column") or context.get("target_column")
        n_iter = input_data.get("n_iter", 30)

        if not target_column:
            return "Error: No target column specified."

        X_train, X_test, y_train, y_test = _prepare_data(context, results, target_column)

        param_grid = PARAM_GRIDS.get(model_type, {})
        if not param_grid:
            return f"No parameter grid defined for '{model_type}'. Training with defaults."

        model = _get_model_instance(model_type)
        scoring = "accuracy" if model_type in CLASSIFIER_TYPES else "r2"

        search = RandomizedSearchCV(
            model,
            param_distributions=param_grid,
            n_iter=min(n_iter, _grid_size(param_grid)),
            scoring=scoring,
            cv=5,
            random_state=42,
            n_jobs=-1,
        )
        search.fit(X_train, y_train)

        best_model = search.best_estimator_
        results.setdefault("trained_models", {})[model_type + "_tuned"] = best_model

        y_pred = best_model.predict(X_test)

        if model_type in CLASSIFIER_TYPES:
            from sklearn.metrics import accuracy_score, f1_score
            metrics = {
                "accuracy": round(accuracy_score(y_test, y_pred), 4),
                "f1": round(f1_score(y_test, y_pred, average="weighted", zero_division=0), 4),
            }
        else:
            from sklearn.metrics import r2_score, mean_squared_error
            metrics = {
                "r2": round(r2_score(y_test, y_pred), 4),
                "rmse": round(np.sqrt(mean_squared_error(y_test, y_pred)), 4),
            }

        results.setdefault("model_metrics", {})[model_type + "_tuned"] = metrics

        # Convert numpy types to native Python for JSON serialization
        best_params = {k: _to_native(v) for k, v in search.best_params_.items()}

        return json.dumps({
            "model_type": model_type,
            "best_params": best_params,
            "best_cv_score": round(search.best_score_, 4),
            "test_metrics": metrics,
            "n_iterations": min(n_iter, _grid_size(param_grid)),
        })
    except Exception as e:
        return f"Error tuning hyperparameters: {e}"


async def get_param_grid(input_data: dict, context: dict, results: dict) -> str:
    model_type = input_data["model_type"]
    grid = PARAM_GRIDS.get(model_type, {})
    if not grid:
        return f"No parameter grid defined for '{model_type}'."

    # Convert for display
    display_grid = {}
    for k, v in grid.items():
        display_grid[k] = [_to_native(x) for x in v]

    return json.dumps({"model_type": model_type, "param_grid": display_grid})


def _grid_size(grid: dict) -> int:
    size = 1
    for v in grid.values():
        size *= len(v)
    return size


def _to_native(val):
    if isinstance(val, (np.integer,)):
        return int(val)
    if isinstance(val, (np.floating,)):
        return float(val)
    if isinstance(val, np.ndarray):
        return val.tolist()
    return val
