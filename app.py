from flask import Flask, render_template, request, session, redirect
import requests

app = Flask(__name__)
app.secret_key = "pendu_secret"

# Les traits du pendu de notre programme
traits = [
    ([-5, -4], [-5, -5]),
    ([-4.5, -4.5], [-0.5, -5]),
    ([-4.5, -2], [-0.5, -0.5]),
    ([-4.5, -3.5], [-1.3, -0.5]),
    ([-2, -2], [-0.5, -1.6]),
    "cercle",
    ([-2, -2], [-2.4, -3.9]),
    ([-2, -2.5], [-2.75, -3.4]),
    ([-2, -1.5], [-2.75, -3.4]),
    ([-2, -2.3], [-3.9, -4.7]),
    ([-2, -1.7], [-3.9, -4.7])
]


# Récupérer un mot aléatoire
def mot_aléatoire():
    url = "https://trouve-mot.fr/api/random"

    try:
        reponse = requests.get(url, timeout=5)
        reponse.raise_for_status()
        donnees = reponse.json()

        return donnees[0]["name"].upper()

    except requests.exceptions.RequestException:
        return None


# Page principale
@app.route("/", methods=["GET", "POST"])
def accueil():

    # Commencer une nouvelle partie
    if request.method == "POST":

        action = request.form.get("action")

        if action == "commencer":
            mot = mot_aléatoire()

            if mot is None:
                return render_template(
                    "index.html",
                    erreur="Impossible de récupérer un mot. Réessaie."
                )

            session["mot"] = mot
            session["tableau"] = ["_" for _ in mot]
            session["lettres_fausses"] = []
            session["partie_terminee"] = False
            session["resultat"] = None

        # Proposer une lettre
        elif action == "proposer":

            if "mot" in session and not session["partie_terminee"]:

                lettre = request.form.get("lettre", "").strip().upper()

                if len(lettre) == 1 and lettre.isalpha():

                    mot = session["mot"]
                    tableau = session["tableau"]
                    lettres_fausses = session["lettres_fausses"]

                    if lettre in mot:

                        for i in range(len(mot)):
                            if mot[i] == lettre:
                                tableau[i] = lettre

                    elif lettre not in lettres_fausses:
                        lettres_fausses.append(lettre)

                    session["tableau"] = tableau
                    session["lettres_fausses"] = lettres_fausses

                    # Vérifier la victoire ou la défaite
                    if "_" not in tableau:
                        session["partie_terminee"] = True
                        session["resultat"] = "gagne"

                    elif len(lettres_fausses) >= len(traits):
                        session["partie_terminee"] = True
                        session["resultat"] = "perdu"

    # Récupérer les informations de la partie
    mot = session.get("mot")
    tableau = session.get("tableau", [])
    lettres_fausses = session.get("lettres_fausses", [])

    essais_restants = len(traits) - len(lettres_fausses)

    return render_template(
        "index.html",
        mot=mot,
        tableau=tableau,
        lettres_fausses=lettres_fausses,
        essais_restants=essais_restants,
        nb_erreurs=len(lettres_fausses),
        traits=traits,
        partie_commencee=mot is not None,
        partie_terminee=session.get("partie_terminee", False),
        resultat=session.get("resultat")
    )


if __name__ == "__main__":
    app.run(debug=True)