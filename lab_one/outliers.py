import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

OUTPUT = Path(__file__).resolve().parent / "output"

def calculate_outliers(data: pd.DataFrame, column, threshold=3.0)-> pd.DataFrame:
    if not np.isfinite(threshold) or threshold <= 0:
        raise ValueError('The Z-score threshold must be finite and positive.')
    result = data.copy()
    values = pd.to_numeric(result[column], errors='raise')
    if len(values) < 2 or not np.isfinite(values).all():
        raise ValueError('At least two finite, nonmissing measurements are required.')
    mean = values.mean()
    std = values.std(ddof=1)
    if not np.isfinite(std) or std == 0:
        raise ValueError('Z-scores require a finite, nonzero standard deviation.')
    result[column] = values
    result['Z_score'] = (values - mean) / std
    result['outlier'] = result['Z_score'].abs() > threshold
    return result

def plot_outliers(df: pd.DataFrame, column, threshold=3.0, title=None, date_column="Year"):
    result = calculate_outliers(data=df, column=column, threshold=threshold)
    """
    What do we plot?
    State,District,Crop,Year,Season,Area,Area Units,Production,Production Units,Yield
    Crop: Ratio(Production, Yield) over Year
    """
    if date_column is not None:
        if result[date_column].isna().any():
            raise ValueError('Dates must not be missing.')
        result[date_column] = pd.to_datetime(result[date_column], errors='raise', format="mixed")
        if result[date_column].isna().any():
            raise ValueError('Dates must not be missing.')
        result = result.sort_values(date_column)
    mean = result[column].mean()
    std = result[column].std(ddof=1)
    lower, upper = mean - threshold * std, mean + threshold * std
    fig, ax = plt.subplots(figsize=(15, 6))
    for flag, color, label, size, alpha in [
        (False, '#2463a6', f'Within ±{threshold:g} SD', 5, 0.35),
        (True, '#d44335', f'Outliers (|Z-score| > {threshold:g})', 24, 0.9),
    ]:
        subset = result.loc[result['outlier'] == flag]
        x = subset[date_column] if date_column is not None else subset.index
        ax.scatter(x, subset[column], color=color, label=label, s=size, alpha=alpha,
                   linewidths=0, zorder=3 if flag else 1, rasterized=True)

    ax.axhline(mean, color='#333333', linewidth=1.3, label=f'Mean: {mean:,.2f}')
    ax.axhline(upper, color='#bc6800', linestyle='--', linewidth=1.5,
               label=f'Mean + {threshold:g} SD: {upper:,.2f}')
    ax.axhline(lower, color='#bc6800', linestyle='--', linewidth=1.5,
               label=f'Mean − {threshold:g} SD: {lower:,.2f}')
    ax.set(title=title or f'{column}: Z-score outliers',
           xlabel=date_column if date_column is not None else 'Observation index',
           ylabel=column)
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis='y', alpha=0.2)
    ax.legend(loc='upper left', fontsize=9)
    if date_column is not None:
        fig.autofmt_xdate()
    fig.tight_layout()
    title = title.replace(" ", "_")
    path = OUTPUT / f"{title}.png"
    fig.savefig(fname=path)
    return result, fig, ax


