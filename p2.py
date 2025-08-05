#PATTERN 2: COMPENSATION TRANSPARENCY EFFECT
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import kruskal

# Load data
df = pd.read_excel(r'C:\Users\mokad\Downloads\Big-data\cleaned_postings_data.xlsx')

# Step 1: Filter valid salary data
df_salary = df.dropna(subset=["min_salary", "max_salary", "views"]).copy()

# Step 2: Calculate range width (%)
df_salary["range_width"] = (df_salary["max_salary"] - df_salary["min_salary"]) / df_salary["min_salary"]

# Step 3: Categorize transparency
def categorize_transparency(row):
    if row["min_salary"] == row["max_salary"]:
        return "Exact salary"
    elif row["range_width"] < 0.2:  # <20% range
        return "Narrow range (<20%)"
    else:
        return "Wide range (≥20%)"

df_salary["transparency_type"] = df_salary.apply(categorize_transparency, axis=1)

# Step 4: Visualize
plt.figure(figsize=(10, 6))
sns.boxplot(
    data=df_salary,
    x="transparency_type",
    y="views",
    hue="transparency_type",
    order=["Exact salary", "Narrow range (<20%)", "Wide range (≥20%)"],
    showfliers=False,
    palette="viridis",
    legend=False
)
plt.title("Job Views by Salary Transparency Type", fontsize=14)
plt.xlabel("Salary Transparency Category", fontsize=12)
plt.ylabel("Number of Views", fontsize=12)
plt.xticks(rotation=15)
plt.tight_layout()
plt.show()

# Step 5: Statistical test
exact = df_salary[df_salary["transparency_type"] == "Exact salary"]["views"]
narrow = df_salary[df_salary["transparency_type"] == "Narrow range (<20%)"]["views"]
wide = df_salary[df_salary["transparency_type"] == "Wide range (≥20%)"]["views"]

stat, p_value = kruskal(exact, narrow, wide)
print(f"Kruskal-Wallis Test: p-value = {p_value:.4f}")

if p_value < 0.05:
    print("✅ Reject H₀: Salary transparency significantly affects views.")
    # Post-hoc pairwise comparisons
    from scipy.stats import mannwhitneyu
    print("\nPairwise comparisons (Mann-Whitney U):")
    for group1, group2 in [("Exact", "Narrow"), ("Exact", "Wide"), ("Narrow", "Wide")]:
        g1 = exact if group1 == "Exact" else narrow if group1 == "Narrow" else wide
        g2 = exact if group2 == "Exact" else narrow if group2 == "Narrow" else wide
        _, p = mannwhitneyu(g1, g2)
        print(f"{group1} vs {group2}: p={p:.4f}")
else:
    print("❌ Fail to reject H₀: No significant effect found.")


### **Interpretation**

#The Kruskal-Wallis test (p = 0.0001) indicates that salary transparency significantly influences job posting views. Pairwise tests reveal that postings with an exact salary receive significantly different views compared to both narrow and wide ranges, and narrow ranges also differ significantly from wide ranges.

### **Insights**

#* Job postings with **narrow salary ranges (<20%)** tend to attract more views, suggesting candidates prefer clear and predictable compensation information.
#* Wide salary ranges (≥20%) may reduce applicant interest, as they signal uncertainty or lack of transparency in pay.
