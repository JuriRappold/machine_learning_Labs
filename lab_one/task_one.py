import numpy as np
import pandas as pd
import matplotlib
from pathlib import Path
import json

from lab_one.outliers import calculate_outliers, plot_outliers

"""
1. Explore and understand the dataset
- Load the dataset and inspect its shape, columns, data types, and basic descriptive statistics.X
- Check for missing values, duplicated observations, unusual values, and obvious data-quality problems.X
- Create a few relevant visualizations to show important relationships between variables and the target.
- Briefly describe the main observations from your exploration.
"""
# probably
INPUT = Path(__file__).resolve().parent / "input"

def combine_dictonaries(*args):
    dicts: list(dict(str, any)) = [d for d in args if type(d) == dict]
    combined = {}
    for d in dicts:
        keys = d.keys()
        for k in keys:
            combined[k] = d[k]
    return combined

def save_to_json(dictionary):
    with open("output/description.json", "w") as fp:
        json.dump(dictionary, fp, indent=4, sort_keys=True)

def load_dataset(filename = INPUT / "Agricultural Production.csv") -> pd.DataFrame:
    filepath = Path(filename)
    return pd.read_csv(filepath)

def inspect_shape(df: pd.DataFrame) -> dict:
    # shape, columns, data types, and basic descriptive statistics
    return {
        "shape(RxC)": {
            "rows": int(df.index.values.max()+1),
            "columns": len(df.columns)
        },
        "columns": {col: {"type": df[col].dtypes.name, "num_of_null_values": int(df[col].isna().sum()) } for col in df.columns},
        "numerical_statistics": df.describe().to_dict()
    }

def inspect_data(df: pd.DataFrame) -> dict:
    duplicate_mask = df.duplicated()
    return {
        "missing_values": df.isna().sum().to_dict(),
        "duplicate_values": len(df[duplicate_mask].index),
    }

def task_one():
    df = load_dataset()
    shape = inspect_shape(df)
    data = inspect_data(df)

    combined = combine_dictonaries(shape, data)

    save_to_json(combined)

def strip_datetime(df: pd.DataFrame):
    df["Year"] =  df["Year"].str[:4]
    tmp = "hello"
    print(tmp[:4])
    print(df["Year"])
    return df





if __name__=="__main__":
    #task_one()
    df = load_dataset()
    df = df.dropna()
    df = df.reset_index(drop=True)
    df = strip_datetime(df)

    plot_outliers(df=df, column="Production", title="Test2", threshold=5.0)


