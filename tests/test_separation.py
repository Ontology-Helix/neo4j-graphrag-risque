"""Épreuves sans Neo4j ni Ollama : le modèle est remplacé par une fonction, la frontière calcul/narration est vérifiée."""
import dataclasses
import pytest
from risque.faits import FaitQualifie
from risque.narration import REFUS, raconter

F = [FaitQualifie("F1", "pagerank", 0.4123, "gds.pageRank.stream dampingFactor=0.85", "jeu_fictif_v1", "2026-12-19T22:00:00+00:00")]


def test_sans_fait_refus_sans_appel_au_modele():
    appels = []
    assert raconter("Quel risque ?", [], "direction", modele=lambda p, s: appels.append(p) or "x") == REFUS
    assert appels == []


def test_nombre_invente_rejete():
    r = raconter("Quel risque ?", F, "direction", modele=lambda p, s: "F1 pèse 0.4123, soit 37 % du risque.")
    assert r.startswith(REFUS) and "37" in r


def test_texte_fidele_accepte():
    t = f"Le fournisseur F1 concentre le risque (PageRank 0.4123) [{F[0].empreinte}]."
    assert raconter("Quel risque ?", F, "analyste", modele=lambda p, s: t) == t


def test_personas_distincts_et_faits_transmis():
    vus = {}
    for p in ("direction", "analyste"):
        raconter("Q", F, p, modele=lambda pr, s, p=p: vus.setdefault(p, (pr, s)) and "ok")
    assert vus["direction"][1] != vus["analyste"][1]
    assert all(F[0].empreinte in pr for pr, _ in vus.values())


def test_fait_gele_et_empreinte_stable():
    with pytest.raises(dataclasses.FrozenInstanceError):
        F[0].valeur = 1.0
    assert F[0].empreinte == FaitQualifie(*dataclasses.astuple(F[0])).empreinte
