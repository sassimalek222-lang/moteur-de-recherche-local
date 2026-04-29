"""
flou.py — Modèles flous : Lukasiewicz et Kraft (min-max)
"""
from indexation.preprocesseur import pretraiter

def _normaliser_poids(indexeur, terme, doc_id):
    """Retourne le poids normalisé d'un terme dans un document."""
    poids = indexeur.tfidf.get(terme, {}).get(doc_id, 0.0)
    valeurs = list(indexeur.tfidf.get(terme, {1: 1}).values())
    max_poids = max(valeurs) if valeurs else 1
    return poids / max_poids if max_poids > 0 else 0.0


class ModeleFlouLukasiewicz:
    nom = "Flou Lukasiewicz"

    def __init__(self, indexeur):
        self.idx = indexeur

    def rechercher(self, requete: str) -> list:
        termes = pretraiter(requete)
        if not termes:
            return []

        resultats = []
        for doc_id in self.idx.documents:
            score = self._score(doc_id, termes)
            if score > 0:
                resultats.append({"doc_id": doc_id, "score": score})

        return sorted(resultats, key=lambda x: x["score"], reverse=True)

    def _score(self, doc_id: int, termes: list) -> float:
        """
        Lukasiewicz ET : max(0, w1 + w2 - 1)
        Lukasiewicz OU : min(1, w1 + w2)
        On calcule la moyenne des OU entre tous les termes.
        """
        if not termes:
            return 0.0
        poids = [_normaliser_poids(self.idx, t, doc_id) for t in termes]
        # Agrégation OU Lukasiewicz itérée
        score = poids[0]
        for w in poids[1:]:
            score = min(1.0, score + w)
        return round(score / len(termes), 6) if len(termes) > 1 else round(score, 6)


class ModeleFlouKraft:
    nom = "Flou Kraft (min-max)"

    def __init__(self, indexeur):
        self.idx = indexeur

    def rechercher(self, requete: str) -> list:
        termes = pretraiter(requete)
        if not termes:
            return []

        resultats = []
        for doc_id in self.idx.documents:
            score = self._score(doc_id, termes)
            if score > 0:
                resultats.append({"doc_id": doc_id, "score": score})

        return sorted(resultats, key=lambda x: x["score"], reverse=True)

    def _score(self, doc_id: int, termes: list) -> float:
        """
        ET flou : min(w1, w2, ..., wn)
        OU flou : max(w1, w2, ..., wn)
        Score final = moyenne(ET, OU)
        """
        poids = [_normaliser_poids(self.idx, t, doc_id) for t in termes]
        if not any(p > 0 for p in poids):
            return 0.0
        score_et = min(poids)
        score_ou = max(poids)
        return round((score_et + score_ou) / 2.0, 6)
