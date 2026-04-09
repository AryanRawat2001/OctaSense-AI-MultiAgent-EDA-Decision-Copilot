"""Tools for DataFrame inspection and basic data understanding."""

import pandas as pd
import numpy as np
import json


async def get_shape(input_data: dict, context: dict, results: dict) -> str:
    """Return the number of rows and columns in the DataFrame."""
    try:
        df = context["dataframe"]
        rows, cols = df.shape
        results["shape"] = {"rows": rows, "columns": cols}
        return json.dumps({"rows": rows, "columns": cols})
    except Exception as e:
        return f"Error getting shape: {str(e)}"


async def get_dtypes(input_data: dict, context: dict, results: dict) -> str:
    """Return column name to dtype mapping."""
    try:
        df = context["dataframe"]
        dtype_map = {col: str(dtype) for col, dtype in df.dtypes.items()}
        results["dtypes"] = dtype_map
        return json.dumps(dtype_map)
    except Exception as e:
        return f"Error getting dtypes: {str(e)}"


async def get_missing_values(input_data: dict, context: dict, results: dict) -> str:
    """Return per-column missing count and percentage."""
    try:
        df = context["dataframe"]
        total = len(df)
        missing_count = df.isnull().sum()
        missing_info = {}
        for col in df.columns:
            count = int(missing_count[col])
            pct = round((count / total) * 100, 2) if total > 0 else 0.0
            missing_info[col] = {"count": count, "percentage": pct}
        results["missing_values"] = missing_info
        return json.dumps(missing_info)
    except Exception as e:
        return f"Error getting missing values: {str(e)}"


async def get_basic_stats(input_data: dict, context: dict, results: dict) -> str:
    """Return describe() for numeric columns as dict."""
    try:
        df = context["dataframe"]
        numeric_df = df.select_dtypes(include=[np.number])
        if numeric_df.empty:
            return json.dumps({"message": "No numeric columns found."})
        stats = numeric_df.describe().to_dict()
        # Convert numpy types to native Python types for JSON serialization
        serializable_stats = {}
        for col, col_stats in stats.items():
            serializable_stats[col] = {
                k: round(float(v), 4) if isinstance(v, (np.floating, float)) else int(v) if isinstance(v, (np.integer,)) else v
                for k, v in col_stats.items()
            }
        results["basic_stats"] = serializable_stats
        return json.dumps(serializable_stats)
    except Exception as e:
        return f"Error getting basic stats: {str(e)}"


async def get_value_counts(input_data: dict, context: dict, results: dict) -> str:
    """Return value counts for a specified column."""
    try:
        df = context["dataframe"]
        column = input_data.get("column")
        top_n = input_data.get("top_n", 10)

        if not column:
            return "Error: 'column' parameter is required."
        if column not in df.columns:
            return f"Error: column '{column}' not found in DataFrame."

        vc = df[column].value_counts().head(top_n)
        vc_dict = {str(k): int(v) for k, v in vc.items()}

        if "value_counts" not in results:
            results["value_counts"] = {}
        results["value_counts"][column] = vc_dict

        return json.dumps(vc_dict)
    except Exception as e:
        return f"Error getting value counts: {str(e)}"


async def get_sample_rows(input_data: dict, context: dict, results: dict) -> str:
    """Return n sample rows as list of dicts."""
    try:
        df = context["dataframe"]
        n = input_data.get("n", 5)
        n = min(n, len(df))
        sample = df.head(n)
        # Convert to list of dicts with JSON-safe types
        rows = []
        for _, row in sample.iterrows():
            row_dict = {}
            for col, val in row.items():
                if pd.isna(val):
                    row_dict[col] = None
                elif isinstance(val, (np.integer,)):
                    row_dict[col] = int(val)
                elif isinstance(val, (np.floating,)):
                    row_dict[col] = float(val)
                elif isinstance(val, (np.bool_,)):
                    row_dict[col] = bool(val)
                else:
                    row_dict[col] = str(val)
            rows.append(row_dict)
        results["sample_rows"] = rows
        return json.dumps(rows)
    except Exception as e:
        return f"Error getting sample rows: {str(e)}"


async def detect_target_candidates(input_data: dict, context: dict, results: dict) -> str:
    """Heuristically identify likely target columns."""
    try:
        df = context["dataframe"]
        candidates = []

        for col in df.columns:
            reasons = []
            nunique = df[col].nunique()
            total = len(df)
            dtype = df[col].dtype

            # Binary column
            if nunique == 2:
                reasons.append("Binary column (2 unique values)")

            # Low cardinality categorical (likely classification target)
            if nunique <= 20 and nunique >= 2:
                if dtype == "object" or pd.api.types.is_categorical_dtype(df[col]):
                    reasons.append(f"Low cardinality categorical ({nunique} unique values)")
                elif pd.api.types.is_integer_dtype(df[col]):
                    ratio = nunique / total if total > 0 else 0
                    if ratio < 0.05:
                        reasons.append(f"Integer column with low cardinality ({nunique} unique values, ratio={ratio:.4f})")

            # Common target column names
            target_keywords = ["target", "label", "class", "outcome", "result", "y",
                               "survived", "default", "churn", "price", "salary",
                               "revenue", "sales", "diagnosis", "species"]
            col_lower = col.lower().strip()
            for kw in target_keywords:
                if kw in col_lower:
                    reasons.append(f"Column name contains common target keyword '{kw}'")
                    break

            # Last column heuristic
            if col == df.columns[-1]:
                reasons.append("Last column in dataset (common convention for target)")

            if reasons:
                candidates.append({
                    "column": col,
                    "dtype": str(dtype),
                    "nunique": int(nunique),
                    "reasons": reasons,
                    "score": len(reasons)
                })

        # Sort by score descending
        candidates.sort(key=lambda x: x["score"], reverse=True)
        results["target_candidates"] = candidates
        return json.dumps(candidates)
    except Exception as e:
        return f"Error detecting target candidates: {str(e)}"
