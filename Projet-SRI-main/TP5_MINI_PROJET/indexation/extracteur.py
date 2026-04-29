"""
extracteur.py — Extraction de texte brut depuis PDF, TXT, HTML, DOCX
"""
import os
import re

def extraire_texte(chemin: str) -> str:
    ext = os.path.splitext(chemin)[1].lower()
    try:
        if ext == ".pdf":
            return _extraire_pdf(chemin)
        elif ext == ".txt":
            return _extraire_txt(chemin)
        elif ext in (".html", ".htm"):
            return _extraire_html(chemin)
        elif ext == ".docx":
            return _extraire_docx(chemin)
        else:
            return ""
    except Exception as e:
        print(f"[Extracteur] Erreur sur {chemin}: {e}")
        return ""

def _extraire_pdf(chemin: str) -> str:
    try:
        import PyPDF2
        texte = []
        with open(chemin, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                t = page.extract_text()
                if t:
                    texte.append(t)
        return "\n".join(texte)
    except ImportError:
        pass
    try:
        from pdfminer.high_level import extract_text
        return extract_text(chemin)
    except ImportError:
        return ""

def _extraire_txt(chemin: str) -> str:
    for enc in ("utf-8", "latin-1", "cp1252"):
        try:
            with open(chemin, "r", encoding=enc) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    return ""

def _extraire_html(chemin: str) -> str:
    with open(chemin, "r", encoding="utf-8", errors="ignore") as f:
        contenu = f.read()
    # Suppression des balises
    texte = re.sub(r"<script[^>]*>.*?</script>", " ", contenu, flags=re.DOTALL | re.IGNORECASE)
    texte = re.sub(r"<style[^>]*>.*?</style>", " ", texte, flags=re.DOTALL | re.IGNORECASE)
    texte = re.sub(r"<[^>]+>", " ", texte)
    texte = re.sub(r"&nbsp;", " ", texte)
    texte = re.sub(r"&[a-z]+;", " ", texte)
    texte = re.sub(r"\s+", " ", texte)
    return texte.strip()

def _extraire_docx(chemin: str) -> str:
    try:
        from docx import Document
        doc = Document(chemin)
        return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
    except ImportError:
        return ""

def extraire_extrait(texte: str, termes: list, nb_lignes: int = 2) -> str:
    """Retourne 2 phrases contenant les termes de la requête."""
    phrases = re.split(r"(?<=[.!?])\s+", texte)
    termes_lower = [t.lower() for t in termes]
    resultats = []
    for phrase in phrases:
        if any(t in phrase.lower() for t in termes_lower):
            resultats.append(phrase.strip())
        if len(resultats) >= nb_lignes:
            break
    if not resultats:
        mots = texte.split()
        resultats = [" ".join(mots[:30]) + "..."]
    return " … ".join(resultats[:nb_lignes])
