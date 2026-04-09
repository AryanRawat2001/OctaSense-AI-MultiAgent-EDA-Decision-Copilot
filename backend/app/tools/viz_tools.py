"""Plotly chart generation tools for data visualization."""

import pandas as pd
import numpy as np
import json
import plotly.express as px
import plotly.graph_objects as go


def _store_viz(results: dict, fig, chart_type: str, description: str) -> str:
    """Helper to convert a Plotly figure to JSON, store it, and return a description."""
    if "visualizations" not in results:
        results["visualizations"] = []
    plotly_json = json.loads(fig.to_json())
    results["visualizations"].append({
        "chart_type": chart_type,
        "description": description,
        "plotly_json": plotly_json,
    })
    return description


async def create_histogram(input_data: dict, context: dict, results: dict) -> str:
    """Create a histogram for a specified column."""
    try:
        df = context["dataframe"]
        column = input_data.get("column")
        bins = input_data.get("bins", 30)

        if not column:
            return "Error: 'column' parameter is required."
        if column not in df.columns:
            return f"Error: column '{column}' not found in DataFrame."

        fig = px.histogram(
            df, x=column, nbins=bins,
            title=f"Distribution of {column}",
            template="plotly_white",
            labels={column: column},
        )
        fig.update_layout(
            xaxis_title=column,
            yaxis_title="Count",
            bargap=0.05,
        )

        desc = f"Histogram of '{column}' with {bins} bins."
        return _store_viz(results, fig, "histogram", desc)
    except Exception as e:
        return f"Error creating histogram: {str(e)}"


async def create_boxplot(input_data: dict, context: dict, results: dict) -> str:
    """Create a boxplot for a specified column, optionally grouped."""
    try:
        df = context["dataframe"]
        column = input_data.get("column")
        group_by = input_data.get("group_by")

        if not column:
            return "Error: 'column' parameter is required."
        if column not in df.columns:
            return f"Error: column '{column}' not found in DataFrame."
        if group_by and group_by not in df.columns:
            return f"Error: group_by column '{group_by}' not found in DataFrame."

        if group_by:
            fig = px.box(
                df, x=group_by, y=column,
                title=f"Boxplot of {column} by {group_by}",
                template="plotly_white",
            )
        else:
            fig = px.box(
                df, y=column,
                title=f"Boxplot of {column}",
                template="plotly_white",
            )

        desc = f"Boxplot of '{column}'" + (f" grouped by '{group_by}'" if group_by else "") + "."
        return _store_viz(results, fig, "boxplot", desc)
    except Exception as e:
        return f"Error creating boxplot: {str(e)}"


async def create_scatter(input_data: dict, context: dict, results: dict) -> str:
    """Create a scatter plot."""
    try:
        df = context["dataframe"]
        x = input_data.get("x")
        y = input_data.get("y")
        color = input_data.get("color")

        if not x or not y:
            return "Error: 'x' and 'y' parameters are required."
        for col in [x, y]:
            if col not in df.columns:
                return f"Error: column '{col}' not found in DataFrame."
        if color and color not in df.columns:
            return f"Error: color column '{color}' not found in DataFrame."

        fig = px.scatter(
            df, x=x, y=y, color=color,
            title=f"{y} vs {x}" + (f" (colored by {color})" if color else ""),
            template="plotly_white",
            opacity=0.7,
        )

        desc = f"Scatter plot of '{y}' vs '{x}'" + (f" colored by '{color}'" if color else "") + "."
        return _store_viz(results, fig, "scatter", desc)
    except Exception as e:
        return f"Error creating scatter plot: {str(e)}"


async def create_scatter_matrix(input_data: dict, context: dict, results: dict) -> str:
    """Create a scatter matrix (pair plot grid) for numeric columns."""
    try:
        df = context["dataframe"]
        columns = input_data.get("columns")

        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()[:6]
        else:
            for col in columns:
                if col not in df.columns:
                    return f"Error: column '{col}' not found in DataFrame."
            columns = columns[:6]

        if len(columns) < 2:
            return "Error: need at least 2 numeric columns for a scatter matrix."

        fig = px.scatter_matrix(
            df, dimensions=columns,
            title="Scatter Matrix",
            template="plotly_white",
            opacity=0.5,
        )
        fig.update_traces(diagonal_visible=True)
        fig.update_layout(height=200 * len(columns), width=200 * len(columns))

        desc = f"Scatter matrix of columns: {', '.join(columns)}."
        return _store_viz(results, fig, "scatter_matrix", desc)
    except Exception as e:
        return f"Error creating scatter matrix: {str(e)}"


async def create_correlation_heatmap(input_data: dict, context: dict, results: dict) -> str:
    """Create a correlation heatmap for numeric columns."""
    try:
        df = context["dataframe"]
        numeric_df = df.select_dtypes(include=[np.number])

        if numeric_df.shape[1] < 2:
            return "Error: need at least 2 numeric columns for a correlation heatmap."

        corr = numeric_df.corr()

        fig = go.Figure(data=go.Heatmap(
            z=corr.values,
            x=corr.columns.tolist(),
            y=corr.index.tolist(),
            colorscale="RdBu_r",
            zmin=-1, zmax=1,
            text=np.round(corr.values, 2),
            texttemplate="%{text}",
            textfont={"size": 10},
            hoverongaps=False,
        ))
        fig.update_layout(
            title="Correlation Heatmap",
            template="plotly_white",
            height=max(400, 50 * len(corr.columns)),
            width=max(500, 50 * len(corr.columns)),
        )

        desc = f"Correlation heatmap for {len(corr.columns)} numeric columns."
        return _store_viz(results, fig, "correlation_heatmap", desc)
    except Exception as e:
        return f"Error creating correlation heatmap: {str(e)}"


async def create_bar_chart(input_data: dict, context: dict, results: dict) -> str:
    """Create a bar chart of value counts for a column."""
    try:
        df = context["dataframe"]
        column = input_data.get("column")
        top_n = input_data.get("top_n", 15)

        if not column:
            return "Error: 'column' parameter is required."
        if column not in df.columns:
            return f"Error: column '{column}' not found in DataFrame."

        vc = df[column].value_counts().head(top_n).reset_index()
        vc.columns = [column, "count"]

        fig = px.bar(
            vc, x=column, y="count",
            title=f"Top {top_n} Value Counts for {column}",
            template="plotly_white",
            text="count",
        )
        fig.update_traces(textposition="outside")
        fig.update_layout(xaxis_title=column, yaxis_title="Count")

        desc = f"Bar chart of top {top_n} value counts for '{column}'."
        return _store_viz(results, fig, "bar_chart", desc)
    except Exception as e:
        return f"Error creating bar chart: {str(e)}"


async def create_violin_plot(input_data: dict, context: dict, results: dict) -> str:
    """Create a violin plot for a specified column, optionally grouped."""
    try:
        df = context["dataframe"]
        column = input_data.get("column")
        group_by = input_data.get("group_by")

        if not column:
            return "Error: 'column' parameter is required."
        if column not in df.columns:
            return f"Error: column '{column}' not found in DataFrame."
        if group_by and group_by not in df.columns:
            return f"Error: group_by column '{group_by}' not found in DataFrame."

        if group_by:
            fig = px.violin(
                df, x=group_by, y=column, box=True, points="outliers",
                title=f"Violin Plot of {column} by {group_by}",
                template="plotly_white",
            )
        else:
            fig = px.violin(
                df, y=column, box=True, points="outliers",
                title=f"Violin Plot of {column}",
                template="plotly_white",
            )

        desc = f"Violin plot of '{column}'" + (f" grouped by '{group_by}'" if group_by else "") + "."
        return _store_viz(results, fig, "violin_plot", desc)
    except Exception as e:
        return f"Error creating violin plot: {str(e)}"


async def create_pie_chart(input_data: dict, context: dict, results: dict) -> str:
    """Create a pie chart for a column's value distribution."""
    try:
        df = context["dataframe"]
        column = input_data.get("column")
        top_n = input_data.get("top_n", 8)

        if not column:
            return "Error: 'column' parameter is required."
        if column not in df.columns:
            return f"Error: column '{column}' not found in DataFrame."

        vc = df[column].value_counts().head(top_n)
        # Group remaining as "Other" if there are more categories
        total_shown = vc.sum()
        total_all = df[column].count()
        if total_all > total_shown:
            other_count = total_all - total_shown
            vc = pd.concat([vc, pd.Series({"Other": other_count})])

        fig = px.pie(
            names=vc.index.astype(str).tolist(),
            values=vc.values.tolist(),
            title=f"Distribution of {column}",
            template="plotly_white",
        )
        fig.update_traces(textposition="inside", textinfo="percent+label")

        desc = f"Pie chart of '{column}' (top {top_n} categories)."
        return _store_viz(results, fig, "pie_chart", desc)
    except Exception as e:
        return f"Error creating pie chart: {str(e)}"


async def create_line_chart(input_data: dict, context: dict, results: dict) -> str:
    """Create a line chart."""
    try:
        df = context["dataframe"]
        x = input_data.get("x")
        y = input_data.get("y")

        if not x or not y:
            return "Error: 'x' and 'y' parameters are required."
        for col in [x, y]:
            if col not in df.columns:
                return f"Error: column '{col}' not found in DataFrame."

        fig = px.line(
            df.sort_values(by=x), x=x, y=y,
            title=f"{y} over {x}",
            template="plotly_white",
        )
        fig.update_layout(xaxis_title=x, yaxis_title=y)

        desc = f"Line chart of '{y}' over '{x}'."
        return _store_viz(results, fig, "line_chart", desc)
    except Exception as e:
        return f"Error creating line chart: {str(e)}"


async def create_pair_plot(input_data: dict, context: dict, results: dict) -> str:
    """Create a pair plot (scatter matrix with optional color)."""
    try:
        df = context["dataframe"]
        columns = input_data.get("columns")
        color = input_data.get("color")

        if columns is None:
            columns = df.select_dtypes(include=[np.number]).columns.tolist()[:6]
        else:
            for col in columns:
                if col not in df.columns:
                    return f"Error: column '{col}' not found in DataFrame."
            columns = columns[:6]

        if color and color not in df.columns:
            return f"Error: color column '{color}' not found in DataFrame."

        if len(columns) < 2:
            return "Error: need at least 2 columns for a pair plot."

        fig = px.scatter_matrix(
            df, dimensions=columns, color=color,
            title="Pair Plot" + (f" (colored by {color})" if color else ""),
            template="plotly_white",
            opacity=0.6,
        )
        fig.update_traces(diagonal_visible=True)
        fig.update_layout(height=200 * len(columns), width=200 * len(columns))

        desc = f"Pair plot of columns: {', '.join(columns)}" + (f" colored by '{color}'" if color else "") + "."
        return _store_viz(results, fig, "pair_plot", desc)
    except Exception as e:
        return f"Error creating pair plot: {str(e)}"


async def create_missing_values_chart(input_data: dict, context: dict, results: dict) -> str:
    """Create a bar chart of missing value counts per column."""
    try:
        df = context["dataframe"]
        missing = df.isnull().sum()
        missing = missing[missing > 0].sort_values(ascending=True)

        if len(missing) == 0:
            return "No missing values found in the dataset."

        fig = go.Figure(go.Bar(
            x=missing.values,
            y=missing.index.tolist(),
            orientation="h",
            text=[f"{v} ({v / len(df) * 100:.1f}%)" for v in missing.values],
            textposition="outside",
            marker_color="indianred",
        ))
        fig.update_layout(
            title="Missing Values by Column",
            xaxis_title="Missing Count",
            yaxis_title="Column",
            template="plotly_white",
            height=max(400, 30 * len(missing)),
        )

        desc = f"Bar chart of missing values across {len(missing)} columns with missing data."
        return _store_viz(results, fig, "missing_values_chart", desc)
    except Exception as e:
        return f"Error creating missing values chart: {str(e)}"


async def create_target_distribution(input_data: dict, context: dict, results: dict) -> str:
    """Create a distribution chart for the target column (histogram or bar chart based on dtype)."""
    try:
        df = context["dataframe"]
        target_column = input_data.get("target_column")

        if not target_column:
            target_column = context.get("target_column")
        if not target_column:
            return "Error: 'target_column' parameter is required."
        if target_column not in df.columns:
            return f"Error: column '{target_column}' not found in DataFrame."

        series = df[target_column]

        if pd.api.types.is_numeric_dtype(series) and series.nunique() > 20:
            fig = px.histogram(
                df, x=target_column,
                title=f"Target Distribution: {target_column}",
                template="plotly_white",
                nbins=30,
            )
            fig.update_layout(xaxis_title=target_column, yaxis_title="Count", bargap=0.05)
            chart_kind = "histogram"
        else:
            vc = series.value_counts().reset_index()
            vc.columns = [target_column, "count"]
            fig = px.bar(
                vc, x=target_column, y="count",
                title=f"Target Distribution: {target_column}",
                template="plotly_white",
                text="count",
                color=target_column,
            )
            fig.update_traces(textposition="outside")
            fig.update_layout(xaxis_title=target_column, yaxis_title="Count", showlegend=False)
            chart_kind = "bar chart"

        desc = f"Target distribution {chart_kind} for '{target_column}'."
        return _store_viz(results, fig, "target_distribution", desc)
    except Exception as e:
        return f"Error creating target distribution chart: {str(e)}"
