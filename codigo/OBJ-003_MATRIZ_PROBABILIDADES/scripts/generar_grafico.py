import pandas as pd
import matplotlib.pyplot as plt
import os

def generar_grafico_profesor():
    csv_path = '../datos/1_ENTRADA/dataset_historico_limpio.csv'
    
    if not os.path.exists(csv_path):
        print(f"Error: No se encuentra el dataset en {csv_path}")
        return
        
    df = pd.read_csv(csv_path)
    
    # We need to compute counts for specific scenarios:
    # "PotX vs PotY house" -> Home = X, Away = Y, counts of win/tie/lose for Home
    # "PotX vs PotY away" -> Home = Y, Away = X, counts of win/tie/lose for Away (from Pot X perspective)
    # The chart X-axis represents the outcome for the FIRST pot mentioned (e.g., in "Pot1 vs Pot2 away", "win" means Pot 1 won).
    # "Same pot house" -> Home = X, Away = X (sum for all X)
    
    scenarios = [
        {"desc": "Pot1 vs Pot2\nhouse", "home_pot": 1, "away_pot": 2, "perspective": "home"},
        {"desc": "Pot1 vs Pot2\naway", "home_pot": 2, "away_pot": 1, "perspective": "away"},
        {"desc": "Pot2 vs Pot3\nhouse", "home_pot": 2, "away_pot": 3, "perspective": "home"},
        {"desc": "Pot2 vs Pot3\naway", "home_pot": 3, "away_pot": 2, "perspective": "away"},
        {"desc": "Same pot\nhouse", "home_pot": "same", "away_pot": "same", "perspective": "home"},
        
        {"desc": "Pot1 vs Pot3\nhouse", "home_pot": 1, "away_pot": 3, "perspective": "home"},
        {"desc": "Pot1 vs Pot3\naway", "home_pot": 3, "away_pot": 1, "perspective": "away"},
        {"desc": "Pot2 vs Pot4\nhouse", "home_pot": 2, "away_pot": 4, "perspective": "home"},
        {"desc": "Pot2 vs Pot4\naway", "home_pot": 4, "away_pot": 2, "perspective": "away"},
        {"desc": None}, # Empty space in grid
        
        {"desc": "Pot1 vs Pot4\nhouse", "home_pot": 1, "away_pot": 4, "perspective": "home"},
        {"desc": "Pot1 vs Pot4\naway", "home_pot": 4, "away_pot": 1, "perspective": "away"},
        {"desc": "Pot3 vs Pot4\nhouse", "home_pot": 3, "away_pot": 4, "perspective": "home"},
        {"desc": "Pot3 vs Pot4\naway", "home_pot": 4, "away_pot": 3, "perspective": "away"},
        {"desc": None}  # Empty space in grid
    ]
    
    # Create the figure
    fig, axes = plt.subplots(3, 5, figsize=(14, 8))
    fig.subplots_adjust(hspace=0.6, wspace=0.5)
    
    # Outcomes are "V", "E", "D"
    axes_flat = axes.flatten()
    
    for i, scen in enumerate(scenarios):
        ax = axes_flat[i]
        
        if scen["desc"] is None:
            ax.axis('off')
            continue
            
        home_p = scen["home_pot"]
        away_p = scen["away_pot"]
        
        if home_p == "same":
            subset = df[df['Bombo_Local'] == df['Bombo_Visitante']]
        else:
            subset = df[(df['Bombo_Local'] == home_p) & (df['Bombo_Visitante'] == away_p)]
            
        counts = {'win': 0, 'tie': 0, 'lose': 0}
        
        for _, row in subset.iterrows():
            res_l = row['Resultado_Local']
            if scen["perspective"] == "home":
                if res_l == 'V': counts['win'] += 1
                elif res_l == 'E': counts['tie'] += 1
                elif res_l == 'D': counts['lose'] += 1
            else:
                # Away perspective. If Home won ('V'), Away lost ('lose')
                if res_l == 'V': counts['lose'] += 1
                elif res_l == 'E': counts['tie'] += 1
                elif res_l == 'D': counts['win'] += 1
                
        # To match the chart exactly, we might want to scale or normalize if the prof's chart was normalized, 
        # but the Y axis is "# games" up to ~65.
            
        labels = ['win', 'tie', 'lose']
        values = [counts['win'], counts['tie'], counts['lose']]
        
        # Style like the provided image: grey bars with dark borders
        ax.bar(labels, values, color='#bbbbbb', edgecolor='#333333', linewidth=1)
        
        ax.set_title(scen["desc"], fontsize=10, fontweight='bold', pad=10)
        
        # Y axis ticks: 10, 30, 50
        ax.set_yticks([10, 30, 50])
        ax.set_ylim(0, 65)  # To leave some headroom like in the image
        
        # Right and top spines removed
        ax.spines['right'].set_visible(False)
        ax.spines['top'].set_visible(False)
        
        # X-axis tick marks removed
        ax.tick_params(axis='x', length=0)
        
        # Only show "# games" label on the first column
        if i % 5 == 0:
            ax.set_ylabel('# games', fontsize=10)
            
    # Remove any extra unused subplots just in case
    for j in range(len(scenarios), len(axes_flat)):
        axes_flat[j].axis('off')
        
    output_png = 'grafico_profesor.png'
    plt.savefig(output_png, bbox_inches='tight', dpi=300)
    print(f"Gráfico guardado en {os.path.abspath(output_png)}")

if __name__ == "__main__":
    generar_grafico_profesor()
