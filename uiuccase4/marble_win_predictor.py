import pandas as pd
import numpy as np
from scipy.stats import pearsonr
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
import pickle

# Read the CSV file
df = pd.read_csv('HistoricalRaceData_Marbles.csv')

# Define the stat columns
stat_columns = ['Momentum', 'Luck', 'Adaptability', 'Agility', 'Clutch']
environments = sorted(df['Environment'].unique())

# Create binary outcome: 1 = Won (rank 1), 0 = Did not win
df['Won'] = (df['Final Rank'] == 1).astype(int)

# Train logistic regression models for each environment
models = {}
scalers = {}

print("Training prediction models for each environment...")
for env in environments:
    env_data = df[df['Environment'] == env]
    
    X = env_data[stat_columns].values
    y = env_data['Won'].values
    
    # Standardize the features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Train logistic regression
    model = LogisticRegression(random_state=42, max_iter=1000)
    model.fit(X_scaled, y)
    
    models[env] = model
    scalers[env] = scaler
    print(f"  ✓ {env} model trained")

print("\n" + "="*80)
print("MARBLE RACE WIN PREDICTOR")
print("="*80)

def predict_marble_placement(environment, marbles_data):
    """
    Predict placement and win probability for marbles.
    
    Args:
        environment (str): Race environment
        marbles_data (list): List of dicts with keys 'name' and stat columns
    
    Returns:
        pd.DataFrame: Sorted predictions
    """
    
    if environment not in models:
        print(f"Error: Unknown environment '{environment}'")
        return None
    
    # Prepare data
    marble_names = [m['name'] for m in marbles_data]
    X = np.array([[m[stat] for stat in stat_columns] for m in marbles_data])
    
    # Scale using the trained scaler
    X_scaled = scalers[environment].transform(X)
    
    # Get win probabilities
    win_probs = models[environment].predict_proba(X_scaled)[:, 1]
    
    # Normalize probabilities to sum to 100%
    win_probs = win_probs / win_probs.sum()
    
    # Create results dataframe
    results = pd.DataFrame({
        'Marble': marble_names,
        'Win Probability': win_probs * 100,
        'Placement': 6 - np.argsort(win_probs)  # Ranking (1 = best)
    })
    
    # Sort by win probability
    results = results.sort_values('Win Probability', ascending=False).reset_index(drop=True)
    
    return results

def interactive_mode():
    """Run the predictor in interactive mode."""
    
    while True:
        print("\n" + "="*80)
        print("SELECT ENVIRONMENT")
        print("="*80)
        
        for i, env in enumerate(environments, 1):
            print(f"{i}. {env}")
        print("0. Exit")
        
        try:
            env_choice = int(input("\nEnter choice (0-4): "))
            
            if env_choice == 0:
                print("Goodbye!")
                break
            
            if env_choice < 1 or env_choice > len(environments):
                print("Invalid choice. Please try again.")
                continue
            
            selected_env = environments[env_choice - 1]
            
            print(f"\n" + "="*80)
            print(f"RACE ENVIRONMENT: {selected_env.upper()}")
            print("="*80)
            print("Enter marble stats (values should be between 0-100)")
            print("Stats: Momentum, Luck, Adaptability, Agility, Clutch\n")
            
            marbles_data = []
            marble_count = int(input("How many marbles are racing? (typically 6): "))
            
            for i in range(marble_count):
                print(f"\n--- Marble {i+1} ---")
                name = input(f"Enter marble name: ").strip()
                
                if not name:
                    name = f"Marble {i+1}"
                
                stats = {}
                for stat in stat_columns:
                    while True:
                        try:
                            value = int(input(f"{stat} (0-100): "))
                            if 0 <= value <= 100:
                                stats[stat] = value
                                break
                            else:
                                print("Please enter a value between 0 and 100.")
                        except ValueError:
                            print("Please enter a valid number.")
                
                stats['name'] = name
                marbles_data.append(stats)
            
            # Get predictions
            predictions = predict_marble_placement(selected_env, marbles_data)
            
            print("\n" + "="*80)
            print("RACE PREDICTIONS")
            print("="*80)
            print(f"Environment: {selected_env}")
            print()
            print(f"{'Rank':<6} {'Marble':<25} {'Win Probability':<20} {'Est. Placement':<15}")
            print("-"*80)
            
            for idx, row in predictions.iterrows():
                rank = idx + 1
                print(f"{rank:<6} {row['Marble']:<25} {row['Win Probability']:>6.2f}%           {row['Placement']:>2.0f}")
            
            print("\n" + "-"*80)
            winner = predictions.iloc[0]
            print(f"🏆 PREDICTED WINNER: {winner['Marble']} ({winner['Win Probability']:.1f}% chance)")
            print()
            
        except ValueError:
            print("Invalid input. Please try again.")
        except Exception as e:
            print(f"Error: {e}")

def batch_prediction(environment, marbles_dict):
    """
    Run batch prediction without interactive mode.
    
    Args:
        environment (str): Race environment
        marbles_dict (dict): Dict with marble names as keys and stat lists as values
                           Format: {'MarbleName': [momentum, luck, adapt, agility, clutch]}
    """
    marbles_data = []
    for name, stats in marbles_dict.items():
        stat_dict = {'name': name}
        for i, stat in enumerate(stat_columns):
            stat_dict[stat] = stats[i]
        marbles_data.append(stat_dict)
    
    return predict_marble_placement(environment, marbles_data)

if __name__ == "__main__":
    interactive_mode()
