import csv
import pandas as pd

def load_data(file) -> pd.DataFrame:
    """
    Load CSV or Excel files safely.
    """

    file_name = file.name.lower()

    if file_name.endswith((".xlsx", ".xls", ".xlsm")):

        df = pd.read_excel(file)

    elif file_name.endswith(".csv"):

        encodings = [
            "utf-8",
            "utf-8-sig",
            "latin1",
            "cp1252",
        ]

        last_error = None

        for encoding in encodings:

            try:

                file.seek(0)

                sample = file.read(4096).decode(
                    encoding,
                    errors="ignore",
                )

                file.seek(0)

                delimiter = csv.Sniffer().sniff(
                    sample
                ).delimiter

                df = pd.read_csv(
                    file,
                    encoding=encoding,
                    sep=delimiter,
                )

                break

            except Exception as error:

                last_error = error

        else:

            raise ValueError(
                f"Unable to read CSV file. {last_error}"
            )

    else:

        raise ValueError(
            "Unsupported file format. Please upload CSV or Excel files."
        )

    df = df.dropna(how="all")

    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
    )

    return df
