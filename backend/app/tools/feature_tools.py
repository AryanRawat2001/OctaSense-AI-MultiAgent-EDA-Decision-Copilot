"""Feature engineering tools that modify the DataFrame for modeling."""

import pandas as pd
import numpy as np
import json
from sklearn.preprocessing import (
    LabelEncoder, StandardScaler, MinMaxScaler, RobustScaler,
    PolynomialFeatures, KBinsDiscretizer,
)


def _get_working_df(context: dict) -> pd.DataFrame:
    """Get or create the working (transformed) DataFrame copy."""
    if "transformed_dataframe" not in context:
        context["transformed_dataframe"] = context["dataframe"].copy()
    return context["transformed_dataframe"]


def _record_transformation(results: dict, description: str) -> None:
    """Append a transformation record."""
    if "transformations" not in results:
        results["transformations"] = []
    results["transformations"].append(description)


async def encode_categorical(input_data: dict, context: dict, results: dict) -> str:
    """Encode a categorical column using the specified method."""
    try:
        column = input_data.get("column")
        method = input_data.get("method", "label")

        if not column:
            return "Error: 'column' parameter is required."

        df = _get_working_df(context)

        if column not in df.columns:
            return f"Error: column '{column}' not found in DataFrame."

        if method == "label":
            le = LabelEncoder()
            non_null_mask = df[column].notna()
            df.loc[non_null_mask, column] = le.fit_transform(
                df.loc[non_null_mask, column].astype(str)
            )
            mapping = {str(cls): int(i) for i, cls in enumerate(le.classes_)}
            desc = f"Label-encoded '{column}'. Mapping: {mapping}"

        elif method == "onehot":
            dummies = pd.get_dummies(df[column], prefix=column, drop_first=False)
            # Convert boolean columns to int
            for c in dummies.columns:
                dummies[c] = dummies[c].astype(int)
            df = df.drop(columns=[column])
            df = pd.concat([df, dummies], axis=1)
            context["transformed_dataframe"] = df
            new_cols = dummies.columns.tolist()
            desc = f"One-hot encoded '{column}'. Created columns: {new_cols}"

        elif method == "target":
            target_col = context.get("target_column")
            if not target_col:
                return "Error: target encoding requires context['target_column'] to be set."
            if target_col not in df.columns:
                return f"Error: target column '{target_col}' not found in DataFrame."
            # Target encoding: replace category with mean of target
            means = df.groupby(column)[target_col].mean()
            df[column] = df[column].map(means)
            desc = f"Target-encoded '{column}' using mean of '{target_col}'."

        else:
            return f"Error: unsupported encoding method '{method}'. Use 'label', 'onehot', or 'target'."

        context["transformed_dataframe"] = df
        _record_transformation(results, desc)
        return desc
    except Exception as e:
        return f"Error encoding categorical: {str(e)}"


async def scale_numeric(input_data: dict, context: dict, results: dict) -> str:
    """Scale a numeric column using the specified method."""
    try:
        column = input_data.get("column")
        method = input_data.get("method", "standard")

        if not column:
            return "Error: 'column' parameter is required."

        df = _get_working_df(context)

        if column not in df.columns:
            return f"Error: column '{column}' not found in DataFrame."
        if not pd.api.types.is_numeric_dtype(df[column]):
            return f"Error: column '{column}' is not numeric."

        non_null_mask = df[column].notna()
        values = df.loc[non_null_mask, column].values.reshape(-1, 1)

        if method == "standard":
            scaler = StandardScaler()
        elif method == "minmax":
            scaler = MinMaxScaler()
        elif method == "robust":
            scaler = RobustScaler()
        else:
            return f"Error: unsupported scaling method '{method}'. Use 'standard', 'minmax', or 'robust'."

        scaled = scaler.fit_transform(values).flatten()
        df.loc[non_null_mask, column] = scaled
        context["transformed_dataframe"] = df

        desc = f"Scaled '{column}' using {method} scaler."
        _record_transformation(results, desc)
        return desc
    except Exception as e:
        return f"Error scaling numeric: {str(e)}"


async def handle_missing(input_data: dict, context: dict, results: dict) -> str:
    """Handle missing values in a column."""
    try:
        column = input_data.get("column")
        strategy = input_data.get("strategy", "mean")

        if not column:
            return "Error: 'column' parameter is required."

        df = _get_working_df(context)

        if column not in df.columns:
            return f"Error: column '{column}' not found in DataFrame."

        missing_before = int(df[column].isnull().sum())
        if missing_before == 0:
            return f"No missing values in '{column}'. Nothing to do."

        if strategy == "mean":
            if not pd.api.types.is_numeric_dtype(df[column]):
                return f"Error: 'mean' strategy requires a numeric column. '{column}' is not numeric."
            fill_val = df[column].mean()
            df[column] = df[column].fillna(fill_val)
            desc = f"Filled {missing_before} missing values in '{column}' with mean ({fill_val:.4f})."

        elif strategy == "median":
            if not pd.api.types.is_numeric_dtype(df[column]):
                return f"Error: 'median' strategy requires a numeric column. '{column}' is not numeric."
            fill_val = df[column].median()
            df[column] = df[column].fillna(fill_val)
            desc = f"Filled {missing_before} missing values in '{column}' with median ({fill_val:.4f})."

        elif strategy == "mode":
            mode_val = df[column].mode()
            if len(mode_val) == 0:
                return f"Error: cannot compute mode for '{column}' (all values missing)."
            fill_val = mode_val.iloc[0]
            df[column] = df[column].fillna(fill_val)
            desc = f"Filled {missing_before} missing values in '{column}' with mode ({fill_val})."

        elif strategy == "drop":
            df = df.dropna(subset=[column])
            context["transformed_dataframe"] = df
            rows_dropped = missing_before
            desc = f"Dropped {rows_dropped} rows with missing values in '{column}'. New shape: {df.shape}."
            _record_transformation(results, desc)
            return desc

        else:
            return f"Error: unsupported strategy '{strategy}'. Use 'mean', 'median', 'mode', or 'drop'."

        context["transformed_dataframe"] = df
        _record_transformation(results, desc)
        return desc
    except Exception as e:
        return f"Error handling missing values: {str(e)}"


async def log_transform(input_data: dict, context: dict, results: dict) -> str:
    """Apply log(1+x) transformation to a numeric column."""
    try:
        column = input_data.get("column")

        if not column:
            return "Error: 'column' parameter is required."

        df = _get_working_df(context)

        if column not in df.columns:
            return f"Error: column '{column}' not found in DataFrame."
        if not pd.api.types.is_numeric_dtype(df[column]):
            return f"Error: column '{column}' is not numeric."

        min_val = df[column].min()
        if min_val < 0:
            return (
                f"Error: column '{column}' contains negative values (min={min_val}). "
                f"Log transform requires non-negative values. Consider shifting the data first."
            )

        new_col_name = f"{column}_log"
        df[new_col_name] = np.log1p(df[column])
        context["transformed_dataframe"] = df

        desc = f"Applied log(1+x) transform to '{column}', created new column '{new_col_name}'."
        _record_transformation(results, desc)
        return desc
    except Exception as e:
        return f"Error applying log transform: {str(e)}"


async def create_polynomial_features(input_data: dict, context: dict, results: dict) -> str:
    """Create polynomial and interaction features for specified columns."""
    try:
        columns = input_data.get("columns")
        degree = input_data.get("degree", 2)

        if not columns or not isinstance(columns, list) or len(columns) == 0:
            return "Error: 'columns' parameter (list of column names) is required."

        df = _get_working_df(context)

        for col in columns:
            if col not in df.columns:
                return f"Error: column '{col}' not found in DataFrame."
            if not pd.api.types.is_numeric_dtype(df[col]):
                return f"Error: column '{col}' is not numeric."

        poly = PolynomialFeatures(degree=degree, include_bias=False)
        poly_data = poly.fit_transform(df[columns].fillna(0))
        poly_feature_names = poly.get_feature_names_out(columns)

        # Only add new features (exclude the original columns)
        new_features = []
        for i, name in enumerate(poly_feature_names):
            if name not in columns:
                safe_name = name.replace(" ", "_")
                df[safe_name] = poly_data[:, i]
                new_features.append(safe_name)

        context["transformed_dataframe"] = df

        desc = f"Created {len(new_features)} polynomial features (degree={degree}) from {columns}: {new_features}"
        _record_transformation(results, desc)
        return desc
    except Exception as e:
        return f"Error creating polynomial features: {str(e)}"


async def bin_numeric(input_data: dict, context: dict, results: dict) -> str:
    """Bin a numeric column into discrete intervals."""
    try:
        column = input_data.get("column")
        bins = input_data.get("bins", 5)
        strategy = input_data.get("strategy", "uniform")

        if not column:
            return "Error: 'column' parameter is required."

        df = _get_working_df(context)

        if column not in df.columns:
            return f"Error: column '{column}' not found in DataFrame."
        if not pd.api.types.is_numeric_dtype(df[column]):
            return f"Error: column '{column}' is not numeric."

        new_col_name = f"{column}_binned"

        if strategy == "uniform":
            df[new_col_name] = pd.cut(df[column], bins=bins, labels=False)
        elif strategy == "quantile":
            df[new_col_name] = pd.qcut(df[column], q=bins, labels=False, duplicates="drop")
        else:
            return f"Error: unsupported strategy '{strategy}'. Use 'uniform' or 'quantile'."

        context["transformed_dataframe"] = df

        desc = f"Binned '{column}' into {bins} bins using {strategy} strategy. New column: '{new_col_name}'."
        _record_transformation(results, desc)
        return desc
    except Exception as e:
        return f"Error binning numeric column: {str(e)}"


async def create_interaction_features(input_data: dict, context: dict, results: dict) -> str:
    """Create interaction features between two columns (product and ratio)."""
    try:
        column1 = input_data.get("column1")
        column2 = input_data.get("column2")

        if not column1 or not column2:
            return "Error: 'column1' and 'column2' parameters are required."

        df = _get_working_df(context)

        for col in [column1, column2]:
            if col not in df.columns:
                return f"Error: column '{col}' not found in DataFrame."
            if not pd.api.types.is_numeric_dtype(df[col]):
                return f"Error: column '{col}' is not numeric."

        product_name = f"{column1}_x_{column2}"
        df[product_name] = df[column1] * df[column2]

        ratio_name = f"{column1}_div_{column2}"
        df[ratio_name] = df[column1] / df[column2].replace(0, np.nan)

        context["transformed_dataframe"] = df
        new_features = [product_name, ratio_name]

        desc = f"Created interaction features between '{column1}' and '{column2}': {new_features}"
        _record_transformation(results, desc)
        return desc
    except Exception as e:
        return f"Error creating interaction features: {str(e)}"
