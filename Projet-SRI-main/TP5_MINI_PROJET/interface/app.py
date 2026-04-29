"""
app.py — Interface web Flask pour le SRI
"""
import os
import sys
import json
import time
import subprocess
import webbrowser
import threading

# Ajoute le répertoire racine au path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from flask import Flask, request, jsonify, render_template_string, send_file
except ImportError:
    print("[Erreur] Flask non installé. Installez-le avec: pip install flask")
    sys.exit(1)

from indexation.indexeur import IndexeurTFIDF
from indexation.extracteur import extraire_extrait
from indexation.preprocesseur import pretraiter
from modeles import get_modele, MODELES_DISPONIBLES

app = Flask(__name__)

# Index global
indexeur = IndexeurTFIDF()
_indexe = False

def construire_index():
    global _indexe
    dossier = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "collections")
    chemin_index = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "index_cache.json")
    
    if os.path.exists(chemin_index):
        print("[Index] Chargement depuis le cache...")
        indexeur.charger(chemin_index)
    else:
        print(f"[Index] Indexation en cours depuis '{dossier}'...")
        indexeur.indexer_dossier(dossier)
        indexeur.sauvegarder(chemin_index)
    _indexe = True
    print(f"[Index] Prêt : {indexeur.nb_docs} documents")

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>SRI — Système de Recherche d'Information</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet">
<style>
  :root {
    --bg: #0a0a0f;
    --surface: #12121a;
    --surface2: #1a1a26;
    --border: #2a2a3e;
    --accent: #6c63ff;
    --accent2: #ff6584;
    --accent3: #43e97b;
    --text: #e8e8f0;
    --text2: #9898b0;
    --text3: #5a5a78;
    --pdf: #ff6b6b;
    --txt: #4ecdc4;
    --html: #45b7d1;
    --docx: #96e6a1;
  }
  * { margin:0; padding:0; box-sizing:border-box; }
  body {
    font-family: 'Space Grotesk', sans-serif;
    background: var(--bg);
    color: var(--text);
    min-height: 100vh;
    overflow-x: hidden;
  }
  /* Background grid */
  body::before {
    content:'';
    position:fixed; top:0; left:0; right:0; bottom:0;
    background-image: 
      linear-gradient(rgba(108,99,255,0.03) 1px, transparent 1px),
      linear-gradient(90deg, rgba(108,99,255,0.03) 1px, transparent 1px);
    background-size: 40px 40px;
    pointer-events:none; z-index:0;
  }

  /* Header */
  header {
    position: relative; z-index:10;
    padding: 40px 0 30px;
    text-align: center;
    border-bottom: 1px solid var(--border);
    background: linear-gradient(180deg, rgba(108,99,255,0.08) 0%, transparent 100%);
  }
  .logo {
    font-size: 3.5rem;
    font-weight: 700;
    letter-spacing: -2px;
    background: linear-gradient(135deg, #6c63ff, #ff6584, #43e97b);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1;
  }
  .logo-sub {
    font-size: 0.85rem;
    color: var(--text3);
    letter-spacing: 4px;
    text-transform: uppercase;
    margin-top: 6px;
    font-weight: 400;
  }
  .stats-bar {
    display: flex; justify-content: center; gap: 30px;
    margin-top: 16px;
    font-size: 0.75rem;
    color: var(--text3);
  }
  .stats-bar span { display:flex; align-items:center; gap:6px; }
  .dot { width:6px; height:6px; border-radius:50%; background: var(--accent3); animation: pulse 2s infinite; }
  @keyframes pulse { 0%,100%{opacity:1} 50%{opacity:0.3} }

  /* Main layout */
  .container { max-width: 960px; margin: 0 auto; padding: 0 20px; position:relative; z-index:5; }

  /* Search section */
  .search-section { padding: 36px 0 20px; }
  .search-box {
    display: flex;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    overflow: hidden;
    transition: border-color 0.2s, box-shadow 0.2s;
    box-shadow: 0 4px 24px rgba(0,0,0,0.3);
  }
  .search-box:focus-within {
    border-color: var(--accent);
    box-shadow: 0 0 0 3px rgba(108,99,255,0.15), 0 4px 24px rgba(0,0,0,0.3);
  }
  #query {
    flex: 1; padding: 18px 24px;
    background: transparent; border: none; outline: none;
    color: var(--text); font-family: inherit; font-size: 1.05rem;
  }
  #query::placeholder { color: var(--text3); }
  .btn-search {
    padding: 16px 28px;
    background: var(--accent); border: none; cursor: pointer;
    color: white; font-family: inherit; font-weight: 600;
    font-size: 0.9rem; transition: background 0.2s, transform 0.1s;
    display: flex; align-items: center; gap: 8px;
  }
  .btn-search:hover { background: #7c74ff; }
  .btn-search:active { transform: scale(0.98); }
  .btn-search svg { width:18px; height:18px; }

  /* Models grid */
  .models-section { margin-top: 20px; }
  .models-label {
    font-size: 0.7rem; font-weight: 600; letter-spacing: 3px;
    text-transform: uppercase; color: var(--text3);
    margin-bottom: 12px; display: flex; align-items: center; gap: 8px;
  }
  .models-label::after { content:''; flex:1; height:1px; background:var(--border); }
  .models-grid {
    display: flex; flex-wrap: wrap; gap: 8px;
  }
  .model-btn {
    padding: 8px 16px; border-radius: 8px;
    border: 1px solid var(--border);
    background: var(--surface); color: var(--text2);
    cursor: pointer; font-family: inherit; font-size: 0.82rem;
    transition: all 0.15s; white-space: nowrap;
    display: flex; align-items: center; gap: 6px;
  }
  .model-btn:hover { border-color: var(--accent); color: var(--text); }
  .model-btn.active {
    background: rgba(108,99,255,0.15);
    border-color: var(--accent); color: var(--accent);
    font-weight: 600;
  }
  .model-icon { font-size: 0.9rem; }
  .model-group { display:flex; gap:8px; flex-wrap:wrap; align-items:center; }
  .group-label {
    font-size: 0.65rem; color: var(--text3); letter-spacing:1px;
    text-transform:uppercase; padding: 4px 0;
    width: 100%;
  }

  /* Results */
  .results-section { padding: 20px 0 60px; }
  .results-meta {
    font-size: 0.82rem; color: var(--text3);
    margin-bottom: 16px;
    display: flex; align-items: center; justify-content: space-between;
  }
  .results-meta .model-badge {
    padding: 3px 10px; border-radius: 20px;
    background: rgba(108,99,255,0.15); color: var(--accent);
    font-size: 0.75rem; font-weight: 600;
  }
  .result-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 20px 24px;
    margin-bottom: 12px;
    cursor: pointer;
    transition: border-color 0.2s, transform 0.15s, box-shadow 0.2s;
    position: relative; overflow: hidden;
  }
  .result-card::before {
    content:''; position:absolute; left:0; top:0; bottom:0; width:3px;
    background: var(--accent); opacity:0; transition:opacity 0.2s;
  }
  .result-card:hover {
    border-color: rgba(108,99,255,0.4);
    transform: translateX(4px);
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
  }
  .result-card:hover::before { opacity:1; }
  .result-header { display:flex; align-items:center; gap:10px; margin-bottom:8px; }
  .type-badge {
    font-size: 0.65rem; font-weight: 700; letter-spacing:1px;
    padding: 3px 8px; border-radius: 5px; text-transform: uppercase;
    font-family: 'JetBrains Mono', monospace;
  }
  .type-pdf { background:rgba(255,107,107,0.15); color:var(--pdf); }
  .type-txt { background:rgba(78,205,196,0.15); color:var(--txt); }
  .type-html { background:rgba(69,183,209,0.15); color:var(--html); }
  .type-docx { background:rgba(150,230,161,0.15); color:var(--docx); }
  .result-name { font-size:0.85rem; color:var(--text2); font-family:'JetBrains Mono',monospace; }
  .result-rank { margin-left:auto; font-size:0.75rem; color:var(--text3); }
  .result-title {
    font-size: 1.05rem; font-weight: 600; color: var(--text);
    margin-bottom: 8px; line-height: 1.4;
  }
  .result-extract {
    font-size: 0.85rem; color: var(--text2); line-height: 1.6;
    margin-bottom: 12px;
  }
  .result-extract mark {
    background: rgba(108,99,255,0.25); color: var(--accent);
    border-radius: 3px; padding: 0 2px; font-weight: 600;
  }
  .result-footer { display:flex; align-items:center; gap:12px; }
  .score-bar-wrap { flex:1; height:4px; background:var(--surface2); border-radius:2px; overflow:hidden; }
  .score-bar { height:100%; border-radius:2px; background:linear-gradient(90deg,var(--accent),var(--accent2)); transition:width 0.6s ease; }
  .score-label {
    font-size:0.75rem; font-weight:600; font-family:'JetBrains Mono',monospace;
    color: var(--accent);
  }
  .open-btn {
    font-size:0.72rem; padding:4px 10px; border-radius:6px;
    background:transparent; border:1px solid var(--border);
    color:var(--text3); cursor:pointer; font-family:inherit;
    transition: all 0.15s;
  }
  .open-btn:hover { border-color:var(--accent); color:var(--accent); }

  /* Modal */
  .modal-overlay {
    position:fixed; inset:0; background:rgba(0,0,0,0.7);
    backdrop-filter:blur(6px); z-index:100;
    display:none; align-items:center; justify-content:center; padding:20px;
  }
  .modal-overlay.show { display:flex; }
  .modal {
    background:var(--surface); border:1px solid var(--border);
    border-radius:16px; max-width:720px; width:100%;
    max-height:80vh; overflow:hidden; display:flex; flex-direction:column;
    box-shadow: 0 20px 60px rgba(0,0,0,0.5);
    animation: modalIn 0.25s ease;
  }
  @keyframes modalIn { from{opacity:0;transform:scale(0.95)} to{opacity:1;transform:scale(1)} }
  .modal-header {
    padding: 20px 24px; border-bottom:1px solid var(--border);
    display:flex; align-items:center; gap:12px;
  }
  .modal-header h3 { flex:1; font-size:1rem; }
  .modal-close {
    width:32px; height:32px; border-radius:8px;
    background:var(--surface2); border:none; cursor:pointer;
    color:var(--text2); font-size:1.1rem; display:flex; align-items:center; justify-content:center;
    transition:background 0.15s;
  }
  .modal-close:hover { background:var(--border); }
  .modal-body { padding:24px; overflow-y:auto; flex:1; }
  .modal-meta { display:flex; gap:12px; margin-bottom:16px; flex-wrap:wrap; }
  .modal-meta-item {
    font-size:0.75rem; color:var(--text2);
    display:flex; align-items:center; gap:6px;
  }
  .modal-text {
    font-size:0.9rem; line-height:1.8; color:var(--text2);
    font-family:'JetBrains Mono',monospace;
    background:var(--surface2); padding:16px; border-radius:8px;
    border:1px solid var(--border); white-space:pre-wrap; word-break:break-word;
  }
  .modal-text mark {
    background:rgba(108,99,255,0.3); color:var(--accent);
    border-radius:3px; padding:0 2px;
  }

  /* Empty / loading states */
  .empty-state {
    text-align:center; padding:60px 20px; color:var(--text3);
  }
  .empty-state .icon { font-size:3rem; margin-bottom:16px; opacity:0.4; }
  .empty-state p { font-size:0.9rem; }
  .loading { text-align:center; padding:40px; color:var(--text2); }
  .loading::after { content:'...'; animation: dots 1.5s infinite; }
  @keyframes dots { 0%{content:'.'} 33%{content:'..'} 66%{content:'...'} }

  /* Scrollbar */
  ::-webkit-scrollbar { width:6px; }
  ::-webkit-scrollbar-track { background:transparent; }
  ::-webkit-scrollbar-thumb { background:var(--border); border-radius:3px; }
</style>
</head>
<body>

<header>
  <div class="logo">SRI</div>
  <div class="logo-sub">Système de Recherche d'Information</div>
  <div class="stats-bar" id="stats-bar">
    <span><span class="dot"></span> Chargement...</span>
  </div>
</header>

<div class="container">
  <div class="search-section">
    <div class="search-box">
      <input type="text" id="query" placeholder="Entrez votre requête… (ex: intelligence artificielle, python ET données)" autocomplete="off" />
      <button class="btn-search" onclick="lancer_recherche()">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
          <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
        </svg>
        Rechercher
      </button>
    </div>

    <div class="models-section">
      <div class="models-label">Modèle de recherche</div>
      <div class="models-grid">
        <div class="group-label">Vectoriel</div>
        <div class="model-group">
          <button class="model-btn active" data-model="cosinus" onclick="select_model(this)"><span class="model-icon">◎</span> Cosinus</button>
          <button class="model-btn" data-model="dice" onclick="select_model(this)"><span class="model-icon">⬡</span> Dice</button>
          <button class="model-btn" data-model="jaccard" onclick="select_model(this)"><span class="model-icon">⬢</span> Jaccard</button>
          <button class="model-btn" data-model="overlap" onclick="select_model(this)"><span class="model-icon">◈</span> Overlap</button>
          <button class="model-btn" data-model="euclidienne" onclick="select_model(this)"><span class="model-icon">△</span> Euclidienne</button>
          <button class="model-btn" data-model="produit_scalaire" onclick="select_model(this)"><span class="model-icon">⊗</span> Produit Scalaire</button>
        </div>
        <div class="group-label">Booléen</div>
        <div class="model-group">
          <button class="model-btn" data-model="booleen_classique" onclick="select_model(this)"><span class="model-icon">≡</span> Classique (ET/OU/NON)</button>
          <button class="model-btn" data-model="booleen_etendu" onclick="select_model(this)"><span class="model-icon">≋</span> Étendu (p-norm)</button>
        </div>
        <div class="group-label">Flou</div>
        <div class="model-group">
          <button class="model-btn" data-model="lukasiewicz" onclick="select_model(this)"><span class="model-icon">∿</span> Lukasiewicz</button>
          <button class="model-btn" data-model="kraft" onclick="select_model(this)"><span class="model-icon">⊛</span> Kraft (min-max)</button>
        </div>
      </div>
    </div>
  </div>

  <div class="results-section" id="results-section">
    <div class="empty-state">
      <div class="icon">🔍</div>
      <p>Entrez une requête pour commencer la recherche</p>
    </div>
  </div>
</div>

<!-- Modal -->
<div class="modal-overlay" id="modal" onclick="fermer_modal(event)">
  <div class="modal">
    <div class="modal-header">
      <span id="modal-type-badge" class="type-badge"></span>
      <h3 id="modal-title"></h3>
      <button class="modal-close" onclick="document.getElementById('modal').classList.remove('show')">✕</button>
    </div>
    <div class="modal-body">
      <div class="modal-meta" id="modal-meta"></div>
      <div class="modal-text" id="modal-content"></div>
    </div>
  </div>
</div>

<script>
let modele_actif = 'cosinus';
let derniers_resultats = [];
let derniere_requete = '';

function select_model(btn) {
  document.querySelectorAll('.model-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  modele_actif = btn.dataset.model;
}

async function lancer_recherche() {
  const q = document.getElementById('query').value.trim();
  if (!q) return;
  derniere_requete = q;
  const section = document.getElementById('results-section');
  section.innerHTML = '<div class="loading">Recherche en cours</div>';
  
  try {
    const t0 = performance.now();
    const resp = await fetch('/rechercher', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({requete: q, modele: modele_actif})
    });
    const data = await resp.json();
    const t1 = performance.now();
    afficher_resultats(data.resultats, data.modele_nom, ((t1-t0)/1000).toFixed(2));
  } catch(e) {
    section.innerHTML = '<div class="empty-state"><div class="icon">⚠️</div><p>Erreur lors de la recherche</p></div>';
  }
}

function highlight(texte, termes) {
  let t = texte;
  for (const terme of termes) {
    const re = new RegExp(`(${terme})`, 'gi');
    t = t.replace(re, '<mark>$1</mark>');
  }
  return t;
}

function afficher_resultats(resultats, modele_nom, temps) {
  derniers_resultats = resultats;
  const section = document.getElementById('results-section');
  const termes = derniere_requete.toLowerCase().replace(/\b(et|ou|non)\b/gi,'').trim().split(/\s+/).filter(t=>t.length>1);
  
  if (!resultats || resultats.length === 0) {
    section.innerHTML = '<div class="empty-state"><div class="icon">📭</div><p>Aucun document trouvé pour cette requête</p></div>';
    return;
  }

  const max_score = resultats[0]?.score || 1;
  let html = `<div class="results-meta">
    <span>${resultats.length} résultat(s) (${temps}s)</span>
    <span class="model-badge">${modele_nom}</span>
  </div>`;

  resultats.forEach((r, i) => {
    const type_class = `type-${r.type.toLowerCase()}`;
    const score_pct = max_score > 0 ? Math.round((r.score / max_score) * 100) : 0;
    const extrait_hl = highlight(r.extrait || '', termes);
    html += `
    <div class="result-card" onclick="ouvrir_document(${r.doc_id})">
      <div class="result-header">
        <span class="type-badge ${type_class}">${r.type}</span>
        <span class="result-name">${r.nom}</span>
        <span class="result-rank">#${i+1}</span>
      </div>
      <div class="result-title">${r.nom.replace(/\.[^.]+$/, '').replace(/_/g,' ')}</div>
      <div class="result-extract">${extrait_hl}</div>
      <div class="result-footer">
        <div class="score-bar-wrap"><div class="score-bar" style="width:${score_pct}%"></div></div>
        <span class="score-label">${(r.score*100).toFixed(1)}%</span>
        <button class="open-btn" onclick="event.stopPropagation();ouvrir_document(${r.doc_id})">Ouvrir ↗</button>
      </div>
    </div>`;
  });
  section.innerHTML = html;
}

async function ouvrir_document(doc_id) {
  const resp = await fetch(`/document/${doc_id}`);
  const data = await resp.json();
  const termes = derniere_requete.toLowerCase().replace(/\b(et|ou|non)\b/gi,'').trim().split(/\s+/).filter(t=>t.length>1);
  
  const modal = document.getElementById('modal');
  document.getElementById('modal-title').textContent = data.nom;
  const badge = document.getElementById('modal-type-badge');
  badge.textContent = data.type;
  badge.className = `type-badge type-${data.type.toLowerCase()}`;
  
  document.getElementById('modal-meta').innerHTML = `
    <span class="modal-meta-item">📄 ${data.type}</span>
    <span class="modal-meta-item">🗂 ${data.nom}</span>
    <span class="modal-meta-item">🔢 ID: ${doc_id}</span>
  `;
  
  let texte = data.texte || '';
  if (texte.length > 2000) texte = texte.slice(0, 2000) + '\n\n[…suite tronquée…]';
  document.getElementById('modal-content').innerHTML = highlight(texte, termes);
  modal.classList.add('show');
}

function fermer_modal(e) {
  if (e.target.id === 'modal') document.getElementById('modal').classList.remove('show');
}

document.getElementById('query').addEventListener('keydown', e => {
  if (e.key === 'Enter') lancer_recherche();
});

// Load stats on page load
async function charger_stats() {
  try {
    const resp = await fetch('/stats');
    const data = await resp.json();
    document.getElementById('stats-bar').innerHTML = `
      <span><span class="dot"></span> ${data.nb_docs} documents indexés</span>
      <span>📝 ${data.nb_termes} termes uniques</span>
      <span>🗂 PDF · TXT · HTML · DOCX</span>
    `;
  } catch(e) {}
}
charger_stats();
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(HTML_PAGE)

@app.route("/stats")
def stats():
    return jsonify({
        "nb_docs": indexeur.nb_docs,
        "nb_termes": len(indexeur.idf),
        "indexe": _indexe,
    })

@app.route("/rechercher", methods=["POST"])
def rechercher():
    data = request.get_json()
    requete = data.get("requete", "").strip()
    nom_modele = data.get("modele", "cosinus")

    if not requete or not _indexe:
        return jsonify({"resultats": [], "modele_nom": nom_modele})

    modele = get_modele(nom_modele, indexeur)
    resultats_bruts = modele.rechercher(requete)

    # Préparer les résultats avec extraits
    termes = pretraiter(requete)
    resultats = []
    for r in resultats_bruts[:30]:  # Top 30
        doc_id = r["doc_id"]
        doc = indexeur.documents.get(doc_id, {})
        if not doc:
            continue
        texte_brut = doc.get("texte_brut", "")
        extrait = extraire_extrait(texte_brut, termes, nb_lignes=2)
        resultats.append({
            "doc_id": doc_id,
            "nom": doc.get("nom", ""),
            "type": doc.get("type", ""),
            "score": round(r["score"], 4),
            "extrait": extrait[:300],
        })

    return jsonify({
        "resultats": resultats,
        "modele_nom": modele.nom,
        "nb_total": len(resultats_bruts),
    })

@app.route("/document/<int:doc_id>")
def get_document(doc_id):
    doc = indexeur.documents.get(doc_id, {})
    if not doc:
        return jsonify({"erreur": "Document non trouvé"}), 404
    texte = doc.get("texte_brut", "")[:3000]
    return jsonify({
        "doc_id": doc_id,
        "nom": doc.get("nom", ""),
        "type": doc.get("type", ""),
        "chemin": doc.get("chemin", ""),
        "texte": texte,
    })

@app.route("/ouvrir/<int:doc_id>")
def ouvrir(doc_id):
    doc = indexeur.documents.get(doc_id, {})
    if doc and os.path.exists(doc.get("chemin", "")):
        chemin = doc["chemin"]
        if sys.platform == "win32":
            os.startfile(chemin)
        elif sys.platform == "darwin":
            subprocess.Popen(["open", chemin])
        else:
            subprocess.Popen(["xdg-open", chemin])
    return jsonify({"ok": True})

if __name__ == "__main__":
    construire_index()
    print("\n[SRI] Interface disponible sur http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
