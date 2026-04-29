from .booleen_classique import ModeleBooleenClassique
from .booleen_etendu import ModeleBooleenEtendu
from .flou import ModeleFlouLukasiewicz, ModeleFlouKraft
from .vectoriel import ModeleVectoriel

def get_modele(nom: str, indexeur):
    """Factory : retourne le modèle correspondant au nom."""
    nom = nom.lower().replace(" ", "_").replace("é", "e").replace("è", "e")
    if nom in ("booleen_classique", "booleen", "classique"):
        return ModeleBooleenClassique(indexeur)
    elif nom in ("booleen_etendu", "etendu", "p-norm"):
        return ModeleBooleenEtendu(indexeur)
    elif nom in ("lukasiewicz", "flou_lukasiewicz"):
        return ModeleFlouLukasiewicz(indexeur)
    elif nom in ("kraft", "flou_kraft", "min-max"):
        return ModeleFlouKraft(indexeur)
    elif nom in ("cosinus", "cosine"):
        return ModeleVectoriel(indexeur, "cosinus")
    elif nom == "dice":
        return ModeleVectoriel(indexeur, "dice")
    elif nom == "jaccard":
        return ModeleVectoriel(indexeur, "jaccard")
    elif nom == "overlap":
        return ModeleVectoriel(indexeur, "overlap")
    elif nom == "euclidienne":
        return ModeleVectoriel(indexeur, "euclidienne")
    elif nom in ("produit_scalaire", "produit scalaire"):
        return ModeleVectoriel(indexeur, "produit_scalaire")
    else:
        return ModeleVectoriel(indexeur, "cosinus")

MODELES_DISPONIBLES = [
    "cosinus", "booleen_classique", "booleen_etendu",
    "lukasiewicz", "kraft", "dice", "jaccard",
    "overlap", "euclidienne", "produit_scalaire"
]
