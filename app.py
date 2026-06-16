from flask import Flask, render_template, request, session, redirect
import requests
import sqlite3
app = Flask(__name__)
app.secret_key = "game_price_tracker"
@app.route("/")
def accueil():
    jeu = request.args.get ("jeu")
    tri = request.args.get("tri")
    prix_max = request.args.get("prix_max")
    url_promos = "https://www.cheapshark.com/api/1.0/deals?pageSize=6"
    RAWG_API_KEY = "a9202028068940bd88aafd0f3da08d42"
  
    url = f"https://api.rawg.io/api/games?key={RAWG_API_KEY}&ordering=-rating&page_size=6"

    reponse = requests.get(url)

    data = reponse.json()
    reponse_promos = requests.get(url_promos)

    promotions_api = reponse_promos.json()

    promotions = []
    top_promo = None
    for promo in promotions_api:
    
     promotions.append({

        "nom": promo["title"],
        "prix": promo["salePrice"],
        "prix_normal": promo["normalPrice"],
        "image": promo["thumb"],
        "reduction": round(float(promo["savings"]))

    })

    if promotions:

      top_promo = max(
        promotions,
        key=lambda jeu: jeu["reduction"]
    )
    promotions.append({
    "nom": promo["title"],
    "prix": promo["salePrice"],
    "prix_normal": promo["normalPrice"],
    "image": promo["thumb"],
    "reduction": round(float(promo["savings"]))
})
    resultats = []
    if "historique" not in session:
        session["historique"] = []
    if jeu:
        url = f"https://www.cheapshark.com/api/1.0/games?title={jeu}"
        reponse = requests.get(url)
        data = reponse.json()
       # print(data)
        historique = session["historique"]

        if jeu not in historique:
            historique.insert(0, jeu)

        session["historique"] = historique[:5]
        print("Nombre de jeux :", len(data))
        for jeu_api in data:
         resultats.append({
    "nom": jeu_api["external"],
    "prix": jeu_api["cheapest"],
    "image": jeu_api["thumb"],
    "id": jeu_api["gameID"],
    "game_id": jeu_api["gameID"]
})
    if tri == "prix_croissant":
        resultats.sort(
        key=lambda jeu: float(jeu["prix"])
    )

    elif tri == "prix_decroissant":
        resultats.sort(
        key=lambda jeu: float(jeu["prix"]),
        reverse=True
    )

    elif tri == "nom":
        resultats.sort(
        key=lambda jeu: jeu["nom"]
    )
    if prix_max:
        resultats = [
        jeu for jeu in resultats
        if float(jeu["prix"]) <= float(prix_max)
    ]
    #print(jeu)
   # print("Tri choisi :", tri)
    print("Prix max :", prix_max)
    print("Nombre après filtre :", len(resultats))
    url_populaires = (
    f"https://api.rawg.io/api/games"
    f"?key={RAWG_API_KEY}"
    f"&ordering=-rating"
    f"&page_size=6"
)

    reponse_populaires = requests.get(url_populaires)

    data_populaires = reponse_populaires.json()

    jeux_populaires = []

    for jeu_populaire in data_populaires["results"]:

       jeux_populaires.append({

    "nom": jeu_populaire["name"],

    "image": jeu_populaire["background_image"],

    "note": jeu_populaire["rating"]

})
       nb_favoris = len(
    session.get("favoris", [])
)
    connexion = sqlite3.connect("gameprice.db")

    curseur = connexion.cursor()

    curseur.execute(
    "SELECT COUNT(*) FROM alertes"
)

    nb_alertes = curseur.fetchone()[0]

    connexion.close()
    return render_template(
    "index.html",
    resultats=resultats,
    nombre=len(resultats),
    jeu_recherche=jeu,
    tri_selectionne=tri,
    prix_max=prix_max,
    promotions=promotions,
    jeux_populaires=jeux_populaires,
    top_promo=top_promo,
    historique=session["historique"],
    nb_favoris=nb_favoris,
    nb_alertes=nb_alertes
)
@app.route("/jeu/<id>")
def details(id):
    url = f"https://www.cheapshark.com/api/1.0/games?id={id}"

    reponse = requests.get(url)
    data = reponse.json()
    nom = data["info"]["title"]
    deals=data["deals"]
    prix = data["deals"][0]["price"]
    meilleur_prix = min(
    deals,
    key=lambda deal: float(deal["price"])
)
    url_stores = "https://www.cheapshark.com/api/1.0/stores"

    reponse_stores = requests.get(url_stores)

    stores_data = reponse_stores.json()
    prix_normal = data["deals"][0]["retailPrice"]

    reduction = round(
    float(data["deals"][0]["savings"])
)
    image = data["info"]["thumb"]
    
    stores = {}

    for store in stores_data:

      stores[store["storeID"]] = {

        "name": store["storeName"],

        "logo":
        "https://www.cheapshark.com" +
        store["images"]["logo"]

    }
    for deal in deals:
     deal["url"] = (
    "https://www.cheapshark.com/redirect?dealID="
    + deal["dealID"]
)
     if deal["storeID"] in stores:

        deal["store_name"] = (
            stores[deal["storeID"]]["name"]
        )

        deal["store_logo"] = (
            stores[deal["storeID"]]["logo"]
        )

    else:

        deal["store_name"] = (
            "Boutique inconnue"
        )

        deal["store_logo"] = ""
    print(deal["dealID"])
    print(data["info"])
    print(deal["url"])
    deals.sort(
    key=lambda deal: float(deal["price"])
)

    print(data)
    return render_template(
    "details.html",
    id=id,
    nom=nom,
    prix=prix,
    prix_normal=prix_normal,
    reduction=reduction,
    image = image,
    deals=deals,
    meilleur_prix=meilleur_prix,
    )
@app.route("/favoris")
def favoris():
    
    favoris_ids = session.get("favoris", [])

    favoris = []

    for id in favoris_ids:

        url = (
            f"https://www.cheapshark.com/api/1.0/games?id={id}"
        )

        reponse = requests.get(url)

        data = reponse.json()

        favoris.append({

            "id": id,

            "nom": data["info"]["title"],

            "image": data["info"]["thumb"],

            "prix": data["deals"][0]["price"]

        })
    return render_template(
        "favoris.html",
        favoris=favoris
    )
@app.route("/favori/<id>")
def ajouter_favori(id):

    retour = request.args.get("retour", "/")

    if "favoris" not in session:
        session["favoris"] = []

    favoris = session["favoris"]

    if id not in favoris:
        favoris.append(id)

    session["favoris"] = favoris

    return redirect(retour)
@app.route("/supprimer_favori/<id>")
def supprimer_favori(id):

    favoris = session.get("favoris", [])

    if id in favoris:
        favoris.remove(id)

    session["favoris"] = favoris

    return redirect("/favoris")

@app.route("/suggestions")
def suggestions():

    jeu = request.args.get("jeu")

    if not jeu:
        return []

    url = (
        f"https://www.cheapshark.com/api/1.0/games?title={jeu}"
    )

    reponse = requests.get(url)

    data = reponse.json()

    suggestions = []

    for jeu_api in data[:5]:

        suggestions.append(
            jeu_api["external"]
        )

    return suggestions
@app.route("/alerte/<id>", methods=["POST"])
def creer_alerte(id):

    prix_cible = request.form["prix_cible"]

    connexion = sqlite3.connect("gameprice.db")

    curseur = connexion.cursor()

    curseur.execute("""
    CREATE TABLE IF NOT EXISTS alertes(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        game_id TEXT,
        prix_cible REAL
    )
    """)

    curseur.execute(
        """
        INSERT INTO alertes
        (game_id, prix_cible)
        VALUES (?, ?)
        """,
        (id, prix_cible)
    )

    connexion.commit()

    connexion.close()

    return redirect("/alertes")
@app.route("/alertes")
def alertes():

    connexion = sqlite3.connect("gameprice.db")

    curseur = connexion.cursor()

    curseur.execute("SELECT * FROM alertes")

    alertes_db = curseur.fetchall()

    connexion.close()

    alertes = []

    for alerte in alertes_db:

        game_id = alerte[1]
        prix_cible = alerte[2]

        url = f"https://www.cheapshark.com/api/1.0/games?id={game_id}"

        reponse = requests.get(url)

        data = reponse.json()

        alertes.append({

            "id": alerte[0],

            "nom": data["info"]["title"],

            "image": data["info"]["thumb"],

            "prix_actuel": data["deals"][0]["price"],

            "prix_cible": prix_cible

        })

    return render_template(
        "alertes.html",
        alertes=alertes
    )
@app.route("/supprimer_alerte/<int:id>")
def supprimer_alerte(id):

    connexion = sqlite3.connect("gameprice.db")

    curseur = connexion.cursor()

    curseur.execute(
        "DELETE FROM alertes WHERE id = ?",
        (id,)
    )

    connexion.commit()

    connexion.close()

    return redirect("/alertes")

import os

if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )