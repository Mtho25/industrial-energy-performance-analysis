
# ======================================================================
# PROJECT: Industrial Energy Consumption EDA and Advanced Analytics
# AUTHOR: Automated EDA Subagent
# DESCRIPTION: End-to-end pipeline covering cleaning, feature engineering, 
#              statistical hypothesis testing, and scenario analysis.
# ======================================================================

import os
import shutil
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import mannwhitneyu, kruskal

# Set visualisation style
sns.set_theme(style="whitegrid")
pd.set_option("display.max_columns", None)

def run_pipeline(csv_path):
    print("--- Step 1: Loading Dataset ---")
    df = pd.read_csv(csv_path)
    print(f"Dataset loaded successfully with shape: {df.shape}")

    print("\n--- Step 2: Timestamp Reconstruction & Sorting ---")
    df["Parsed_Date"] = pd.to_datetime(df["date"], format="%d/%m/%Y %H:%M")
    df["Calendar_Date"] = df["Parsed_Date"].dt.normalize()
    df["Timestamp"] = df["Calendar_Date"] + pd.to_timedelta(df["NSM"], unit="s")
    df = df.sort_values(by="Timestamp").reset_index(drop=True)
    print("Dataset sorted chronologically.")

    print("\n--- Step 3: Feature Engineering ---")
    df["Year"] = df["Timestamp"].dt.year
    df["Month"] = df["Timestamp"].dt.month
    df["Month_Name"] = df["Timestamp"].dt.month_name()
    df["Day"] = df["Timestamp"].dt.day
    df["Hour"] = df["Timestamp"].dt.hour
    df["Minute"] = df["Timestamp"].dt.minute
    df["Date_Only"] = df["Timestamp"].dt.date
    df["Is_Weekend"] = df["WeekStatus"].map({"Weekday": 0, "Weekend": 1})
    
    def classify_time(hour):
        if 0 <= hour < 6: return "Night"
        elif 6 <= hour < 12: return "Morning"
        elif 12 <= hour < 18: return "Afternoon"
        else: return "Evening"
    df["Time_Period"] = df["Hour"].apply(classify_time)
    df["Year_Month"] = df["Timestamp"].dt.strftime("%Y-%m")
    df["Actual_Day"] = df["Timestamp"].dt.day_name()
    print("Time-based and categorical features engineered successfully.")

    print("\n--- Step 4: Outlier Detection using IQR ---")
    Q1 = df["Usage_kWh"].quantile(0.25)
    Q3 = df["Usage_kWh"].quantile(0.75)
    IQR = Q3 - Q1
    lower_bound = Q1 - (1.5 * IQR)
    upper_bound = Q3 + (1.5 * IQR)
    df["Potential_Outlier"] = (df["Usage_kWh"] < lower_bound) | (df["Usage_kWh"] > upper_bound)
    print(f"Outliers identified: {df['Potential_Outlier'].sum()} records ({round(df['Potential_Outlier'].mean()*100, 2)}%)")

    print("\n--- Step 5: Aggregating Data for Power BI ---")
    output_folder = "Industrial_Energy_Analysis_Exports"
    os.makedirs(output_folder, exist_ok=True)

    # Daily
    daily_consumption = df.groupby("Date_Only").agg(
        Total_Usage_kWh=("Usage_kWh", "sum"),
        Average_Usage_kWh=("Usage_kWh", "mean"),
        Maximum_Usage_kWh=("Usage_kWh", "max"),
        Minimum_Usage_kWh=("Usage_kWh", "min"),
        CO2_Total=("CO2(tCO2)", "sum")
    ).reset_index()

    # Weekly
    weekly_consumption = df.set_index("Timestamp").resample("W").agg(
        Total_Usage_kWh=("Usage_kWh", "sum"),
        Average_Usage_kWh=("Usage_kWh", "mean"),
        Maximum_Usage_kWh=("Usage_kWh", "max"),
        CO2_Total=("CO2(tCO2)", "sum")
    ).reset_index()

    # Monthly
    monthly_summary = df.groupby("Year_Month").agg(
        Total_Usage_kWh=("Usage_kWh", "sum"),
        Average_Usage_kWh=("Usage_kWh", "mean"),
        Maximum_Usage_kWh=("Usage_kWh", "max"),
        CO2_Total=("CO2(tCO2)", "sum"),
        Number_of_Records=("Usage_kWh", "count")
    ).reset_index()

    # Load Type
    powerbi_load = df.groupby("Load_Type").agg(
        Total_Usage_kWh=("Usage_kWh", "sum"),
        Average_Usage_kWh=("Usage_kWh", "mean"),
        Median_Usage_kWh=("Usage_kWh", "median"),
        Total_CO2=("CO2(tCO2)", "sum"),
        Record_Count=("Usage_kWh", "count")
    ).reset_index()

    # Hourly
    powerbi_hourly = df.groupby("Hour").agg(
        Average_Usage_kWh=("Usage_kWh", "mean"),
        Maximum_Usage_kWh=("Usage_kWh", "max"),
        Total_Usage_kWh=("Usage_kWh", "sum")
    ).reset_index()

    # Power Factor & CO2 Summary
    power_factor_summary = df.groupby("Load_Type").agg(
        Average_Lagging_PF=("Lagging_Current_Power_Factor", "mean"),
        Average_Leading_PF=("Leading_Current_Power_Factor", "mean"),
        Average_CO2=("CO2(tCO2)", "mean"),
        Total_CO2=("CO2(tCO2)", "sum"),
        Average_Usage=("Usage_kWh", "mean")
    ).reset_index().round(3)

    print("\n--- Step 6: Baseline Metrics & Savings Scenarios ---")
    baseline_energy = df["Usage_kWh"].sum()
    baseline_co2 = df["CO2(tCO2)"].sum()
    
    baseline_metrics = pd.DataFrame({
        "Metric": [
            "Total recorded electricity consumption",
            "Total recorded CO2",
            "Average daily electricity consumption",
            "Maximum daily electricity consumption",
            "Maximum 15-minute interval consumption"
        ],
        "Value": [
            baseline_energy,
            baseline_co2,
            daily_consumption["Total_Usage_kWh"].mean(),
            daily_consumption["Total_Usage_kWh"].max(),
            df["Usage_kWh"].max()
        ],
        "Unit": ["kWh", "tCO2", "kWh/day", "kWh/day", "kWh per recorded interval"]
    })

    reduction_rates = [0.01, 0.03, 0.05, 0.10]
    scenario_results = []
    for rate in reduction_rates:
        scenario_results.append({
            "Reduction_Percentage": rate * 100,
            "Baseline_Energy_kWh": baseline_energy,
            "Estimated_Energy_Saved_kWh": baseline_energy * rate,
            "Remaining_Energy_kWh": baseline_energy * (1 - rate),
            "Estimated_CO2_Avoided_tCO2": baseline_co2 * rate
        })
    energy_scenarios = pd.DataFrame(scenario_results)

    print("\n--- Step 7: Hypothesis Testing ---")
    weekday_data = df.loc[df["WeekStatus"] == "Weekday", "Usage_kWh"]
    weekend_data = df.loc[df["WeekStatus"] == "Weekend", "Usage_kWh"]
    u_stat, p_val_mw = mannwhitneyu(weekday_data, weekend_data, alternative="two-sided")
    print(f"Mann-Whitney U Test p-value: {p_val_mw}")

    print("\n--- Step 8: Exporting Output Datasets to CSV ---")
    exports = {
        "Cleaned_Industrial_Energy_Data.csv": df,
        "Daily_Consumption.csv": daily_consumption,
        "Weekly_Consumption.csv": weekly_consumption,
        "Monthly_Consumption.csv": monthly_summary,
        "Load_Type_Summary.csv": powerbi_load,
        "Hourly_Consumption.csv": powerbi_hourly,
        "Power_Factor_CO2_Summary.csv": power_factor_summary,
        "Baseline_Metrics.csv": baseline_metrics,
        "Energy_Reduction_Scenarios.csv": energy_scenarios
    }
    
    for filename, data in exports.items():
        data.to_csv(os.path.join(output_folder, filename), index=False)
        print(f"Exported: {filename}")

    shutil.make_archive("Industrial_Energy_Analysis_Exports", "zip", output_folder)
    print("\nPipeline execution completed successfully!")

if __name__ == '__main__':
    # Assuming the extracted CSV file is present in the current directory
    csv_file = 'Steel_industry_data.csv'
    if os.path.exists(csv_file):
        run_pipeline(csv_file)
    else:
        print(f"Please ensure '{csv_file}' is in the current directory.")
