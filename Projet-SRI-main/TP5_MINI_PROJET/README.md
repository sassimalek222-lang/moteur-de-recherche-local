# TP5 — Mini-projet SRI
## Système Complet de Recherche d'Information

**Département Informatique — Avril 2026**

---

## Structure du projet

```
TP5_MINI_PROJET/
├── main.py                     # Point d'entrée principal
├── index_cache.json            # Cache de l'index (généré automatiquement)
├── README.md
│
├── indexation/
│   ├── extracteur.py           # Extraction texte : PDF, TXT, HTML, DOCX
│   ├── preprocesseur.py        # Tokenisation, stopwords, stemming
│   └── indexeur.py             # Construction index inversé + TF-IDF
│
├── modeles/
│   ├── booleen_classique.py    # Modèle booléen (ET, OU, NON)
│   ├── booleen_etendu.py       # Booléen étendu p-norm (p=2)
│   ├── flou.py                 # Flou Lukasiewicz + Kraft (min-max)
│   └── vectoriel.py            # Cosinus, Dice, Jaccard, Overlap, Euclidienne, Produit Scalaire
│
├── interface/
│   └── app.py                  # Interface web Flask
│
└── collections/
    ├── pdf/                    # 15 documents PDF
    ├── txt/                    # 15 documents TXT
    ├── html/                   # 10 documents HTML
    └── docx/                   # 10 documents DOCX
```

---

## Prérequis

```bash
pip install flask PyPDF2 python-docx nltk reportlab
```

Téléchargement des ressources NLTK (fait automatiquement au premier lancement) :
```python
import nltk
nltk.download('stopwords')
nltk.download('punkt')
```

---

## Lancement

### Interface Web (recommandée)
```bash
python main.py
```
Puis ouvrez http://localhost:5000 dans votre navigateur.

### Port personnalisé
```bash
python main.py --port 8080
```

### Forcer la réindexation
```bash
python main.py --index
```

### Mode ligne de commande
```bash
python main.py --cli
```

---

## Utilisation de l'interface web

1. **Saisir une requête** dans la barre de recherche
2. **Choisir un modèle** parmi les 10 disponibles
3. **Lancer la recherche** (bouton ou Entrée)
4. **Consulter les résultats** triés par score décroissant
5. **Cliquer sur un résultat** pour voir le contenu complet du document

### Syntaxe Booléen Classique
```
python ET données
intelligence OU apprentissage
NON java
machine ET (learning OU deep)
```

---

## Modèles de recherche

### Booléen Classique
Utilise les opérateurs logiques **ET**, **OU**, **NON** (insensible à la casse).
Retourne un score binaire (0 ou 1).

### Booléen Étendu (p-norm, p=2)
Extension du modèle booléen qui retourne des scores continus entre 0 et 1.
La formule OU p-norm : `sim = (Σ wᵢᵖ / n)^(1/p)`

### Flou Lukasiewicz
Agrégation OU : `min(1, w₁ + w₂ + ... + wₙ)`
Retourne un score graduel basé sur la somme des poids.

### Flou Kraft (min-max)
- ET flou : `min(w₁, ..., wₙ)`
- OU flou : `max(w₁, ..., wₙ)`
- Score final : moyenne des deux

### Vectoriel — Cosinus
`sim(q,d) = (q·d) / (||q|| × ||d||)`
Mesure l'angle entre les vecteurs TF-IDF.

### Vectoriel — Dice
`sim = 2(q·d) / (||q||² + ||d||²)`

### Vectoriel — Jaccard
`sim = (q·d) / (||q||² + ||d||² - q·d)`

### Vectoriel — Overlap
`sim = (q·d) / min(||q||², ||d||²)`

### Vectoriel — Euclidienne
`sim = 1 / (1 + ||q - d||)`
Convertit la distance en similarité.

### Vectoriel — Produit Scalaire
`sim = (q·d) / (|q| × max(q))`
Mesure brute de co-occurrence pondérée.

---

## Pipeline d'indexation

1. **Extraction** : lecture du texte brut selon le type de fichier
2. **Tokenisation** : découpage en mots, suppression ponctuation et chiffres
3. **Stopwords** : suppression des mots vides (FR + EN)
4. **Stemming** : réduction à la racine (Snowball French Stemmer)
5. **TF normalisé** : `tf(t,d) = freq(t,d) / max_freq(d)`
6. **IDF lissé** : `idf(t) = log((N+1)/(df+1)) + 1`
7. **TF-IDF** : `tfidf(t,d) = tf(t,d) × idf(t)`

---

## Analyse comparative des modèles

| Modèle | Précision | Rappel | Vitesse | Pertinence scores |
|--------|-----------|--------|---------|-------------------|
| Cosinus | ★★★★★ | ★★★★☆ | ★★★★☆ | Graduelle |
| Booléen Classique | ★★★☆☆ | ★★★★★ | ★★★★★ | Binaire |
| Booléen Étendu | ★★★★☆ | ★★★★☆ | ★★★★☆ | Graduelle |
| Lukasiewicz | ★★★☆☆ | ★★★★★ | ★★★★★ | Graduelle |
| Kraft (min-max) | ★★★★☆ | ★★★☆☆ | ★★★★★ | Graduelle |
| Dice | ★★★★☆ | ★★★★☆ | ★★★★☆ | Graduelle |
| Jaccard | ★★★★☆ | ★★★☆☆ | ★★★★☆ | Graduelle |
| Overlap | ★★★☆☆ | ★★★★★ | ★★★★☆ | Graduelle |
| Euclidienne | ★★★☆☆ | ★★★☆☆ | ★★★☆☆ | Graduelle |
| Produit Scalaire | ★★★☆☆ | ★★★★☆ | ★★★★★ | Non normalisée |

**Recommandation** : Le modèle Cosinus est le plus équilibré pour une recherche générale.
Le Booléen Classique est préférable pour des requêtes précises avec opérateurs.

---

## Collection de documents

50 documents répartis en 4 types sur les thèmes de l'informatique :
- Intelligence Artificielle, Machine Learning, Deep Learning
- NLP, Vision par ordinateur, Data Science
- Bases de données, Réseaux, Sécurité
- Cloud, DevOps, Blockchain, IoT
- Algorithmique, Cryptographie, Mathématiques
