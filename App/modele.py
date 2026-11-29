import pandas as pd
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

from data import load_pokemons, STATS

data = load_pokemons()

X_leg=data[STATS]
Y_leg=data["legendary"].astype(int)

#Normaliser les données

scaler=StandardScaler()
scaler.fit(X_leg)
X_leg_scaled=scaler.transform(X_leg)

#Création + entrainement du modèle KNN pondéré avec 3 voisins

model_scaled_3=KNeighborsClassifier(n_neighbors=3, weights="distance")
model_scaled_3.fit(X_leg_scaled,Y_leg)

# Prédire le caractère légendaire d'un Pokémon à partir des statistiques données par l'utilisateur
# Créer une fonction qui reçoit les stats du Poké
def predict_legendary(stats):
    pokemon=pd.DataFrame([stats], columns=STATS)
    # Normaliser les données du Pokémon
    pokemon_scaled=scaler.transform(pokemon)
    prediction = model_scaled_3.predict(pokemon_scaled)
    probabilite = model_scaled_3.predict_proba(pokemon_scaled)
    return prediction[0], probabilite[0][1]
    # pour renvoyer la classe prédite (0 ou 1) et la probabilité d'être légendaire (entre 0 et 1)
# TEST Poké legendaire

# print(predict_legendary({
#     "hp": 106,
#     "attack": 110,
#     "defense": 90,
#     "sp_atk": 154,
#     "sp_def": 90,
#     "speed": 130
# }))

# # TEST Poké non legendaire

# # TEST
# print(predict_legendary({
#     "hp": 35,
#     "attack": 55,
#     "defense": 40,
#     "sp_atk": 50,
#     "sp_def": 50,
#     "speed": 90
# }))

# Groupe Clustering

# Création et entraînement clustering
kmeans = KMeans(n_clusters=4, random_state=42)
kmeans.fit(X_leg_scaled)
labels = kmeans.predict(X_leg_scaled)

def cluster(df):
    """Clustering des données de bases"""
    # Projection sur PCA
    pca = PCA(n_components=2, random_state=42)
    coords = pca.fit_transform(X_leg_scaled)

    dt_cluster = df.copy()
    dt_cluster["cluster"] = labels
    dt_cluster["pc1"] = coords[:,0]
    dt_cluster["pc2"] = coords[:,1]

    # Infos pour le graphique et l'interprétation, rangées dans .attrs
    dt_cluster.attrs["pca_variance"] = pca.explained_variance_ratio_.tolist()
    dt_cluster.attrs["pca_poids"] = {
        stat: (float(p1), float(p2))
        for stat, p1, p2 in zip(STATS, pca.components_[0], pca.components_[1])
    }
    return dt_cluster

def predict_cluster(stats):
    pokemon=pd.DataFrame([stats], columns=STATS)
    # Normaliser les données du Pokémon
    pokemon_scaled=scaler.transform(pokemon)
    return kmeans.predict(pokemon_scaled)[0]