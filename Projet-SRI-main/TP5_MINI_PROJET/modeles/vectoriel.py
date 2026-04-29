"""
vectoriel.py — Modèle vectoriel avec plusieurs mesures de similarité :
Cosine, Dice, Jaccard, Overlap, Euclidienne, Produit scalaire
"""
import math
from indexation.preprocesseur import pretraiter

def _vecteur_doc(indexeur, doc_id):
    vecteur = {}
    for terme, docs in indexeur.tfidf.items():
        if doc_id in docs:
            vecteur[terme] = docs[doc_id]
    return vecteur

def _norme(vecteur: dict) -> float:
    return math.sqrt(sum(v ** 2 for v in vecteur.values()))

def _produit_scalaire(v1: dict, v2: dict) -> float:
    termes = set(v1.keys()) & set(v2.keys())
    return sum(v1[t] * v2[t] for t in termes)


class ModeleVectoriel:
    MESURES = ["cosinus", "dice", "jaccard", "overlap", "euclidienne", "produit_scalaire"]

    def __init__(self, indexeur, mesure: str = "cosinus"):
        self.idx = indexeur
        self.mesure = mesure.lower()

    @property
    def nom(self):
        noms = {
            "cosinus": "Cosinus",
            "dice": "Dice",
            "jaccard": "Jaccard",
            "overlap": "Overlap",
            "euclidienne": "Euclidienne",
            "produit_scalaire": "Produit Scalaire",
        }
        return f"Vectoriel ({noms.get(self.mesure, self.mesure)})"

    def rechercher(self, requete: str) -> list:
        termes = pretraiter(requete)
        if not termes:
            return []

        vq = self.idx.get_vecteur_requete(termes)
        if not vq:
            return []

        resultats = []
        for doc_id in self.idx.documents:
            vd = _vecteur_doc(self.idx, doc_id)
            score = self._calculer_score(vq, vd)
            if score > 0:
                resultats.append({"doc_id": doc_id, "score": score})

        return sorted(resultats, key=lambda x: x["score"], reverse=True)

    def _calculer_score(self, vq: dict, vd: dict) -> float:
        m = self.mesure
        if m == "cosinus":
            return self._cosinus(vq, vd)
        elif m == "dice":
            return self._dice(vq, vd)
        elif m == "jaccard":
            return self._jaccard(vq, vd)
        elif m == "overlap":
            return self._overlap(vq, vd)
        elif m == "euclidienne":
            return self._euclidienne(vq, vd)
        elif m == "produit_scalaire":
            return self._produit_scalaire_norm(vq, vd)
        return 0.0

    def _cosinus(self, vq, vd):
        num = _produit_scalaire(vq, vd)
        denom = _norme(vq) * _norme(vd)
        return round(num / denom, 6) if denom > 0 else 0.0

    def _dice(self, vq, vd):
        num = 2 * _produit_scalaire(vq, vd)
        denom = sum(v ** 2 for v in vq.values()) + sum(v ** 2 for v in vd.values())
        return round(num / denom, 6) if denom > 0 else 0.0

    def _jaccard(self, vq, vd):
        num = _produit_scalaire(vq, vd)
        denom = (sum(v ** 2 for v in vq.values()) +
                 sum(v ** 2 for v in vd.values()) - num)
        return round(num / denom, 6) if denom > 0 else 0.0

    def _overlap(self, vq, vd):
        num = _produit_scalaire(vq, vd)
        denom = min(sum(v ** 2 for v in vq.values()),
                    sum(v ** 2 for v in vd.values()))
        return round(num / denom, 6) if denom > 0 else 0.0

    def _euclidienne(self, vq, vd):
        tous_termes = set(vq.keys()) | set(vd.keys())
        dist = math.sqrt(sum((vq.get(t, 0) - vd.get(t, 0)) ** 2 for t in tous_termes))
        # Convertir distance en similarité
        return round(1.0 / (1.0 + dist), 6)

    def _produit_scalaire_norm(self, vq, vd):
        ps = _produit_scalaire(vq, vd)
        # Normalisation par la taille du vocabulaire de la requête
        return round(ps / (len(vq) * max(vq.values(), default=1)), 6) if vq else 0.0
