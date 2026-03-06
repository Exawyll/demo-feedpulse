from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from typing import Optional
import random

app = FastAPI()

# ---------------------------------------------------------------------------
# Données fictives
# ---------------------------------------------------------------------------

feedbacks = [
    {"id": 1,  "client": "Alice Martin",    "entreprise": "Acme Corp",      "categorie": "UX",             "sentiment": "Positif", "score": 9,  "statut": "Traité"},
    {"id": 2,  "client": "Bob Dupont",      "entreprise": "TechStart",      "categorie": "Performance",    "sentiment": "Négatif", "score": 3,  "statut": "En cours"},
    {"id": 3,  "client": "Carla Rossi",     "entreprise": "BigBank",        "categorie": "Support",        "sentiment": "Positif", "score": 8,  "statut": "Traité"},
    {"id": 4,  "client": "David Leroy",     "entreprise": "MedGroup",       "categorie": "Fonctionnalité", "sentiment": "Neutre",  "score": 6,  "statut": "Nouveau"},
    {"id": 5,  "client": "Emma Schmidt",    "entreprise": "ShopFast",       "categorie": "Tarification",   "sentiment": "Négatif", "score": 2,  "statut": "Nouveau"},
    {"id": 6,  "client": "François Blanc",  "entreprise": "CloudNine",      "categorie": "UX",             "sentiment": "Positif", "score": 10, "statut": "Traité"},
    {"id": 7,  "client": "Grace Liu",       "entreprise": "Acme Corp",      "categorie": "Performance",    "sentiment": "Positif", "score": 8,  "statut": "Traité"},
    {"id": 8,  "client": "Hugo Bernard",    "entreprise": "RetailPro",      "categorie": "Support",        "sentiment": "Neutre",  "score": 5,  "statut": "En cours"},
    {"id": 9,  "client": "Iris Tanaka",     "entreprise": "FinEdge",        "categorie": "Fonctionnalité", "sentiment": "Positif", "score": 9,  "statut": "Nouveau"},
    {"id": 10, "client": "Jacques Moreau",  "entreprise": "TechStart",      "categorie": "Tarification",   "sentiment": "Négatif", "score": 1,  "statut": "Nouveau"},
    {"id": 11, "client": "Karin Hoffmann",  "entreprise": "MedGroup",       "categorie": "UX",             "sentiment": "Neutre",  "score": 6,  "statut": "En cours"},
    {"id": 12, "client": "Luca Ferrari",    "entreprise": "ShopFast",       "categorie": "Performance",    "sentiment": "Positif", "score": 7,  "statut": "Traité"},
    {"id": 13, "client": "Marie Lefebvre",  "entreprise": "BigBank",        "categorie": "Support",        "sentiment": "Négatif", "score": 3,  "statut": "Nouveau"},
    {"id": 14, "client": "Nathan Cole",     "entreprise": "CloudNine",      "categorie": "Fonctionnalité", "sentiment": "Positif", "score": 8,  "statut": "Traité"},
    {"id": 15, "client": "Olivia Chen",     "entreprise": "FinEdge",        "categorie": "Tarification",   "sentiment": "Neutre",  "score": 5,  "statut": "En cours"},
    {"id": 16, "client": "Paul Martin",     "entreprise": "RetailPro",      "categorie": "UX",             "sentiment": "Positif", "score": 9,  "statut": "Traité"},
    {"id": 17, "client": "Quinta Reyes",    "entreprise": "Acme Corp",      "categorie": "Performance",    "sentiment": "Négatif", "score": 2,  "statut": "Nouveau"},
    {"id": 18, "client": "Romain Petit",    "entreprise": "TechStart",      "categorie": "Support",        "sentiment": "Neutre",  "score": 6,  "statut": "En cours"},
    {"id": 19, "client": "Sophie Durand",   "entreprise": "MedGroup",       "categorie": "Fonctionnalité", "sentiment": "Positif", "score": 10, "statut": "Traité"},
    {"id": 20, "client": "Thomas Girard",   "entreprise": "ShopFast",       "categorie": "Tarification",   "sentiment": "Négatif", "score": 4,  "statut": "Nouveau"},
]

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _base(title: str, active: str) -> str:
    nav_items = [
        ("dashboard", "/", "Dashboard"),
        ("feedbacks", "/feedbacks", "Feedbacks"),
        ("collect", "/collecter", "Collecter"),
    ]
    nav_html = ""
    for key, href, label in nav_items:
        is_active = active == key
        cls = (
            "bg-indigo-700 text-white px-4 py-2 rounded-lg font-semibold text-sm"
            if is_active
            else "text-indigo-100 hover:bg-indigo-700 hover:text-white px-4 py-2 rounded-lg text-sm transition"
        )
        nav_html += f'<a href="{href}" class="{cls}">{label}</a>'

    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>FeedPulse – {title}</title>
  <script src="https://cdn.tailwindcss.com"></script>
</head>
<body class="bg-gray-50 min-h-screen">
  <nav class="bg-indigo-600 shadow-lg">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
      <div class="flex items-center justify-between h-16">
        <div class="flex items-center gap-3">
          <span class="text-white font-bold text-xl tracking-tight">⚡ FeedPulse</span>
        </div>
        <div class="flex items-center gap-2">
          {nav_html}
        </div>
      </div>
    </div>
  </nav>
  <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
"""


def _end() -> str:
    return """  </main>
</body>
</html>"""


def _sentiment_badge(s: str) -> str:
    colors = {
        "Positif": "bg-green-100 text-green-800",
        "Neutre": "bg-yellow-100 text-yellow-800",
        "Négatif": "bg-red-100 text-red-800",
    }
    c = colors.get(s, "bg-gray-100 text-gray-800")
    return f'<span class="px-2 py-1 rounded-full text-xs font-semibold {c}">{s}</span>'


def _statut_badge(s: str) -> str:
    colors = {
        "Nouveau":  "bg-blue-100 text-blue-800",
        "En cours": "bg-orange-100 text-orange-800",
        "Traité":   "bg-green-100 text-green-800",
    }
    c = colors.get(s, "bg-gray-100 text-gray-800")
    return f'<span class="px-2 py-1 rounded-full text-xs font-semibold {c}">{s}</span>'


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/", response_class=HTMLResponse)
async def dashboard():
    total = len(feedbacks)
    score_moyen = round(sum(f["score"] for f in feedbacks) / total, 1)
    nb_positif = sum(1 for f in feedbacks if f["sentiment"] == "Positif")
    pct_positif = round(nb_positif / total * 100)
    a_traiter = sum(1 for f in feedbacks if f["statut"] == "Nouveau")

    nb_neutre  = sum(1 for f in feedbacks if f["sentiment"] == "Neutre")
    nb_negatif = sum(1 for f in feedbacks if f["sentiment"] == "Négatif")

    # Proportions pour le graphique en barres
    max_val = max(nb_positif, nb_neutre, nb_negatif)
    def bar_pct(n): return round(n / max_val * 100) if max_val else 0

    html = _base("Dashboard", "dashboard")
    html += f"""
    <h1 class="text-2xl font-bold text-gray-900 mb-6">Vue d'ensemble</h1>

    <!-- KPIs -->
    <div class="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
      <div class="bg-white rounded-2xl shadow p-5 flex flex-col gap-1">
        <span class="text-sm text-gray-500 font-medium">Total feedbacks</span>
        <span class="text-3xl font-bold text-indigo-600">{total}</span>
      </div>
      <div class="bg-white rounded-2xl shadow p-5 flex flex-col gap-1">
        <span class="text-sm text-gray-500 font-medium">Score moyen</span>
        <span class="text-3xl font-bold text-indigo-600">{score_moyen}<span class="text-lg text-gray-400">/10</span></span>
      </div>
      <div class="bg-white rounded-2xl shadow p-5 flex flex-col gap-1">
        <span class="text-sm text-gray-500 font-medium">% Positif</span>
        <span class="text-3xl font-bold text-green-500">{pct_positif}%</span>
      </div>
      <div class="bg-white rounded-2xl shadow p-5 flex flex-col gap-1">
        <span class="text-sm text-gray-500 font-medium">À traiter</span>
        <span class="text-3xl font-bold text-orange-500">{a_traiter}</span>
      </div>
    </div>

    <!-- Chart -->
    <div class="bg-white rounded-2xl shadow p-6 max-w-xl">
      <h2 class="text-lg font-semibold text-gray-800 mb-5">Répartition des sentiments</h2>
      <div class="flex flex-col gap-4">
        <div>
          <div class="flex justify-between text-sm mb-1">
            <span class="font-medium text-green-700">Positif</span>
            <span class="text-gray-500">{nb_positif} feedbacks</span>
          </div>
          <div class="w-full bg-gray-100 rounded-full h-6">
            <div class="bg-green-400 h-6 rounded-full transition-all" style="width:{bar_pct(nb_positif)}%"></div>
          </div>
        </div>
        <div>
          <div class="flex justify-between text-sm mb-1">
            <span class="font-medium text-yellow-700">Neutre</span>
            <span class="text-gray-500">{nb_neutre} feedbacks</span>
          </div>
          <div class="w-full bg-gray-100 rounded-full h-6">
            <div class="bg-yellow-400 h-6 rounded-full transition-all" style="width:{bar_pct(nb_neutre)}%"></div>
          </div>
        </div>
        <div>
          <div class="flex justify-between text-sm mb-1">
            <span class="font-medium text-red-700">Négatif</span>
            <span class="text-gray-500">{nb_negatif} feedbacks</span>
          </div>
          <div class="w-full bg-gray-100 rounded-full h-6">
            <div class="bg-red-400 h-6 rounded-full transition-all" style="width:{bar_pct(nb_negatif)}%"></div>
          </div>
        </div>
      </div>
    </div>
"""
    html += _end()
    return HTMLResponse(content=html)


@app.get("/feedbacks", response_class=HTMLResponse)
async def feedbacks_page(q: Optional[str] = None):
    filtered = feedbacks
    query = (q or "").strip().lower()
    if query:
        filtered = [
            f for f in feedbacks
            if query in f["client"].lower()
            or query in f["entreprise"].lower()
            or query in f["categorie"].lower()
            or query in f["sentiment"].lower()
            or query in f["statut"].lower()
        ]

    rows = ""
    for f in filtered:
        rows += f"""
        <tr class="hover:bg-gray-50 transition">
          <td class="px-4 py-3 text-sm text-gray-500 font-mono">#{f['id']}</td>
          <td class="px-4 py-3 text-sm font-medium text-gray-900">{f['client']}</td>
          <td class="px-4 py-3 text-sm text-gray-600">{f['entreprise']}</td>
          <td class="px-4 py-3 text-sm text-gray-600">{f['categorie']}</td>
          <td class="px-4 py-3 text-sm">{_sentiment_badge(f['sentiment'])}</td>
          <td class="px-4 py-3 text-sm font-semibold text-indigo-600">{f['score']}/10</td>
          <td class="px-4 py-3 text-sm">{_statut_badge(f['statut'])}</td>
        </tr>"""

    search_val = q or ""
    result_info = f'<span class="text-sm text-gray-500">{len(filtered)} résultat(s)</span>' if query else ""

    html = _base("Feedbacks", "feedbacks")
    html += f"""
    <div class="flex items-center justify-between mb-6">
      <h1 class="text-2xl font-bold text-gray-900">Feedbacks</h1>
      {result_info}
    </div>

    <!-- Recherche -->
    <form method="get" action="/feedbacks" class="mb-4 flex gap-2 max-w-md">
      <input
        type="text"
        name="q"
        value="{search_val}"
        placeholder="Rechercher par client, entreprise, catégorie…"
        class="flex-1 border border-gray-300 rounded-lg px-4 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"
      />
      <button type="submit" class="bg-indigo-600 text-white px-4 py-2 rounded-lg text-sm font-medium hover:bg-indigo-700 transition">
        Rechercher
      </button>
      {"<a href='/feedbacks' class='px-4 py-2 text-sm text-gray-500 hover:text-gray-700'>Effacer</a>" if query else ""}
    </form>

    <!-- Tableau -->
    <div class="bg-white rounded-2xl shadow overflow-hidden">
      <table class="min-w-full divide-y divide-gray-200">
        <thead class="bg-gray-50">
          <tr>
            <th class="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">ID</th>
            <th class="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">Client</th>
            <th class="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">Entreprise</th>
            <th class="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">Catégorie</th>
            <th class="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">Sentiment</th>
            <th class="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">Score</th>
            <th class="px-4 py-3 text-left text-xs font-semibold text-gray-500 uppercase tracking-wider">Statut</th>
          </tr>
        </thead>
        <tbody class="bg-white divide-y divide-gray-100">
          {rows if rows else '<tr><td colspan="7" class="px-4 py-8 text-center text-gray-400 text-sm">Aucun résultat.</td></tr>'}
        </tbody>
      </table>
    </div>
"""
    html += _end()
    return HTMLResponse(content=html)


@app.get("/collecter", response_class=HTMLResponse)
async def collecter_form(success: Optional[str] = None):
    alert = ""
    if success:
        alert = """
        <div class="mb-6 bg-green-50 border border-green-200 text-green-800 rounded-xl px-5 py-4 flex items-center gap-3">
          <span class="text-2xl">✅</span>
          <div>
            <p class="font-semibold">Merci pour votre retour !</p>
            <p class="text-sm">Votre feedback a bien été enregistré.</p>
          </div>
        </div>"""

    categories = ["UX", "Performance", "Support", "Fonctionnalité", "Tarification"]
    cat_options = "".join(f'<option value="{c}">{c}</option>' for c in categories)
    score_options = "".join(f'<option value="{i}">{i}/10</option>' for i in range(1, 11))

    html = _base("Collecter", "collect")
    html += f"""
    <h1 class="text-2xl font-bold text-gray-900 mb-6">Soumettre un feedback</h1>
    {alert}
    <div class="bg-white rounded-2xl shadow p-8 max-w-xl">
      <form method="post" action="/collecter" class="flex flex-col gap-5">

        <div class="grid grid-cols-1 sm:grid-cols-2 gap-5">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Nom</label>
            <input type="text" name="nom" required placeholder="Jean Dupont"
              class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"/>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Email</label>
            <input type="email" name="email" required placeholder="jean@example.com"
              class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"/>
          </div>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Entreprise</label>
          <input type="text" name="entreprise" required placeholder="Acme Corp"
            class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400"/>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 gap-5">
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Catégorie</label>
            <select name="categorie"
              class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400">
              {cat_options}
            </select>
          </div>
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">Note</label>
            <select name="score"
              class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400">
              {score_options}
            </select>
          </div>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">Commentaire</label>
          <textarea name="commentaire" rows="4" required placeholder="Décrivez votre expérience…"
            class="w-full border border-gray-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-indigo-400 resize-none"></textarea>
        </div>

        <button type="submit"
          class="bg-indigo-600 hover:bg-indigo-700 text-white font-semibold py-2.5 rounded-xl transition text-sm">
          Envoyer mon feedback
        </button>
      </form>
    </div>
"""
    html += _end()
    return HTMLResponse(content=html)


@app.post("/collecter", response_class=HTMLResponse)
async def collecter_submit(
    nom: str = Form(...),
    email: str = Form(...),
    entreprise: str = Form(...),
    categorie: str = Form(...),
    score: int = Form(...),
    commentaire: str = Form(...),
):
    sentiment = "Positif" if score >= 7 else ("Neutre" if score >= 5 else "Négatif")
    new_id = max(f["id"] for f in feedbacks) + 1
    feedbacks.append({
        "id": new_id,
        "client": nom,
        "entreprise": entreprise,
        "categorie": categorie,
        "sentiment": sentiment,
        "score": score,
        "statut": "Nouveau",
    })
    from fastapi.responses import RedirectResponse
    return RedirectResponse(url="/collecter?success=1", status_code=303)
