import pandas as pd
import numpy as np
from scipy.stats import pearsonr, spearmanr

# Read the CSV file
df = pd.read_csv('HistoricalRaceData_Marbles.csv')

# Define the stat columns and target column
stat_columns = ['Momentum', 'Luck', 'Adaptability', 'Agility', 'Clutch']
target = 'Final Rank'

# Get unique environments
environments = df['Environment'].unique()

print("=" * 80)
print("MARBLE STATS CORRELATION WITH PLACEMENT (Final Rank)")
print("=" * 80)
print(f"Note: Negative correlation with Final Rank is GOOD (lower rank is better placement)\n")

# Calculate correlations for each environment
for env in sorted(environments):
    env_data = df[df['Environment'] == env]
    
    print(f"\n{'='*80}")
    print(f"ENVIRONMENT: {env.upper()}")
    print(f"{'='*80}")
    print(f"Number of races: {env_data['Race_ID'].nunique()}")
    print(f"Number of observations: {len(env_data)}\n")
    
    print(f"{'Stat':<20} {'Pearson r':<15} {'p-value':<15} {'Spearman ρ':<15} {'p-value':<15}")
    print("-" * 80)
    
    for stat in stat_columns:
        # Calculate Pearson correlation
        pearson_r, pearson_p = pearsonr(env_data[stat], env_data[target])
        
        # Calculate Spearman correlation (rank-based)
        spearman_rho, spearman_p = spearmanr(env_data[stat], env_data[target])
        
        print(f"{stat:<20} {pearson_r:>7.4f}       {pearson_p:>7.4f}        {spearman_rho:>7.4f}       {spearman_p:>7.4f}")

print("\n" + "=" * 80)
print("OVERALL CORRELATIONS (All Environments Combined)")
print("=" * 80)
print(f"\n{'Stat':<20} {'Pearson r':<15} {'p-value':<15} {'Spearman ρ':<15} {'p-value':<15}")
print("-" * 80)

for stat in stat_columns:
    pearson_r, pearson_p = pearsonr(df[stat], df[target])
    spearman_rho, spearman_p = spearmanr(df[stat], df[target])
    print(f"{stat:<20} {pearson_r:>7.4f}       {pearson_p:>7.4f}        {spearman_rho:>7.4f}       {spearman_p:>7.4f}")

print("\n" + "=" * 80)
print("INTERPRETATION GUIDE")
print("=" * 80)
print("• Pearson r: Measures linear relationship (-1 to +1)")
print("• Spearman ρ: Measures rank-based relationship (rank correlation)")
print("• p-value < 0.05: Statistically significant correlation")
print("• Negative correlation: Higher stat value → Better placement (lower rank number)")
print("• Positive correlation: Higher stat value → Worse placement (higher rank number)")
