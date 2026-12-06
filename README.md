# Industrial Energy Performance & Cost Reduction Analysis

An end-to-end data analytics and business intelligence project evaluating **35,040 high-resolution (15-minute interval) electrical telemetry readings** from a steel manufacturing facility across 2018. Sourced from the **UCI Machine Learning Repository**, the raw telemetry was cleaned, engineered, and statistically modeled in **Google Colab (Python)** before being loaded into **Microsoft Power BI** to build an interactive 3-page executive dashboard.

---

## Project Roadmap & Workflow

- [x] **1. Data Sourcing & Ingestion:** Retrieved the 2018 Steel Industry Energy Consumption dataset (35,040 intervals) from the **UCI Machine Learning Repository** and loaded it into **Google Colab**.
- [x] **2. Data Quality & Cleaning (Google Colab):** Audited missing values, verified decimal precision for `CO2(tCO2)` and reactive power, and standardized timestamps.
- [x] **3. Feature Engineering (Google Colab):** Created operational shift windows (`Time_Period`), `Day_Name`, `Is_Weekend` indicators, and statistical `Potential_Outlier` flags.
- [x] **4. Exploratory & Statistical Analysis (Google Colab):** Evaluated seasonal demand, twin-peak shift curves, weekday vs. weekend shutdown discipline, and power factor distributions.
- [x] **5. Economic & Environmental Scenario Modeling (Google Colab):** Modeled 1% to 10%+ energy and CO₂ reduction tiers and exported clean summary CSVs for BI integration.
- [x] **6. Data Modeling & Dashboarding (Power BI):** Built a star schema anchored by `Dim_Date` with custom DAX measures across three synced interactive report pages.
- [x] **7. Executive Business Reporting & Documentation:** Translated technical findings into practical engineering recommendations and published full portfolio documentation.

---

## Key Analytical Findings

* **Annual Energy & Carbon Baseline:** The facility consumed **959,420 kWh (959.42 MWh)** across 2018 (averaging **2,630 kWh/day**) and generated **403.81 metric tons of CO₂**.
* **Twin-Peak Operational Rhythm:** Demand surges during active weekday shifts (**08:00–11:00** and **14:00–17:00**), dips during the midday changeover, and drops sharply on weekends when operations shift to `Light_Load` baseload maintenance.
* **Power Quality Deficit (80.58% Power Factor):** An average lagging power factor of **80.58%** falls well below the standard **90%–95%** industrial benchmark, exposing the plant to reactive power utility penalties and transformer strain.
* **Anomaly & Spike Detection:** Threshold modeling isolated **328 extreme 15-minute spike intervals** concentrated during `Maximum_Load` startup windows.
* **Reduction Scenario Impact:** Achieving a conservative **5% efficiency target** saves **47,980 kWh** and avoids **20.19 tCO₂** annually, scaling to **95,942 kWh** and **40.38 tCO₂** under a **10% optimization scenario**.

---

## Interactive Power BI Dashboard

### 1. Executive Overview
![Executive Overview](01_executive_overview.png.png)

### 2. Operational & Time-of-Day Analysis
![Operational and Time Analysis](02_operational_time_analysis.png.png)

### 3. Outliers & Economic Savings Scenarios
![Outliers and Economic Savings](03_outliers_economic_savings.png.png)

---

## Repository Files & Tech Stack

* **Tools Used:** Google Colab (Python, Pandas, NumPy, SciPy), Microsoft Power BI Desktop (Power Query, DAX, Star Schema Modeling), GitHub.
* `industrial_energy_eda.py` — Google Colab Python script covering data cleaning, EDA, statistical outlier detection, and reduction scenario modeling.
* `Industrial_Energy_Analysis.pbix` — Interactive 3-page Microsoft Power BI Desktop dashboard.
* `Report.pdf` — Executive Business Interpretation and Cost Reduction Report.
* `Daily_Consumption.csv`, `Monthly_Consumption.csv`, `Hourly_Consumption.csv`, `Load_Type_Summary.csv`, `Power_Factor_CO2_Summary.csv`, `Outlier_Records.csv` — Exported analytical datasets powering the Power BI star schema.

---

## References

1. Sathishkumar, V. E., Shin, C., & Cho, Y. (2021). *Steel Industry Energy Consumption* [Dataset]. UCI Machine Learning Repository. https://doi.org
2. Sathishkumar, V. E., Shin, C., & Cho, Y. (2021). Efficient energy consumption prediction model for a data analytic-enabled industry building in a smart city. *Building Research & Information*,
    49(1), 127–143. https://doi.org
4. Institute of Electrical and Electronics Engineers. (1993). *IEEE recommended practice for electric power distribution for industrial plants* (IEEE Std 141-1993, Red Book). IEEE.
5. Department of Environmental Affairs. (2016). *Technical guidelines for monitoring, reporting and verification of greenhouse gas emissions by industry* (TG-2016.1). Republic of South Africa.
