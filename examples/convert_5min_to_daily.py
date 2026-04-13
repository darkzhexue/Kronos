import argparse
from pathlib import Path

import pandas as pd


def convert_5min_to_daily(input_path: Path, output_path: Path | None = None) -> Path:
    df = pd.read_csv(input_path)

    required_cols = {"timestamps", "open", "close", "high", "low"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")

    df["timestamps"] = pd.to_datetime(df["timestamps"])
    df = df.sort_values("timestamps").reset_index(drop=True)
    df["date"] = df["timestamps"].dt.normalize()

    agg_map = {
        "open": "first",
        "close": "last",
        "high": "max",
        "low": "min",
    }
    if "volume" in df.columns:
        agg_map["volume"] = "sum"
    if "amount" in df.columns:
        agg_map["amount"] = "sum"

    daily_df = (
        df.groupby("date", as_index=False)
        .agg(agg_map)
        .rename(columns={"date": "timestamps"})
    )

    ordered_cols = ["timestamps", "open", "close", "high", "low"]
    if "volume" in daily_df.columns:
        ordered_cols.append("volume")
    if "amount" in daily_df.columns:
        ordered_cols.append("amount")
    daily_df = daily_df[ordered_cols]

    if output_path is None:
        stem = input_path.stem
        if "5min" in stem:
            stem = stem.replace("5min", "day")
        else:
            stem = f"{stem}_day"
        output_path = input_path.with_name(f"{stem}.csv")

    daily_df.to_csv(output_path, index=False)
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Convert 5-minute K-line CSV to daily K-line CSV.")
    parser.add_argument(
        "input",
        nargs="?",
        default="data/HK_ali_09988_kline_5min_all.csv",
        help="Path to the 5-minute CSV file",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Output CSV path. Defaults to replacing 5min with day in the input filename.",
    )
    args = parser.parse_args()

    input_path = Path(args.input).resolve()
    output_path = Path(args.output).resolve() if args.output else None

    result = convert_5min_to_daily(input_path, output_path)
    print(f"Daily K-line saved to: {result}")


if __name__ == "__main__":
    main()
