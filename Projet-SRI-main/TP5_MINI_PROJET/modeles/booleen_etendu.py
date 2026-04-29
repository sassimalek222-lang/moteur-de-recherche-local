"""
booleen_etendu.py — Modèle booléen étendu (p-norm, p=2)
"""
import math
from indexation.preprocesseur import pretraiter

class ModeleBooleenEtendu:
    nom = "Booléen Étendu"

    def __init__(self, indexeur, p: float = 2.0):
        self.idx = indexeur
        self.p = p

    def rechercher(self, requete: str) -> list:
        termes = pretraiter(requete)
        if not termes:
            return []

        resultats = []
        for doc_id, doc in self.idx.documents.items():
            score = self._score_pnorm(doc_id, termes)
            if score > 0:
                resultats.append({"doc_id": doc_id, "score": score})

        return sorted(resultats, key=lambda x: x["score"], reverse=True)

    def _score_pnorm(self, doc_id: int, termes: list) -> float:
        """
        Score p-norm ET : sim = 1 - (Σ(1 - wi)^p / n)^(1/p)
        Score p-norm OU : sim = (Σ wi^p / n)^(1/p)
        On utilise la version OU ici.
        """
        n = len(termes)
        if n == 0:
            return 0.0

        somme = 0.0
        for terme in termes:
            poids = self.idx.tfidf.get(terme, {}).get(doc_id, 0.0)
            # Normalisation entre 0 et 1
            max_poids = max(self.idx.tfidf.get(terme, {1: 1}).values(), default=1)
            wi = poids / max_poids if max_poids > 0 else 0
            somme += wi ** self.p

        score = (somme / n) ** (1.0 / self.p)
        return round(score, 6)
