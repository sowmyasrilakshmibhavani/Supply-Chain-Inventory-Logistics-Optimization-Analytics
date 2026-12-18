
import pandas as pd
import re

def clean_column_names(df):
    df = df.copy()
    df.columns = [
        re.sub(r"[^a-z0-9]+", "_", col.strip().lower()).strip("_")
        for col in df.columns
    ]
    return df

def remove_sensitive_columns(df):
    sensitive = [
        "customer_password",
        "customer_email",
        "customer_fname",
        "customer_lname",
        "customer_street",
        "customer_zipcode"
    ]
    return df.drop(columns=sensitive, errors="ignore")

def clean_dataset(file_path):
    df = pd.read_csv(file_path, encoding="latin-1")
    df = remove_sensitive_columns(df)
    df = clean_column_names(df)
    df = df.drop_duplicates()
    return df
