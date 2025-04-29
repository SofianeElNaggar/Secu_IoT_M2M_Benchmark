import matplotlib.pyplot as plt
import pandas as pd

# Chemin vers votre fichier .log
log_file_path = 'coap_chacha_client_metrics.log'

# Lire les données depuis le fichier .log
df = pd.read_csv(log_file_path)

# Convertir la colonne 'IsLogging' en booléen
df['IsLogging'] = df['IsLogging'].astype(bool)

# Trouver les indices où IsLogging change de False à True et vice versa
logging_changes = df['IsLogging'].diff().fillna(False)
start_logging_indices = df.index[logging_changes & df['IsLogging']]
end_logging_indices = df.index[logging_changes & ~df['IsLogging']]

# Créer une figure et des sous-graphiques
fig, (ax1, ax2) = plt.subplots(2, 1, sharex=True, figsize=(10, 8))

# Graphique pour la consommation CPU
ax1.plot(df['Time(s)'], df['CPU(%)'], color='blue', label='CPU (%)')
ax1.set_ylabel('CPU (%)')
ax1.legend()

# Graphique pour la consommation RAM
ax2.plot(df['Time(s)'], df['RAM(%)'], color='green', label='RAM (%)')
ax2.set_ylabel('RAM (%)')
ax2.set_xlabel('Time (s)')
ax2.legend()

# Ajouter des barres verticales pour indiquer les périodes de logging
for start_idx in start_logging_indices:
    ax1.axvline(x=df.at[start_idx, 'Time(s)'], color='red', linestyle='--', linewidth=1)
    ax2.axvline(x=df.at[start_idx, 'Time(s)'], color='red', linestyle='--', linewidth=1)

for end_idx in end_logging_indices:
    ax1.axvline(x=df.at[end_idx, 'Time(s)'], color='red', linestyle='--', linewidth=1)
    ax2.axvline(x=df.at[end_idx, 'Time(s)'], color='red', linestyle='--', linewidth=1)

# Sauvegarder les graphiques dans un fichier
output_file_path = 'client_graph_CoAP_chacha20.png'
plt.tight_layout()
plt.savefig(output_file_path)

# Afficher un message indiquant que le fichier a été sauvegardé
print(f"Les graphiques ont été sauvegardés dans {output_file_path}")
