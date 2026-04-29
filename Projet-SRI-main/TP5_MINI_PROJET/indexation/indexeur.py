"""
indexeur.py — Construction de l'index inversé et calcul TF-IDF
"""
import os
import math
import json
import glob
from collections import defaultdict

from indexation.extracteur import extraire_texte
from indexation.preprocesseur import pretraiter, stemmer_tokens, tokeniser

TYPES_SUPPORTES = (".pdf", ".txt", ".html", ".htm", ".docx")

class IndexeurTFIDF:
    def __init__(self):
        self.documents = {}        # {doc_id: {chemin, nom, type, texte_brut, tokens}}
        self.index_inverse = defaultdict(dict)  # {terme: {doc_id: tf}}
        self.tfidf = defaultdict(dict)          # {terme: {doc_id: tfidf}}
        self.idf = {}                           # {terme: idf}
        self.nb_docs = 0

    def indexer_dossier(self, dossier: str, avec_stemming: bool = True):
        """Indexe tous les documents d'un dossier (récursif)."""
        fichiers = []
        for ext in TYPES_SUPPORTES:
            fichiers += glob.glob(os.path.join(dossier, "**", f"*{ext}"), recursive=True)

        print(f"[Indexeur] {len(fichiers)} fichiers trouvés dans '{dossier}'")

        for chemin in fichiers:
            self._indexer_document(chemin, avec_stemming)

        self._calculer_tfidf()
        print(f"[Indexeur] Index construit : {self.nb_docs} docs, {len(self.idf)} termes uniques")

    def _indexer_document(self, chemin: str, avec_stemming: bool = True):
        doc_id = self.nb_docs
        nom = os.path.basename(chemin)
        ext = os.path.splitext(chemin)[1].lower().replace(".", "").upper()

        texte_brut = extraire_texte(chemin)
        if not texte_brut.strip():
            print(f"  [!] Document vide ou illisible : {nom}")
            return

        tokens = pretraiter(texte_brut, avec_stemming)
        if not tokens:
            return

        # TF brut : fréquence de chaque terme
        freq = defaultdict(int)
        for t in tokens:
            freq[t] += 1

        # TF normalisé : fréquence / max_fréquence
        max_freq = max(freq.values()) if freq else 1
        tf = {t: f / max_freq for t, f in freq.items()}

        self.documents[doc_id] = {
            "chemin": chemin,
            "nom": nom,
            "type": ext,
            "texte_brut": texte_brut,
            "tokens": tokens,
            "tf": tf,
            "nb_tokens": len(tokens),
        }

        for terme, poids in tf.items():
            self.index_inverse[terme][doc_id] = poids

        self.nb_docs += 1

    def _calculer_tfidf(self):
        """Calcule IDF puis TF-IDF pour tous les termes."""
        N = self.nb_docs
        if N == 0:
            return

        for terme, docs in self.index_inverse.items():
            df = len(docs)
            idf = math.log((N + 1) / (df + 1)) + 1  # lissage
            self.idf[terme] = idf
            for doc_id, tf in docs.items():
                self.tfidf[terme][doc_id] = tf * idf

    def get_vecteur_document(self, doc_id: int) -> dict:
        """Retourne le vecteur TF-IDF d'un document."""
        vecteur = {}
        for terme, docs in self.tfidf.items():
            if doc_id in docs:
                vecteur[terme] = docs[doc_id]
        return vecteur

    def get_vecteur_requete(self, termes: list) -> dict:
        """Construit le vecteur TF-IDF d'une requête."""
        freq = defaultdict(int)
        for t in termes:
            freq[t] += 1
        max_freq = max(freq.values()) if freq else 1
        vecteur = {}
        for terme, f in freq.items():
            tf = f / max_freq
            idf = self.idf.get(terme, math.log((self.nb_docs + 1) / 1) + 1)
            vecteur[terme] = tf * idf
        return vecteur

    def termes_presents(self, doc_id: int, termes: list) -> bool:
        """Vérifie si tous les termes sont dans le document."""
        for t in termes:
            if doc_id not in self.index_inverse.get(t, {}):
                return False
        return True

    def docs_avec_terme(self, terme: str) -> set:
        return set(self.index_inverse.get(terme, {}).keys())

    def sauvegarder(self, chemin_index: str):
        """Sauvegarde l'index en JSON."""
        data = {
            "nb_docs": self.nb_docs,
            "idf": self.idf,
            "documents": {
                str(k): {
                    "chemin": v["chemin"],
                    "nom": v["nom"],
                    "type": v["type"],
                    "nb_tokens": v["nb_tokens"],
                    "tf": v["tf"],
                }
                for k, v in self.documents.items()
            },
            "tfidf": {t: {str(d): s for d, s in docs.items()} for t, docs in self.tfidf.items()},
            "index_inverse": {t: {str(d): s for d, s in docs.items()} for t, docs in self.index_inverse.items()},
        }
        with open(chemin_index, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"[Indexeur] Index sauvegardé : {chemin_index}")

    def charger(self, chemin_index: str):
        """Charge un index depuis un fichier JSON."""
        with open(chemin_index, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.nb_docs = data["nb_docs"]
        self.idf = data["idf"]
        # Recharger les textes bruts
        for k, v in data["documents"].items():
            doc_id = int(k)
            texte_brut = extraire_texte(v["chemin"]) if os.path.exists(v["chemin"]) else ""
            tokens = pretraiter(texte_brut) if texte_brut else []
            self.documents[doc_id] = {**v, "texte_brut": texte_brut, "tokens": tokens}
        self.tfidf = {t: {int(d): s for d, s in docs.items()} for t, docs in data["tfidf"].items()}
        self.index_inverse = defaultdict(dict)
        for t, docs in data["index_inverse"].items():
            self.index_inverse[t] = {int(d): s for d, s in docs.items()}
        print(f"[Indexeur] Index chargé : {self.nb_docs} docs, {len(self.idf)} termes")
