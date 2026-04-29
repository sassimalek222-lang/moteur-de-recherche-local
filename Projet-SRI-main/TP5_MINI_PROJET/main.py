"""
main.py — Point d'entrée principal du SRI
Usage:
    python main.py                  # Lance l'interface web
    python main.py --index          # Réindexe les documents
    python main.py --cli            # Mode ligne de commande
    python main.py --port 8080      # Port personnalisé
"""
import os
import sys
import argparse
import time

# Ajoute le répertoire racine au path Python
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from indexation.indexeur import IndexeurTFIDF
from indexation.extracteur import extraire_extrait
from indexation.preprocesseur import pretraiter
from modeles import get_modele, MODELES_DISPONIBLES


def construire_index(forcer=False):
    """Construit ou charge l'index depuis le cache."""
    indexeur = IndexeurTFIDF()
    dossier = os.path.join(ROOT, "collections")
    chemin_index = os.path.join(ROOT, "index_cache.json")

    if os.path.exists(chemin_index) and not forcer:
        print("[Index] Chargement depuis le cache...")
        indexeur.charger(chemin_index)
    else:
        print(f"[Index] Indexation depuis '{dossier}'...")
        t0 = time.time()
        indexeur.indexer_dossier(dossier)
        indexeur.sauvegarder(chemin_index)
        print(f"[Index] Terminé en {time.time()-t0:.2f}s")

    return indexeur


def mode_cli(indexeur):
    """Interface en ligne de commande interactive."""
    print("\n" + "="*60)
    print("  SRI — Système de Recherche d'Information")
    print("  Mode CLI — tapez 'quitter' pour sortir")
    print("="*60)

    modeles_map = {str(i+1): m for i, m in enumerate(MODELES_DISPONIBLES)}
    print("\nModèles disponibles :")
    for k, v in modeles_map.items():
        print(f"  {k}. {v}")

    while True:
        print()
        requete = input("Requête > ").strip()
        if requete.lower() in ("quitter", "exit", "q"):
            break
        if not requete:
            continue

        choix = input(f"Modèle [1-{len(MODELES_DISPONIBLES)}, défaut=1] > ").strip() or "1"
        nom_modele = modeles_map.get(choix, "cosinus")

        t0 = time.time()
        modele = get_modele(nom_modele, indexeur)
        resultats = modele.rechercher(requete)
        duree = time.time() - t0

        termes = pretraiter(requete)
        print(f"\n[{modele.nom}] {len(resultats)} résultats ({duree:.3f}s)\n")

        for i, r in enumerate(resultats[:10], 1):
            doc = indexeur.documents.get(r["doc_id"], {})
            extrait = extraire_extrait(doc.get("texte_brut",""), termes, nb_lignes=1)
            print(f"  {i:2}. [{doc.get('type','?'):4}] {doc.get('nom','?')}")
            print(f"      Score: {r['score']:.4f} | {extrait[:100]}...")
            print()


def mode_web(indexeur, port=5000):
    """Lance l'interface web Flask."""
    try:
        from flask import Flask
    except ImportError:
        print("[Erreur] Flask non installé. Lancez: pip install flask")
        sys.exit(1)

    # Injecter l'indexeur dans l'app Flask
    import interface.app as webapp
    webapp.indexeur = indexeur
    webapp._indexe = True

    print(f"\n[SRI] Interface web disponible sur http://localhost:{port}")
    print("[SRI] Appuyez sur Ctrl+C pour arrêter\n")
    webapp.app.run(host="0.0.0.0", port=port, debug=False)


def main():
    parser = argparse.ArgumentParser(description="SRI — Système de Recherche d'Information")
    parser.add_argument("--index", action="store_true", help="Réindexe les documents (ignore le cache)")
    parser.add_argument("--cli", action="store_true", help="Mode ligne de commande")
    parser.add_argument("--port", type=int, default=5000, help="Port du serveur web (défaut: 5000)")
    args = parser.parse_args()

    print("\n" + "━"*50)
    print("  SRI — Système de Recherche d'Information")
    print("  TP5 Mini-projet — Département Informatique")
    print("━"*50 + "\n")

    indexeur = construire_index(forcer=args.index)
    print(f"[Index] {indexeur.nb_docs} documents, {len(indexeur.idf)} termes uniques\n")

    if args.cli:
        mode_cli(indexeur)
    else:
        mode_web(indexeur, port=args.port)


if __name__ == "__main__":
    main()
