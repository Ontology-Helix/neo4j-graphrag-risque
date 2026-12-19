"""Le fait qualifié : seule matière que la narration a le droit de lire. Gelé (immuable), horodaté, sourcé, empreinte vérifiable."""
from __future__ import annotations
import hashlib, json
from dataclasses import dataclass, asdict


@dataclass(frozen=True)
class FaitQualifie:
    sujet: str          # identifiant de l'entité (ex. 'F1')
    mesure: str         # 'pagerank', 'chemin_critique', ...
    valeur: float | str
    methode: str        # requête ou algorithme qui a produit la valeur
    source: str         # graphe et version des données
    horodatage: str     # ISO 8601, UTC

    @property
    def empreinte(self) -> str:
        return hashlib.sha256(json.dumps(asdict(self), sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]

    def en_ligne(self) -> str:
        return f"[{self.empreinte}] {self.sujet} · {self.mesure} = {self.valeur} (méthode : {self.methode} ; source : {self.source} ; {self.horodatage})"
