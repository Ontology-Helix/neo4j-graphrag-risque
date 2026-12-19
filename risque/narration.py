"""CELUI QUI RACONTE. Le modèle ne calcule rien : il reçoit les faits gelés et les met en mots pour un persona.
Deux gardes en code, pas seulement dans la consigne :
  1. pas de fait  -> refus de conclure, sans appel au modèle ;
  2. un nombre du texte absent des faits -> texte rejeté (le modèle a calculé ou inventé)."""
from __future__ import annotations
import json, os, re, urllib.request
from .faits import FaitQualifie

REFUS = "PREUVE INSUFFISANTE : aucun fait qualifié ne permet de conclure sur cette question."

PERSONAS = {
    "direction": ("Tu rédiges pour la Direction Générale. Synthèse exécutive en 5 lignes au plus : risque principal, "
                  "décision recommandée, effet attendu sur le ROI. Pas de jargon technique."),
    "analyste": ("Tu rédiges pour un Analyste Data. Analyse technique détaillée : méthode de chaque mesure, valeurs, "
                 "limites des données, contrôles à mener ensuite."),
}

CONSIGNE = ("Règles absolues : tu n'utilises QUE les faits fournis ; tu ne fais aucun calcul ; tu cites l'empreinte entre crochets "
            "de chaque fait utilisé ; si les faits ne suffisent pas pour répondre, tu réponds exactement : " + REFUS)


def _nombres(texte: str) -> set[str]:
    return {n.replace(",", ".") for n in re.findall(r"\d+(?:[.,]\d+)?", texte)}


def nombres_non_sources(texte: str, faits: list[FaitQualifie]) -> set[str]:
    autorises = set().union(*(_nombres(f.en_ligne()) for f in faits)) if faits else set()
    return {n for n in _nombres(texte) if n not in autorises}


def _ollama(prompt: str, systeme: str) -> str:
    corps = json.dumps({"model": os.environ.get("OLLAMA_MODELE", "qwen2.5:7b"), "system": systeme, "prompt": prompt,
                        "stream": False, "options": {"temperature": 0}}).encode()
    req = urllib.request.Request(os.environ.get("OLLAMA_URL", "http://localhost:11434") + "/api/generate", corps,
                                 {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.load(r)["response"].strip()


def raconter(question: str, faits: list[FaitQualifie], persona: str, modele=_ollama) -> str:
    if persona not in PERSONAS:
        raise ValueError(f"persona inconnu : {persona}")
    if not faits:
        return REFUS
    texte = modele("Faits qualifiés :\n" + "\n".join(f.en_ligne() for f in faits) + f"\n\nQuestion : {question}",
                   PERSONAS[persona] + "\n" + CONSIGNE)
    if REFUS in texte:
        return REFUS
    hors = nombres_non_sources(texte, faits)
    if hors:
        return f"{REFUS} (texte du modèle rejeté : nombres absents des faits {sorted(hors)})"
    return texte
