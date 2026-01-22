"""Jeu Quoridor

Ce programme permet de jouer au jeu Quoridor.
"""

from api import appliquer_un_coup, créer_une_partie, récupérer_une_partie
from quoridor import Quoridor, interpréter_la_ligne_de_commande
from quoridorx import QuoridorX  # pour le mode graphique

# Mettre ici votre IDUL comme clé et votre Jeton comme secret.
JETONS = {
    "yolev9": "9e691ae1-d4aa-4970-8ec0-1f0e28a0c2d8",
}

if __name__ == "__main__":
    # Lire les arguments
    args = interpréter_la_ligne_de_commande()

    secret = JETONS[args.idul]
    id_partie, état = créer_une_partie(args.idul, secret)

    # Choisir la classe selon le mode graphique ou non
    if args.graphique:
        quoridor = QuoridorX(
            état["joueurs"], état["murs"], état["tour"], args.automatique
        )
    else:
        quoridor = Quoridor(état["joueurs"], état["murs"], état["tour"])

    # Boucle principale du jeu
    while True:
        # Affichage ASCII uniquement si pas graphique
        if not args.graphique:
            print(quoridor)
        else:
            if not quoridor.fenêtre_ouverte():
                print("La partie a été arrêtée!")
                break
            quoridor.afficher()

        # Déterminer le prochain coup
        if args.automatique:
            # Coup automatique
            coup, position = quoridor.jouer_un_coup(
                quoridor.état_partie()["joueurs"][0]["nom"]
            )
        else:
            # Coup choisi par l’utilisateur (dans le terminal)
            coup, position = quoridor.sélectionner_un_coup(
                quoridor.état_partie()["joueurs"][0]["nom"]
            )

            # Appliquer localement le coup du joueur
            coup, position = quoridor.appliquer_un_coup(
                quoridor.état_partie()["joueurs"][0]["nom"],
                coup,
                position,
            )

        try:
            # Envoyer le coup au serveur et recevoir la réponse
            coup, position = appliquer_un_coup(
                id_partie,
                coup,
                position,
                args.idul,
                secret,
            )

            # Appliquer localement le coup de l’adversaire
            coup, position = quoridor.appliquer_un_coup(
                quoridor.état_partie()["joueurs"][1]["nom"],
                coup,
                position,
            )

        except StopIteration:
            # Partie terminée
            id_partie, état, gagnant = récupérer_une_partie(
                id_partie,
                args.idul,
                secret,
            )

            # Afficher la partie finale
            # Mettre à jour l'état actuel du jeu
            quoridor.murs = état["murs"]
            quoridor.joueurs = état["joueurs"]
            quoridor.tour = état["tour"]
            if args.graphique:
                quoridor.afficher()
                quoridor.afficher_le_gagnant(gagnant)
                # Attendre que la fenêtre soit fermée
                while quoridor.fenêtre_ouverte():
                    pass
                break
            print(quoridor)
            print(f"Le gagnant est {gagnant} !")
            break
