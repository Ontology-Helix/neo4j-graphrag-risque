"""CELUI QUI CALCULE. Cypher et GDS seuls : aucun modèle de langage ici. Émet des nœuds :FaitQualifie dans le graphe."""
from __future__ import annotations
import datetime as dt
import os
from .faits import FaitQualifie

PROJECTION = "risque_dependances"


def _maintenant() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def calculer(source: str = "jeu_fictif_v1") -> list[FaitQualifie]:
    from graphdatascience import GraphDataScience
    gds = GraphDataScience(os.environ.get("NEO4J_URI", "neo4j://localhost:7687"),
                           auth=(os.environ.get("NEO4J_USERNAME", "neo4j"), os.environ["NEO4J_PASSWORD"]))
    if gds.graph.exists(PROJECTION)["exists"]:
        gds.graph.drop(PROJECTION)
    g, _ = gds.graph.project(PROJECTION, "Entite", {"DEPEND_DE": {"orientation": "NATURAL"}})
    h = _maintenant()
    faits = []
    ident = dict(gds.run_cypher("MATCH (n:Entite) RETURN id(n) AS nid, n.id AS id").values.tolist())
    for _, ligne in gds.pageRank.stream(g, dampingFactor=0.85).iterrows():
        faits.append(FaitQualifie(ident[ligne["nodeId"]], "pagerank", round(float(ligne["score"]), 4),
                                  "gds.pageRank.stream dampingFactor=0.85", source, h))
    # Chemin critique : la plus longue chaîne de dépendances depuis chaque produit
    chemins = gds.run_cypher("MATCH p=(a:Entite)-[:DEPEND_DE*]->(z:Entite) WHERE a.id STARTS WITH 'P' AND NOT (z)-[:DEPEND_DE]->() "
                             "WITH a, p ORDER BY length(p) DESC WITH a, collect(p)[0] AS p "
                             "RETURN a.id AS sujet, [n IN nodes(p) | n.id] AS chemin")
    for _, l in chemins.iterrows():
        faits.append(FaitQualifie(l["sujet"], "chemin_critique", " > ".join(l["chemin"]),
                                  "Cypher : plus longue chaîne DEPEND_DE jusqu'à une feuille", source, h))
    g.drop()
    gds.run_cypher("UNWIND $f AS f MERGE (q:FaitQualifie {empreinte: f.empreinte}) SET q += f",
                   {"f": [dict(f.__dict__, empreinte=f.empreinte) for f in faits]})
    return faits
