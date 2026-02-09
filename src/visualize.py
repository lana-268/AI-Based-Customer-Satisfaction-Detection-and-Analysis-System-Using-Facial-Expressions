# src/visualize.py

import os
from datetime import timedelta

import matplotlib.pyplot as plt
import pandas as pd

from storage import DATA_FILE

CHARTS_DIR = "charts"
SAT_ORDER = ["Satisfied", "Neutral", "Unsatisfied"]


def ensure_charts_dir():
    if not os.path.exists(CHARTS_DIR):
        os.makedirs(CHARTS_DIR)


def load_data() -> pd.DataFrame:
    """
    Loads emotions CSV and guarantees these columns exist:
    - date (datetime64)
    - time (string HH:MM:SS)
    - satisfaction (string)
    """
    if not os.path.exists(DATA_FILE):
        print("No data available yet. Run the camera to collect data.")
        return pd.DataFrame()

    df = pd.read_csv(DATA_FILE)

    # --- Normalize datetime/date/time ---
    # Case A: file has "datetime"
    if "datetime" in df.columns:
        dt = pd.to_datetime(df["datetime"], errors="coerce")
        if "date" not in df.columns:
            df["date"] = dt
        else:
            df["date"] = pd.to_datetime(df["date"], errors="coerce")
        if "time" not in df.columns:
            df["time"] = dt.dt.strftime("%H:%M:%S")
        else:
            df["time"] = df["time"].astype(str)

    # Case B: file has "date" and maybe "time"
    elif "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"], errors="coerce")
        if "time" not in df.columns:
            # if time missing, fake "00:00:00" so code never breaks
            df["time"] = "00:00:00"
        else:
            df["time"] = df["time"].astype(str)

    else:
        print("CSV format unexpected: missing 'date' or 'datetime' column.")
        return pd.DataFrame()

    # Drop rows where date failed to parse
    df = df.dropna(subset=["date"])

    # --- Normalize satisfaction labels ---
    if "satisfaction" not in df.columns:
        print("CSV format unexpected: missing 'satisfaction' column.")
        return pd.DataFrame()

    df["satisfaction"] = df["satisfaction"].astype(str)

    # helper for rates
    df["is_satisfied"] = df["satisfaction"].apply(lambda x: 1 if x == "Satisfied" else 0)

    return df


def print_manager_summary(df: pd.DataFrame):
    """
    Prints a quick daily summary for the latest date in the dataset.
    """
    if df.empty:
        print("No data available.")
        return

    latest_day = df["date"].dt.date.max()
    day_df = df[df["date"].dt.date == latest_day]

    total = len(day_df)
    if total == 0:
        print("No data for latest day.")
        return

    counts = day_df["satisfaction"].value_counts()
    sat = counts.get("Satisfied", 0)
    neu = counts.get("Neutral", 0)
    uns = counts.get("Unsatisfied", 0)

    sat_p = round((sat / total) * 100)
    neu_p = round((neu / total) * 100)
    uns_p = round((uns / total) * 100)

    print(f"\n📊 DAILY CUSTOMER SATISFACTION SUMMARY ({latest_day})")
    print("------------------------------------------")
    print(f"Total customers analyzed: {total}")
    print(f"Satisfied: {sat_p}%")
    print(f"Neutral: {neu_p}%")
    print(f"Unsatisfied: {uns_p}%")

    if sat_p >= uns_p:
        print("⭐ KEY INSIGHT: Overall satisfaction is positive today.")
    else:
        print("⭐ KEY INSIGHT: Satisfaction is low today; investigate possible issues.")


def _key_insight_text(subset: pd.DataFrame) -> str:
    """
    Returns a short insight line for the plotted period.
    """
    if subset.empty:
        return "Key insight: No data in this period."

    counts = subset["satisfaction"].value_counts()
    total = len(subset)
    leader = counts.idxmax()
    leader_count = int(counts.max())

    sat = int(counts.get("Satisfied", 0))
    neu = int(counts.get("Neutral", 0))
    uns = int(counts.get("Unsatisfied", 0))

    if sat >= uns:
        sentiment = "Satisfaction trending positive."
    else:
        sentiment = "Satisfaction trending low; investigate issues."

    return (
        f"Key insight: {leader} leads ({leader_count}/{total}). "
        f"Satisfied={sat}, Neutral={neu}, Unsatisfied={uns}. {sentiment}"
    )


def _plot_grouped_counts(subset: pd.DataFrame, group_col: str, title: str, xlabel: str, output_path: str):
    """
    Creates a grouped bar chart for counts of satisfaction over a timeline group column.
    Example groups: time_slot, day, month
    """
    ensure_charts_dir()

    if subset.empty:
        print("No data available for:", title)
        return

    grouped = subset.groupby([group_col, "satisfaction"]).size().reset_index(name="count")
    if grouped.empty:
        print("No grouped data for:", title)
        return

    pivot = grouped.pivot(index=group_col, columns="satisfaction", values="count").fillna(0)

    # Ensure columns exist in consistent order
    for cat in SAT_ORDER:
        if cat not in pivot.columns:
            pivot[cat] = 0
    pivot = pivot[SAT_ORDER]

    # Keep timeline order
    pivot = pivot.sort_index()

    x = range(len(pivot))
    width = 0.25

    plt.figure(figsize=(11, 5))
    for i, cat in enumerate(SAT_ORDER):
        plt.bar([v + i * width for v in x], pivot[cat], width, label=cat)

    plt.xticks([v + width for v in x], pivot.index, rotation=45)
    plt.xlabel(xlabel)
    plt.ylabel("Count")
    plt.title(title)
    plt.legend()

    insight = _key_insight_text(subset)
    plt.figtext(0.5, 0.02, insight, ha="center", fontsize=9)

    plt.tight_layout(rect=[0, 0.07, 1, 0.98])
    plt.savefig(output_path, bbox_inches="tight")
    plt.close()
    print("Saved:", output_path)


def plot_daily_timeline(df: pd.DataFrame):
    """
    Daily timeline for latest day, grouped by 30-minute slots.
    """
    latest_day = df["date"].dt.date.max()
    day_df = df[df["date"].dt.date == latest_day].copy()
    if day_df.empty:
        print("No data for latest day.")
        return

    # Convert time string to datetime
    t = pd.to_datetime(day_df["time"], format="%H:%M:%S", errors="coerce")

    # 30-minute bins (e.g. 14:07 -> 14:00, 14:45 -> 14:30)
    day_df["time_slot"] = t.dt.floor("30min").dt.strftime("%H:%M")

    # Fallback if time parsing failed
    day_df["time_slot"] = day_df["time_slot"].fillna(day_df["time"].str.slice(0, 5))

    output_path = os.path.join(CHARTS_DIR, f"daily_timeline_{latest_day}.png")
    _plot_grouped_counts(
        day_df,
        "time_slot",
        f"Daily Satisfaction by Time ({latest_day})",
        "Time (30-minute slots)",
        output_path,
    )


def plot_weekly_timeline(df: pd.DataFrame):
    """
    Weekly timeline for last 7 days (including latest day), grouped by date.
    """
    end_day = df["date"].dt.date.max()
    start_day = end_day - timedelta(days=6)

    week_df = df[(df["date"].dt.date >= start_day) & (df["date"].dt.date <= end_day)].copy()
    if week_df.empty:
        print("No data for last 7 days.")
        return

    week_df["day"] = week_df["date"].dt.strftime("%Y-%m-%d")

    output_path = os.path.join(CHARTS_DIR, f"weekly_timeline_{start_day}_to_{end_day}.png")
    _plot_grouped_counts(
        week_df,
        "day",
        f"Weekly Satisfaction by Day ({start_day} to {end_day})",
        "Date",
        output_path,
    )


def plot_monthly_timeline(df: pd.DataFrame):
    """
    Monthly timeline for all data, grouped by month (YYYY-MM).
    """
    month_df = df.copy()
    month_df["month"] = month_df["date"].dt.strftime("%Y-%m")

    output_path = os.path.join(CHARTS_DIR, "monthly_timeline.png")
    _plot_grouped_counts(
        month_df,
        "month",
        "Monthly Satisfaction Counts",
        "Month",
        output_path,
    )


def main():
    df = load_data()
    if df.empty:
        return

    # Print a simple summary to terminal
    print_manager_summary(df)

    # Generate all charts automatically (demo-safe)
    plot_daily_timeline(df)
    plot_weekly_timeline(df)
    plot_monthly_timeline(df)

    print("\n✅ Done. Charts saved in the 'charts' folder.")


if __name__ == "__main__":
    main()