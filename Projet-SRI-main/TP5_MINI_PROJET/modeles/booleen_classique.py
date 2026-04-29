"""
booleen_classique.py — Modèle booléen classique (ET, OU, NON)
Supporte les expressions : terme1 ET terme2, terme1 OU terme2, NON terme
"""
import re
from indexation.preprocesseur import pretraiter, stemmer_tokens, tokeniser

class ModeleBooleenClassique:
    nom = "Booléen Classique"

    def __init__(self, indexeur):
        self.idx = indexeur

    def rechercher(self, requete: str) -> list:
        """
        Analyse la requête booléenne et retourne les doc_ids pertinents
        avec un score binaire (0 ou 1).
        Syntaxe : terme1 ET terme2 OU NON terme3
        """
        # Tokeniser en préservant les opérateurs
        tokens_req = re.split(r"\s+", requete.strip())
        ensemble = self._evaluer(tokens_req)

        resultats = []
        for doc_id in ensemble:
            resultats.append({
                "doc_id": doc_id,
                "score": 1.0,
            })
        return sorted(resultats, key=lambda x: x["score"], reverse=True)

    def _evaluer(self, tokens: list) -> set:
        """Évalue l'expression booléenne."""
        i = 0
        resultat = None
        operateur = "OU"  # par défaut

        while i < len(tokens):
            tok = tokens[i].upper()

            if tok in ("ET", "AND"):
                operateur = "ET"
                i += 1
                continue
            elif tok in ("OU", "OR"):
                operateur = "OU"
                i += 1
                continue
            elif tok in ("NON", "NOT"):
                i += 1
                if i < len(tokens):
                    terme = self._stemmer(tokens[i])
                    ensemble = self._tous_docs() - self.idx.docs_avec_terme(terme)
                    resultat = self._combiner(resultat, ensemble, operateur)
                i += 1
                continue
            else:
                terme = self._stemmer(tok.lower())
                ensemble = self.idx.docs_avec_terme(terme)
                resultat = self._combiner(resultat, ensemble, operateur)
                i += 1

        return resultat if resultat is not None else set()

    def _combiner(self, actuel, nouveau, operateur):
        if actuel is None:
            return set(nouveau)
        if operateur == "ET":
            return actuel & set(nouveau)
        else:  # OU
            return actuel | set(nouveau)

    def _tous_docs(self) -> set:
        return set(self.idx.documents.keys())

    def _stemmer(self, terme: str) -> str:
        tokens = pretraiter(terme, avec_stemming=True)
        return tokens[0] if tokens else terme
