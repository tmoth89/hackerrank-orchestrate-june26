import pandas as pd


def load_claims(path):
    return pd.read_csv(path)


def load_history(path):

    df = pd.read_csv(path)

    return {
        row.user_id: row.to_dict()
        for _, row in df.iterrows()
    }


def load_requirements(path):

    df = pd.read_csv(path)

    return df.to_dict("records")