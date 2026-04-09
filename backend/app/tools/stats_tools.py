"""Statistical analysis tools for DataFrame exploration."""

import pandas as pd
import numpy as np
import json
from scipy import stats as scipy_stats


async def compute_correlations(input_data: dict, context: dict, results: dict) -> str:
    """Return correlation matrix for numeric columns as nested dict."""
    try:
        df = context["dataframe"]
        numeric_df = df.select_dtypes(include=[np.number])

        if numeric_df.empty:
            return json.dumps({"message": "No numeric columns found for correlation."})

        corr = numeric_df.corr()
        # Convert to nested dict with JSON-safe values
        corr_dict = {}
        for col in corr.columns:
            corr_dict[col] = {}
            for idx in corr.index:
                val = corr.loc[idx, col]
                corr_dict[col][idx] = round(float(val), 4) if not pd.isna(val) else None

        results["correlations"] = corr_dict
        return json.dumps(corr_dict)
    except Exception as e:
        return f"Error computing correlations: {str(e)}"


async def detect_outliers(input_data: dict, context: dict, results: dict) -> str:
    """Detect outliers per column using IQR or Z-score method."""
    try:
        df = context["dataframe"]
        column = input_data.get("column")
        method = input_data.get("method", "iqr")

        if column:
            columns = [column]
            if column not in df.columns:
                return f"Error: column '{column}' not found in DataFrame."
        else:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()

        if not columns:
            return json.dumps({"message": "No numeric columns found for outlier detection."})

        outlier_info = {}

        for col in columns:
            series = df[col].dropna()
            if len(series) == 0:
                outlier_info[col] = {"count": 0, "percentage": 0.0, "method": method}
                continue

            if method == "iqr":
                q1 = series.quantile(0.25)
                q3 = series.quantile(0.75)
                iqr = q3 - q1
                lower = q1 - 1.5 * iqr
                upper = q3 + 1.5 * iqr
                outlier_mask = (series < lower) | (series > upper)
                outlier_count = int(outlier_mask.sum())
                outlier_info[col] = {
                    "count": outlier_count,
                    "percentage": round((outlier_count / len(series)) * 100, 2),
                    "method": "iqr",
                    "lower_bound": round(float(lower), 4),
                    "upper_bound": round(float(upper), 4),
                }
            elif method == "zscore":
                z_scores = np.abs(scipy_stats.zscore(series))
                outlier_mask = z_scores > 3
                outlier_count = int(outlier_mask.sum())
                outlier_info[col] = {
                    "count": outlier_count,
                    "percentage": round((outlier_count / len(series)) * 100, 2),
                    "method": "zscore",
                    "threshold": 3,
                }
            else:
                return f"Error: unsupported method '{method}'. Use 'iqr' or 'zscore'."

        results["outliers"] = outlier_info
        return json.dumps(outlier_info)
    except Exception as e:
        return f"Error detecting outliers: {str(e)}"


async def get_distribution_stats(input_data: dict, context: dict, results: dict) -> str:
    """Return skewness and kurtosis for numeric columns."""
    try:
        df = context["dataframe"]
        numeric_df = df.select_dtypes(include=[np.number])

        if numeric_df.empty:
            return json.dumps({"message": "No numeric columns found."})

        dist_stats = {}
        for col in numeric_df.columns:
            series = numeric_df[col].dropna()
            if len(series) < 3:
                dist_stats[col] = {
                    "skewness": None,
                    "kurtosis": None,
                    "note": "Insufficient data points",
                }
                continue
            skew_val = float(series.skew())
            kurt_val = float(series.kurtosis())
            dist_stats[col] = {
                "skewness": round(skew_val, 4),
                "kurtosis": round(kurt_val, 4),
                "skew_interpretation": (
                    "approximately symmetric" if abs(skew_val) < 0.5
                    else "moderately skewed" if abs(skew_val) < 1
                    else "highly skewed"
                ),
                "kurtosis_interpretation": (
                    "platykurtic (light tails)" if kurt_val < -1
                    else "mesokurtic (normal-like tails)" if abs(kurt_val) <= 1
                    else "leptokurtic (heavy tails)"
                ),
            }

        results["distribution_stats"] = dist_stats
        return json.dumps(dist_stats)
    except Exception as e:
        return f"Error getting distribution stats: {str(e)}"
