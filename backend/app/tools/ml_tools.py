"""Machine learning tools — training, evaluation, cross-validation, diagnostic charts."""

import json
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score, learning_curve
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    mean_squared_error, mean_absolute_error, r2_score,
    confusion_matrix, roc_curve, auc,
)
import plotly.express as px
import plotly.graph_objects as go
import plotly.figure_factory as ff


MODEL_MAP = {
    "logistic_regression": ("sklearn.linear_model", "LogisticRegression"),
    "random_forest_classifier": ("sklearn.ensemble", "RandomForestClassifier"),
    "gradient_boosting_classifier": ("sklearn.ensemble", "GradientBoostingClassifier"),
    "svm_classifier": ("sklearn.svm", "SVC"),
    "knn_classifier": ("sklearn.neighbors", "KNeighborsClassifier"),
    "linear_regression": ("sklearn.linear_model", "LinearRegression"),
    "random_forest_regressor": ("sklearn.ensemble", "RandomForestRegressor"),
    "gradient_boosting_regressor": ("sklearn.ensemble", "GradientBoostingRegressor"),
    "svr": ("sklearn.svm", "SVR"),
    "knn_regressor": ("sklearn.neighbors", "KNeighborsRegressor"),
}

CLASSIFIER_TYPES = {
    "logistic_regression", "random_forest_classifier",
    "gradient_boosting_classifier", "svm_classifier", "knn_classifier",
}

REGRESSOR_TYPES = {
    "linear_regression", "random_forest_regressor",
    "gradient_boosting_regressor", "svr", "knn_regressor",
}


def _get_model_instance(model_type: str):
    if model_type not in MODEL_MAP:
        raise ValueError(f"Unknown model type: {model_type}. Supported: {list(MODEL_MAP.keys())}")
    module_path, class_name = MODEL_MAP[model_type]
    import importlib
    module = importlib.import_module(module_path)
    cls = getattr(module, class_name)
    if model_type == "svm_classifier":
        return cls(probability=True)
    return cls()


def _prepare_data(context: dict, results: dict, target_column: str):
    """Prepare X, y with auto-encoding. Returns (X_train, X_test, y_train, y_test)."""
    if "X_train" in results:
        return results["X_train"], results["X_test"], results["y_train"], results["y_test"]

    df = context.get("transformed_dataframe", context["dataframe"]).copy()
    df = df.dropna(subset=[target_column])

    y = df[target_column]
    X = df.drop(columns=[target_column])

    # Drop high-cardinality string columns (IDs, names, etc.)
    for col in X.columns:
        if X[col].dtype == "object" and X[col].nunique() > 50:
            X = X.drop(columns=[col])

    # Label encode remaining categoricals
    label_encoders = {}
    for col in X.select_dtypes(include=["object", "category"]).columns:
        le = LabelEncoder()
        X[col] = le.fit_transform(X[col].astype(str))
        label_encoders[col] = le

    # Encode target if categorical
    target_encoder = None
    if y.dtype == "object" or y.dtype.name == "category":
        target_encoder = LabelEncoder()
        y = pd.Series(target_encoder.fit_transform(y.astype(str)), name=target_column)

    # Drop remaining NaN
    mask = X.notna().all(axis=1)
    X = X[mask]
    y = y[mask]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42,
        stratify=y if y.nunique() <= 20 else None,
    )

    results["X_train"] = X_train
    results["X_test"] = X_test
    results["y_train"] = y_train
    results["y_test"] = y_test
    results["feature_names"] = list(X.columns)
    results["label_encoders"] = label_encoders
    results["target_encoder"] = target_encoder

    return X_train, X_test, y_train, y_test


def _store_viz(results: dict, fig, chart_type: str, title: str):
    fig_json = json.loads(fig.to_json())
    results.setdefault("visualizations", []).append({
        "type": chart_type,
        "title": title,
        "plotly_json": fig_json,
    })


async def train_model(input_data: dict, context: dict, results: dict) -> str:
    try:
        model_type = input_data["model_type"]
        target_column = input_data.get("target_column") or context.get("target_column")
        if not target_column:
            return "Error: No target column specified."

        X_train, X_test, y_train, y_test = _prepare_data(context, results, target_column)

        model = _get_model_instance(model_type)
        model.fit(X_train, y_train)
        y_pred = model.predict(X_test)

        results.setdefault("trained_models", {})[model_type] = model

        if model_type in CLASSIFIER_TYPES:
            metrics = {
                "accuracy": round(accuracy_score(y_test, y_pred), 4),
                "precision": round(precision_score(y_test, y_pred, average="weighted", zero_division=0), 4),
                "recall": round(recall_score(y_test, y_pred, average="weighted", zero_division=0), 4),
                "f1": round(f1_score(y_test, y_pred, average="weighted", zero_division=0), 4),
            }
        else:
            metrics = {
                "rmse": round(np.sqrt(mean_squared_error(y_test, y_pred)), 4),
                "mae": round(mean_absolute_error(y_test, y_pred), 4),
                "r2": round(r2_score(y_test, y_pred), 4),
            }

        results.setdefault("model_metrics", {})[model_type] = metrics

        return json.dumps({
            "model_type": model_type,
            "metrics": metrics,
            "train_size": len(X_train),
            "test_size": len(X_test),
            "features_used": len(X_train.columns),
        })
    except Exception as e:
        return f"Error training {input_data.get('model_type', 'unknown')}: {e}"


async def cross_validate_model(input_data: dict, context: dict, results: dict) -> str:
    try:
        model_type = input_data["model_type"]
        target_column = input_data.get("target_column") or context.get("target_column")
        cv = input_data.get("cv", 5)

        X_train, X_test, y_train, y_test = _prepare_data(context, results, target_column)

        model = _get_model_instance(model_type)
        scoring = "accuracy" if model_type in CLASSIFIER_TYPES else "r2"

        scores = cross_val_score(model, X_train, y_train, cv=cv, scoring=scoring)

        cv_results = {
            "model_type": model_type,
            "scoring": scoring,
            "cv_folds": cv,
            "scores": [round(s, 4) for s in scores],
            "mean_score": round(scores.mean(), 4),
            "std_score": round(scores.std(), 4),
        }

        results.setdefault("cv_results", {})[model_type] = cv_results
        return json.dumps(cv_results)
    except Exception as e:
        return f"Error in cross-validation: {e}"


async def evaluate_model(input_data: dict, context: dict, results: dict) -> str:
    try:
        model_type = input_data["model_type"]
        model = results.get("trained_models", {}).get(model_type)
        if not model:
            return f"Error: Model '{model_type}' has not been trained yet."

        X_test = results["X_test"]
        y_test = results["y_test"]
        y_pred = model.predict(X_test)

        if model_type in CLASSIFIER_TYPES:
            metrics = {
                "accuracy": round(accuracy_score(y_test, y_pred), 4),
                "precision_weighted": round(precision_score(y_test, y_pred, average="weighted", zero_division=0), 4),
                "recall_weighted": round(recall_score(y_test, y_pred, average="weighted", zero_division=0), 4),
                "f1_weighted": round(f1_score(y_test, y_pred, average="weighted", zero_division=0), 4),
            }
        else:
            metrics = {
                "rmse": round(np.sqrt(mean_squared_error(y_test, y_pred)), 4),
                "mae": round(mean_absolute_error(y_test, y_pred), 4),
                "r2": round(r2_score(y_test, y_pred), 4),
                "mape": round(np.mean(np.abs((y_test - y_pred) / (y_test + 1e-10))) * 100, 2),
            }

        results.setdefault("model_metrics", {})[model_type] = metrics
        return json.dumps({"model_type": model_type, "metrics": metrics})
    except Exception as e:
        return f"Error evaluating model: {e}"


async def compare_models(input_data: dict, context: dict, results: dict) -> str:
    try:
        model_metrics = results.get("model_metrics", {})
        if len(model_metrics) < 2:
            return "Need at least 2 trained models to compare."

        models = list(model_metrics.keys())
        first_metrics = model_metrics[models[0]]

        # Determine if classification or regression based on metric keys
        is_classification = "accuracy" in first_metrics

        if is_classification:
            metric_name = "accuracy"
        else:
            metric_name = "r2"

        values = [model_metrics[m].get(metric_name, 0) for m in models]
        display_names = [m.replace("_", " ").title() for m in models]

        fig = go.Figure(data=[
            go.Bar(
                x=display_names,
                y=values,
                text=[f"{v:.4f}" for v in values],
                textposition="auto",
                marker_color=px.colors.qualitative.Set2[:len(models)],
            )
        ])
        fig.update_layout(
            title=f"Model Comparison — {metric_name.upper()}",
            xaxis_title="Model",
            yaxis_title=metric_name.upper(),
            template="plotly_white",
        )
        _store_viz(results, fig, "model_comparison", f"Model Comparison — {metric_name.upper()}")

        return json.dumps({
            "comparison_metric": metric_name,
            "results": {m: model_metrics[m] for m in models},
        })
    except Exception as e:
        return f"Error comparing models: {e}"


async def get_feature_importance(input_data: dict, context: dict, results: dict) -> str:
    try:
        model_type = input_data["model_type"]
        model = results.get("trained_models", {}).get(model_type)
        if not model:
            return f"Error: Model '{model_type}' has not been trained."

        feature_names = results.get("feature_names", [])

        if hasattr(model, "feature_importances_"):
            importances = model.feature_importances_
        elif hasattr(model, "coef_"):
            importances = np.abs(model.coef_).ravel()
            if len(importances) != len(feature_names):
                importances = np.abs(model.coef_[0]) if model.coef_.ndim > 1 else importances
        else:
            return f"Model '{model_type}' does not support feature importance."

        importance_dict = dict(zip(feature_names, [round(float(x), 4) for x in importances]))
        sorted_features = sorted(importance_dict.items(), key=lambda x: x[1], reverse=True)[:15]

        names = [f[0] for f in sorted_features][::-1]
        vals = [f[1] for f in sorted_features][::-1]

        fig = go.Figure(data=[
            go.Bar(x=vals, y=names, orientation="h", marker_color="steelblue")
        ])
        fig.update_layout(
            title=f"Feature Importance — {model_type.replace('_', ' ').title()}",
            xaxis_title="Importance",
            yaxis_title="Feature",
            template="plotly_white",
            height=max(400, len(names) * 30),
        )
        _store_viz(results, fig, "feature_importance", f"Feature Importance — {model_type}")

        results.setdefault("feature_importances", {})[model_type] = importance_dict
        return json.dumps({"model_type": model_type, "top_features": sorted_features})
    except Exception as e:
        return f"Error getting feature importance: {e}"


async def create_confusion_matrix(input_data: dict, context: dict, results: dict) -> str:
    try:
        model_type = input_data["model_type"]
        model = results.get("trained_models", {}).get(model_type)
        if not model:
            return f"Error: Model '{model_type}' has not been trained."

        X_test = results["X_test"]
        y_test = results["y_test"]
        y_pred = model.predict(X_test)

        cm = confusion_matrix(y_test, y_pred)

        target_encoder = results.get("target_encoder")
        if target_encoder:
            labels = list(target_encoder.classes_)
        else:
            labels = [str(x) for x in sorted(y_test.unique())]

        fig = go.Figure(data=go.Heatmap(
            z=cm,
            x=labels,
            y=labels,
            colorscale="Blues",
            text=cm,
            texttemplate="%{text}",
            textfont={"size": 16},
        ))
        fig.update_layout(
            title=f"Confusion Matrix — {model_type.replace('_', ' ').title()}",
            xaxis_title="Predicted",
            yaxis_title="Actual",
            template="plotly_white",
        )
        _store_viz(results, fig, "confusion_matrix", f"Confusion Matrix — {model_type}")

        return f"Created confusion matrix for {model_type}."
    except Exception as e:
        return f"Error creating confusion matrix: {e}"


async def create_roc_curve(input_data: dict, context: dict, results: dict) -> str:
    try:
        model_type = input_data["model_type"]
        model = results.get("trained_models", {}).get(model_type)
        if not model:
            return f"Error: Model '{model_type}' has not been trained."

        X_test = results["X_test"]
        y_test = results["y_test"]

        if y_test.nunique() != 2:
            return "ROC curve is only supported for binary classification."

        if hasattr(model, "predict_proba"):
            y_scores = model.predict_proba(X_test)[:, 1]
        elif hasattr(model, "decision_function"):
            y_scores = model.decision_function(X_test)
        else:
            return f"Model '{model_type}' does not support probability scores for ROC."

        fpr, tpr, _ = roc_curve(y_test, y_scores)
        roc_auc = auc(fpr, tpr)

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=fpr, y=tpr, mode="lines",
                                 name=f"ROC (AUC = {roc_auc:.4f})", line=dict(color="steelblue", width=2)))
        fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode="lines",
                                 name="Random", line=dict(color="gray", dash="dash")))
        fig.update_layout(
            title=f"ROC Curve — {model_type.replace('_', ' ').title()} (AUC = {roc_auc:.4f})",
            xaxis_title="False Positive Rate",
            yaxis_title="True Positive Rate",
            template="plotly_white",
        )
        _store_viz(results, fig, "roc_curve", f"ROC Curve — {model_type}")

        return json.dumps({"model_type": model_type, "auc": round(roc_auc, 4)})
    except Exception as e:
        return f"Error creating ROC curve: {e}"


async def create_residual_plot(input_data: dict, context: dict, results: dict) -> str:
    try:
        model_type = input_data["model_type"]
        model = results.get("trained_models", {}).get(model_type)
        if not model:
            return f"Error: Model '{model_type}' has not been trained."

        X_test = results["X_test"]
        y_test = results["y_test"]
        y_pred = model.predict(X_test)
        residuals = y_test.values - y_pred

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=y_pred, y=residuals, mode="markers",
                                 marker=dict(color="steelblue", opacity=0.5)))
        fig.add_hline(y=0, line_dash="dash", line_color="red")
        fig.update_layout(
            title=f"Residual Plot — {model_type.replace('_', ' ').title()}",
            xaxis_title="Predicted Values",
            yaxis_title="Residuals",
            template="plotly_white",
        )
        _store_viz(results, fig, "residual_plot", f"Residual Plot — {model_type}")

        return f"Created residual plot for {model_type}."
    except Exception as e:
        return f"Error creating residual plot: {e}"


async def create_prediction_vs_actual(input_data: dict, context: dict, results: dict) -> str:
    try:
        model_type = input_data["model_type"]
        model = results.get("trained_models", {}).get(model_type)
        if not model:
            return f"Error: Model '{model_type}' has not been trained."

        X_test = results["X_test"]
        y_test = results["y_test"]
        y_pred = model.predict(X_test)

        fig = go.Figure()
        fig.add_trace(go.Scatter(x=y_test, y=y_pred, mode="markers",
                                 marker=dict(color="steelblue", opacity=0.5),
                                 name="Predictions"))
        min_val = min(y_test.min(), y_pred.min())
        max_val = max(y_test.max(), y_pred.max())
        fig.add_trace(go.Scatter(x=[min_val, max_val], y=[min_val, max_val],
                                 mode="lines", name="Perfect", line=dict(color="red", dash="dash")))
        fig.update_layout(
            title=f"Predicted vs Actual — {model_type.replace('_', ' ').title()}",
            xaxis_title="Actual",
            yaxis_title="Predicted",
            template="plotly_white",
        )
        _store_viz(results, fig, "pred_vs_actual", f"Predicted vs Actual — {model_type}")

        return f"Created prediction vs actual plot for {model_type}."
    except Exception as e:
        return f"Error creating prediction vs actual plot: {e}"


async def create_learning_curve_chart(input_data: dict, context: dict, results: dict) -> str:
    try:
        model_type = input_data["model_type"]
        target_column = input_data.get("target_column") or context.get("target_column")

        X_train = results["X_train"]
        y_train = results["y_train"]

        model = _get_model_instance(model_type)
        scoring = "accuracy" if model_type in CLASSIFIER_TYPES else "r2"

        train_sizes, train_scores, val_scores = learning_curve(
            model, X_train, y_train, cv=5, scoring=scoring,
            train_sizes=np.linspace(0.1, 1.0, 8), n_jobs=-1,
        )

        fig = go.Figure()
        fig.add_trace(go.Scatter(
            x=train_sizes, y=train_scores.mean(axis=1),
            mode="lines+markers", name="Train Score",
            line=dict(color="steelblue"),
        ))
        fig.add_trace(go.Scatter(
            x=train_sizes, y=val_scores.mean(axis=1),
            mode="lines+markers", name="Validation Score",
            line=dict(color="coral"),
        ))
        fig.update_layout(
            title=f"Learning Curve — {model_type.replace('_', ' ').title()}",
            xaxis_title="Training Set Size",
            yaxis_title=scoring.upper(),
            template="plotly_white",
        )
        _store_viz(results, fig, "learning_curve", f"Learning Curve — {model_type}")

        return f"Created learning curve for {model_type}."
    except Exception as e:
        return f"Error creating learning curve: {e}"
