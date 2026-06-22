import os
import pandas as pd


def load_registry():

    base_dir = os.path.dirname(os.path.abspath(__file__))
    file_path = os.path.join(base_dir, "api_registry.xlsx")

    df = pd.read_excel(
        file_path
    )

    return df.to_dict(
        orient="records"
    )