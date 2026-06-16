import sqlite3

connexion = sqlite3.connect("gameprice.db")

curseur = connexion.cursor()

curseur.execute("""
CREATE TABLE IF NOT EXISTS alertes(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    game_id TEXT,
    prix_cible REAL
)
""")

connexion.commit()

connexion.close()

print("Base créée")