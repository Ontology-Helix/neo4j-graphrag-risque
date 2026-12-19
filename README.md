# neo4j-graphrag-risque

Démonstrateur de formation : GraphRAG sur Neo4j pour l'analyse de risque.

- `neo4j-graphrag` pour la recherche augmentée par le graphe.
- `graphdatascience` pour les algorithmes de graphe (centralité, communautés).
- Modèle de langage local via Ollama (`qwen2.5:7b`), sans appel à un service externe.
- Données entièrement inventées pour l'exercice : aucune donnée réelle.

Copier `.env.example` en `.env` et renseigner le mot de passe ; le fichier `.env` n'est jamais versionné.

## Séparation « celui qui calcule » / « celui qui raconte »

| Couche | Fichier | Rôle |
|---|---|---|
| Calcul déterministe | `risque/calcul.py` | Cypher et GDS seuls : PageRank sur les dépendances, chemin critique de chaque produit. Chaque résultat devient un nœud `:FaitQualifie` horodaté, sourcé et identifié par une empreinte. |
| Fait gelé | `risque/faits.py` | `FaitQualifie` est immuable ; son empreinte (SHA-256) change si une seule valeur change. |
| Narration | `risque/narration.py` | Le modèle local (Ollama, `qwen2.5:7b`) ne reçoit que les faits gelés. Deux personas : `direction` (synthèse exécutive, décision, ROI) et `analyste` (méthode, valeurs, limites). |

Deux gardes sont écrites en code, et pas seulement dans la consigne du modèle :

1. Sans fait qualifié, la réponse est un refus de conclure, et le modèle n'est même pas appelé.
2. Si le texte du modèle contient un nombre absent des faits, il est rejeté : le modèle a calculé ou inventé.

Épreuves sans Neo4j ni Ollama : `python -m pytest tests`. Jeu fictif : `cypher/00_jeu_fictif.cypher`.
