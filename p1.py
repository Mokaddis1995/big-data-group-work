#PATTERN 1: COMPANY SIZE IMPACT ON APPLICANT INTEREST
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.stats import kruskal, mannwhitneyu

# Load and prepare data
df = pd.read_excel(r'C:\Users\mokad\Downloads\Big-data\cleaned_postings_data.xlsx')
df_clean = df.dropna(subset=["employee_count", "views"]).copy()

# Categorize company size
def categorize_company_size(row):
    if row["employee_count"] < 100:
        return "Small (<100)"
    elif 100 <= row["employee_count"] < 1000:
        return "Medium (100-1K)"
    elif 1000 <= row["employee_count"] < 10000:
        return "Large (1K-10K)"
    else:
        return "Enterprise (10K+)"

df_clean["company_size"] = df_clean.apply(categorize_company_size, axis=1)

# Visualization
plt.figure(figsize=(12, 6))
sns.boxplot(
    data=df_clean,
    x="company_size",
    y="views",
    hue="company_size",
    order=["Small (<100)", "Medium (100-1K)", "Large (1K-10K)", "Enterprise (10K+)"],
    showfliers=False,
    palette="Blues",
    legend=False
)
plt.title("Job Posting Views by Company Size", fontsize=16, pad=20)
plt.xlabel("Company Size Category", fontsize=14)
plt.ylabel("Number of Views", fontsize=14)
plt.xticks(rotation=45)
sns.despine()
plt.show()

# Statistical analysis
groups = {
    "Small (<100)": df_clean[df_clean["company_size"] == "Small (<100)"]["views"],
    "Medium (100-1K)": df_clean[df_clean["company_size"] == "Medium (100-1K)"]["views"],
    "Large (1K-10K)": df_clean[df_clean["company_size"] == "Large (1K-10K)"]["views"],
    "Enterprise (10K+)": df_clean[df_clean["company_size"] == "Enterprise (10K+)"]["views"]
}

# Kruskal-Wallis test
stat, p_value = kruskal(*groups.values())
print(f"\n{'='*50}\nKruskal-Wallis Test Results:\n{'='*50}")
print(f"Test Statistic: {stat:.2f}\np-value: {p_value:.4e}")

if p_value < 0.05:
    print("\n✅ Significant difference found between company size groups (p < 0.05)")
    
    # Post-hoc pairwise comparisons
    print("\nPairwise Mann-Whitney U Tests:")
    sizes = list(groups.keys())
    results = []
    
    for i in range(len(sizes)):
        for j in range(i+1, len(sizes)):
            _, p = mannwhitneyu(groups[sizes[i]], groups[sizes[j]])
            median_diff = groups[sizes[j]].median() - groups[sizes[i]].median()
            results.append({
                "Comparison": f"{sizes[i]} vs {sizes[j]}",
                "p-value": p,
                "Median View Difference": median_diff,
                "Significant": p < 0.05
            })
    
    # Display results
    results_df = pd.DataFrame(results)
    print(results_df.to_markdown(tablefmt="grid", index=False))
    
else:
    print("\n❌ No significant difference found between company size groups")

# Calculate median views by size
median_views = df_clean.groupby("company_size")["views"].median().sort_values(ascending=False)
print(f"\nMedian Views by Company Size:\n{median_views.to_markdown(tablefmt='grid')}")


### **Interpretation**

#The Kruskal-Wallis test shows a significant difference in job posting views across company size categories (p = 0.0007). Pairwise tests reveal that Enterprise (10K+) companies receive significantly fewer views than other company sizes, while no significant differences exist between Small, Medium, and Large companies.

### **Insights**

#* Applicants tend to show slightly less interest in job postings from very large (Enterprise) companies compared to smaller organizations.
#* Medium and Large companies seem to attract similar engagement levels, suggesting that company size beyond a certain threshold does not necessarily increase applicant interest.


