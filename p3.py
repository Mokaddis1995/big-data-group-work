#PATTERN 4: POSTING LONGEVITY VS. URGENCY
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import kruskal, mannwhitneyu
from datetime import datetime

# Load data
df = pd.read_excel("cleaned_postings_data.xlsx")

# Step 1: Convert UNIX timestamps (milliseconds) to days
df_clean = df.dropna(subset=["listed_time", "expiry", "views"]).copy()
df_clean["listed_date"] = pd.to_datetime(df_clean["listed_time"], unit='ms')
df_clean["expiry_date"] = pd.to_datetime(df_clean["expiry"], unit='ms')

# Step 2: Calculate duration and views/day
df_clean["duration_days"] = (df_clean["expiry_date"] - df_clean["listed_date"]).dt.days
df_clean["views_per_day"] = df_clean["views"] / df_clean["duration_days"]

# Filter impossible durations (expiry before listing)
df_clean = df_clean[df_clean["duration_days"] > 0]

# Step 3: Categorize by urgency
def categorize_urgency(row):
    if row["duration_days"] <= 7:
        return "Urgent (<7 days)"
    elif 7 < row["duration_days"] <= 14:
        return "Standard (7-14 days)"
    else:
        return "Long-running (>14 days)"

df_clean["urgency"] = df_clean.apply(categorize_urgency, axis=1)

# Step 4: Visualizations
plt.figure(figsize=(14, 6))

# Scatter plot (Duration vs. Views/Day)
plt.subplot(1, 2, 1)
scatter = sns.scatterplot(
    data=df_clean.sample(1000, random_state=1),
    x="duration_days",
    y="views_per_day",
    alpha=0.6,
    hue="urgency",
    palette="viridis"
)
plt.title("Daily Views by Posting Duration", fontsize=14)
plt.xlabel("Duration (days)", fontsize=12)
plt.ylabel("Views per day", fontsize=12)

# Box plot comparison - FIXED WARNING HERE
plt.subplot(1, 2, 2)
box = sns.boxplot(
    data=df_clean,
    x="urgency",
    y="views_per_day",
    hue="urgency",  # Explicitly assigned
    order=["Urgent (<7 days)", "Standard (7-14 days)", "Long-running (>14 days)"],
    showfliers=False,
    palette="Blues",
    legend=False  # Remove redundant legend
)
plt.title("Daily Views by Urgency Tier", fontsize=14)
plt.xlabel("Urgency Category", fontsize=12)
plt.ylabel("Views per day", fontsize=12)
plt.xticks(rotation=15)

plt.tight_layout()
plt.show()

# Step 5: Statistical testing
urgent = df_clean[df_clean["urgency"] == "Urgent (<7 days)"]["views_per_day"]
standard = df_clean[df_clean["urgency"] == "Standard (7-14 days)"]["views_per_day"]
long = df_clean[df_clean["urgency"] == "Long-running (>14 days)"]["views_per_day"]

# Kruskal-Wallis test
stat, p_value = kruskal(urgent, standard, long)
print(f"\nKruskal-Wallis Test Results:")
print(f"Statistic: {stat:.2f}, p-value: {p_value:.4f}")

if p_value < 0.05:
    print("\n✅ Significant difference found between groups (p < 0.05)")
    
    # Post-hoc pairwise tests
    print("\nPairwise Mann-Whitney U tests:")
    groups = [("Urgent", urgent), ("Standard", standard), ("Long", long)]
    
    for i in range(len(groups)):
        for j in range(i+1, len(groups)):
            name1, data1 = groups[i]
            name2, data2 = groups[j]
            _, p = mannwhitneyu(data1, data2)
            print(f"{name1} vs {name2}: p={p:.4f}", end=" | ")
            if p < 0.05:
                print("SIGNIFICANT")
            else:
                print("Not significant")
else:
    print("\n❌ No significant difference found between groups (p ≥ 0.05)")

# Additional Insight: Top 10% most viewed jobs
top_10 = df_clean.nlargest(int(len(df_clean)*0.1), "views_per_day")
print(f"\nMedian duration for top 10% viewed jobs: {top_10['duration_days'].median():.1f} days")


### **Interpretation**

#The Kruskal-Wallis test (p < 0.0001) confirms a significant difference in daily views among urgency categories. Pairwise tests reveal that all groups differ significantly, with urgent postings receiving the highest daily engagement.

### **Insights**

#* Although urgent postings attract the most daily views, the **top 10% most-viewed jobs have a median posting duration of 30 days**, suggesting that some long-running postings can still perform exceptionally well if they remain relevant.
#* Employers may benefit from **strategically balancing posting duration**—short enough to create urgency but long enough to capture a broader audience.
