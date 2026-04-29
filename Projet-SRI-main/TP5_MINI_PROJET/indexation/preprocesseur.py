"""
preprocesseur.py — Tokenisation, stopwords, stemming
"""
import re
import string

# Stopwords français intégrés (fallback si nltk absent)
STOPWORDS_FR = {
    "le","la","les","un","une","des","du","de","d","l","en","et","est","à",
    "au","aux","ce","se","sa","si","son","ses","sur","sous","dans","par",
    "pour","avec","que","qui","quoi","dont","où","ou","ni","ne","pas","plus",
    "mais","donc","or","or","y","il","elle","ils","elles","je","tu","nous",
    "vous","on","me","te","lui","leur","leurs","mon","ma","mes","ton","ta",
    "tes","notre","votre","nos","vos","avoir","être","fait","faire","peut",
    "comme","tout","tous","cette","cet","ces","aussi","même","entre","après",
    "avant","très","plus","bien","ainsi","alors","car","sans","lors","tant",
    "peu","dès","lors","dont","cela","celui","ceux","celles","celle","quel",
    "quelle","quels","quelles","a","an","are","as","at","be","been","by",
    "for","from","has","have","he","her","his","in","is","it","its","of",
    "on","or","s","she","that","the","their","they","this","to","was","we",
    "were","what","which","who","will","with","you","your","i","my","about",
    "an","any","but","can","do","had","him","how","if","into","just","know",
    "like","make","me","more","not","now","our","out","so","some","than",
    "them","then","there","these","time","two","up","use","way","when",
    "where","while","who","whose","why","would","your"
}

def _charger_stopwords():
    try:
        import nltk
        try:
            from nltk.corpus import stopwords
            sw = set(stopwords.words("french")) | set(stopwords.words("english"))
            return sw | STOPWORDS_FR
        except LookupError:
            nltk.download("stopwords", quiet=True)
            from nltk.corpus import stopwords
            return set(stopwords.words("french")) | set(stopwords.words("english")) | STOPWORDS_FR
    except Exception:
        return STOPWORDS_FR

STOPWORDS = _charger_stopwords()

def _charger_stemmer():
    try:
        import nltk
        try:
            from nltk.stem.snowball import FrenchStemmer
            return FrenchStemmer()
        except Exception:
            nltk.download("punkt", quiet=True)
            from nltk.stem.snowball import FrenchStemmer
            return FrenchStemmer()
    except Exception:
        return None

STEMMER = _charger_stemmer()

def tokeniser(texte: str) -> list:
    """Nettoie et tokenise le texte."""
    texte = texte.lower()
    texte = re.sub(r"[^\w\s]", " ", texte)
    texte = re.sub(r"\d+", " ", texte)
    tokens = texte.split()
    tokens = [t for t in tokens if len(t) > 2 and t not in STOPWORDS]
    return tokens

def stemmer_tokens(tokens: list) -> list:
    """Applique le stemming si disponible."""
    if STEMMER:
        return [STEMMER.stem(t) for t in tokens]
    return tokens

def pretraiter(texte: str, avec_stemming: bool = True) -> list:
    """Pipeline complet : tokenisation + stopwords + stemming."""
    tokens = tokeniser(texte)
    if avec_stemming:
        tokens = stemmer_tokens(tokens)
    return tokens

def pretraiter_requete(requete: str, avec_stemming: bool = True) -> list:
    """Prétraite une requête utilisateur (sans opérateurs booléens)."""
    # On retire les opérateurs booléens pour le prétraitement
    requete_nettoyee = re.sub(r"\b(ET|OU|NON|AND|OR|NOT)\b", " ", requete, flags=re.IGNORECASE)
    return pretraiter(requete_nettoyee, avec_stemming)
