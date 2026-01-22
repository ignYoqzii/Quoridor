"""Module de la classe Quoridor

Classes:
    * Quoridor - Classe pour encapsuler le jeu Quoridor.
    * QuoridorAI - Classe pour ajouter les méthodes liées au bot.
    * interpréter_la_ligne_de_commande - Génère un interpréteur de commande.
"""

import argparse
from copy import deepcopy
import networkx as nx
from quoridor_error import QuoridorError
from graphe import construire_graphe


class Quoridor:
    """Classe pour encapsuler le jeu Quoridor.

    Vous ne devez pas créer d'autre attributs pour votre classe.

    Attributes:
        joueurs (List): Un itérable de deux dictionnaires joueurs
            dont le premier est toujours celui qui débute la partie.
        murs (Dict): Un dictionnaire contenant une clé 'horizontaux' associée à
            la liste des positions [x, y] des murs horizontaux, et une clé 'verticaux'
            associée à la liste des positions [x, y] des murs verticaux.
        tour (int): Un entier positif représentant le tour du jeu (1 pour le premier tour).
    """

    def __init__(self, joueurs, murs=None, tour=1):
        """Constructeur de la classe Quoridor.

        Initialise une partie de Quoridor avec les joueurs, les murs et le tour spécifiés,
        en s'assurant de faire une copie profonde de tout ce qui a besoin d'être copié.

        Cette méthode ne devrait pas être modifiée.

        Args:
            joueurs (List): un itérable de deux dictionnaires joueurs
                dont le premier est toujours celui qui débute la partie.
            murs (Dict, optionnel): Un dictionnaire contenant une clé 'horizontaux' associée à
                la liste des positions [x, y] des murs horizontaux, et une clé 'verticaux'
                associée à la liste des positions [x, y] des murs verticaux.
            tour (int, optionnel): Un entier positif représentant
                                   le tour du jeu (1 pour le premier tour).
        """
        self.tour = tour
        self.joueurs = deepcopy(joueurs)
        self.murs = deepcopy(murs or {"horizontaux": [], "verticaux": []})

    def état_partie(self):
        """Produire l'état actuel du jeu.

        Cette méthode ne doit pas être modifiée.

        Returns:
            Dict: Une copie de l'état actuel du jeu sous la forme d'un dictionnaire.
                  Notez que les positions doivent être sous forme de liste [x, y] uniquement.
        """
        return deepcopy(
            {
                "tour": self.tour,
                "joueurs": self.joueurs,
                "murs": self.murs,
            }
        )

    # ============================================================
    # SECTION : AFFICHAGE (ASCII)
    # ============================================================

    def formater_entête(self):
        """Formater la représentation graphique de la légende.

        Returns:
            str: Chaîne de caractères représentant la légende.
        """
        longueur_max = max(len(j["nom"]) for j in self.joueurs)
        lignes = ["Légende:"]
        for i, joueur in enumerate(self.joueurs, 1):
            nom = joueur["nom"]
            espaces = " " * (longueur_max - len(nom))
            murs = "|" * joueur["murs"]
            lignes.append(f"   {i}={nom},{espaces} murs={murs}")
        return "\n".join(lignes) + "\n"

    def formater_le_damier(self):
        """Formater la représentation graphique du damier.

        Returns:
            str: Chaîne de caractères représentant le damier.
        """
        position = [4 * x - 3 for x in range(10)]  # Conversion

        def placer_symbole(ligne, élements):
            for x, symbole in élements:
                ligne[x] = symbole

        # Position x des éléments et symbole (x, symbole) par ligne sur le damier ASCII
        murs_verticaux, murs_horizontaux, joueurs_ligne = {}, {}, {}
        for i, joueur in enumerate(self.joueurs, start=1):
            x, y = joueur["position"]
            joueurs_ligne.setdefault(y, []).append((position[x], str(i)))
        for x, y in self.murs["horizontaux"]:
            murs_horizontaux.setdefault(y, []).extend(
                [(position[x] - 1 + i, "-") for i in range(7)]
            )
        for x, y in self.murs["verticaux"]:
            pos = position[x] - 2
            murs_verticaux.setdefault(y, []).append((pos, "|"))
            murs_verticaux.setdefault(y + 1, []).append((pos, "|"))
            murs_verticaux.setdefault(f"vide-{y + 1}", []).append((pos, "|"))

        # Entête du damier
        lignes = [f"   {'-' * 35}"]

        for y in range(9, 0, -1):
            # Ligne de points avec numérotation, murs verticaux et joueurs
            ligne_de_points = list(f" {'   '.join(['.'] * 9)} ")
            placer_symbole(ligne_de_points, joueurs_ligne.get(y, []))
            placer_symbole(ligne_de_points, murs_verticaux.get(y, []))
            lignes.append(f"{y} |{''.join(ligne_de_points)}|")

            if y > 1:
                # Ligne vide avec murs horizontaux et jonction murs verticaux
                ligne_vide = list(" " * 35)
                placer_symbole(ligne_vide, murs_horizontaux.get(y, []))
                placer_symbole(ligne_vide, murs_verticaux.get(f"vide-{y}", []))
                lignes.append(f"  |{''.join(ligne_vide)}|")

        # Pied du damier + légende des colonnes
        lignes.append(f"--|{'-' * 35}")
        lignes.append(f"  | {'   '.join(map(str, range(1, 10)))}")

        return "\n".join(lignes) + "\n"

    def __str__(self):
        """Représentation en art ASCII de l'état actuel de la partie.

        Cette représentation est la même que celle du projet précédent.

        Returns:
            str: La chaîne de caractères de la représentation.
        """
        return f"{self.formater_entête()}{self.formater_le_damier()}"

    # ============================================================
    # SECTION : MÉTHODES UTILITAIRES
    # ============================================================

    def graphe_actuel(self):
        """Construit le graphe pour l'état actuel.

        Returns:
            DiGraph: le graphe bidirectionnel (en networkX) des déplacements admissibles.
        """
        return construire_graphe(
            [j["position"] for j in self.joueurs],
            self.murs["horizontaux"],
            self.murs["verticaux"],
        )

    def distance_au_but(self, graphe, jeton_du_joueur):
        """Calcule la distance du joueur à son objectif.

        Args:
            graphe (networkx.DiGraph): Le graphe représentant l'état actuel du jeu.
            jeton_du_joueur (int): L'indice du joueur pour rapidement itérer.

        Returns:
            int: La distance du joueur à son objectif.
        """
        position_du_joueur = tuple(self.joueurs[jeton_du_joueur]["position"])
        objectif = "B1" if jeton_du_joueur == 0 else "B2"
        try:
            distance = nx.shortest_path_length(graphe, position_du_joueur, objectif)
            return distance - 1  # Retirer le noeud 'B1' ou 'B2'
        except nx.NetworkXNoPath:
            return 0

    def déplacements_admissibles(self, graphe, jeton_du_joueur):
        """Donne la liste des déplacements possibles pour un joueur.

        Args:
            graphe (networkx.DiGraph): Le graphe représentant l'état actuel du jeu.
            jeton_du_joueur (int): L'indice du joueur pour rapidement itérer.

        Returns:
            list: La liste des déplacements admissibles.
        """
        position_du_joueur = tuple(self.joueurs[jeton_du_joueur]["position"])
        déplacements_admissibles = list(graphe.successors(position_du_joueur))
        # Retirer les chaînes "B1" et "B2" des déplacements admissibles
        return [noeud for noeud in déplacements_admissibles if isinstance(noeud, tuple)]

    def reste_des_murs(self, jeton_du_joueur):
        """Vérifie si le joueur a encore des murs.

        Args:
            jeton_du_joueur (int): L'indice du joueur pour rapidement itérer.

        Returns:
            bool: True s'il en reste, False autrement.
        """
        return self.joueurs[jeton_du_joueur]["murs"] > 0

    def partie_terminée(self):
        """Déterminer si la partie est terminée.

        Returns:
            str/bool: Le nom du gagnant si la partie est terminée; False autrement.
        """
        if self.joueurs[0]["position"][1] == 9:
            return self.joueurs[0]["nom"]
        if self.joueurs[1]["position"][1] == 1:
            return self.joueurs[1]["nom"]
        return False

    # ============================================================
    # SECTION : VÉRIFICATIONS DES COUPS
    # ============================================================

    def position_dans_le_damier(self, position, coup):
        """Vérifie si une position est dans les bornes du damier.

        Args:
            position (List[int, int]): Position [x, y] d'un élément.
            coup (str): Le type de coup ('D', 'MH', 'MV').

        Returns:
            bool: True si la position est valide, False autrement.
        """
        bornes = {
            "D": (1, 9, 1, 9),
            "MH": (1, 8, 2, 9),
            "MV": (2, 9, 1, 8),
        }
        if coup not in bornes:
            return False
        x_min, x_max, y_min, y_max = bornes[coup]
        x, y = position
        return x_min <= x <= x_max and y_min <= y <= y_max

    def position_du_mur_déjà_occupée(self, position, orientation):
        """Vérifie si la position du mur est déjà occupée.

        Args:
            position (List[int, int]): La liste [x, y] de la position du mur.
            orientation (str): L'orientation du mur ('MH' ou 'MV').

        Returns:
            bool: True si la position est occupée, False autrement.
        """
        x, y = position
        tests = {
            "MV": [
                [x, y] in self.murs["verticaux"],
                [x, y - 1] in self.murs["verticaux"],
                [x, y + 1] in self.murs["verticaux"],
                [x - 1, y + 1] in self.murs["horizontaux"],
            ],
            "MH": [
                [x, y] in self.murs["horizontaux"],
                [x - 1, y] in self.murs["horizontaux"],
                [x + 1, y] in self.murs["horizontaux"],
                [x + 1, y - 1] in self.murs["verticaux"],
            ],
        }
        return any(tests.get(orientation, [True]))

    def enferme_un_joueur(self, position, type_du_mur):
        """Vérifie si un mur enferme un ou des joueurs.

        Args:
            position (List[int, int]): La liste [x, y] de la position du mur.
            type_du_mur (str): Le type du mur ('verticaux' ou 'horizontaux').

        Returns:
            bool: True si le/les joueur(s) est/sont enfermé(s), False autrement.
        """
        copie_de_la_partie = self.état_partie()
        copie_de_la_partie["murs"][type_du_mur].append(position)
        graphe = construire_graphe(
            [j["position"] for j in copie_de_la_partie["joueurs"]],
            copie_de_la_partie["murs"]["horizontaux"],
            copie_de_la_partie["murs"]["verticaux"],
        )
        positions_des_joueurs = [j["position"] for j in self.joueurs]
        objectifs = ["B1", "B2"]
        return any(
            not nx.has_path(graphe, tuple(position_du_joueur), objectif)
            for position_du_joueur, objectif in zip(positions_des_joueurs, objectifs)
        )

    # ============================================================
    # SECTION : LOGIQUE DU JEU
    # ============================================================

    def déplacer_un_joueur(self, position, jeton_du_joueur):
        """Déplace un jeton.

        Pour le joueur spécifié, déplacer son jeton à la position spécifiée.

        Args:
            position (List[int, int]): La liste [x, y] de la position du jeton (1<=x<=9 et 1<=y<=9).
            jeton_du_joueur (int): L'indice du joueur pour rapidement itérer.

        Raises:
            QuoridorError: La position est invalide (en dehors du damier).
            QuoridorError: La position est invalide pour l'état actuel du jeu.
        """
        graphe = self.graphe_actuel()
        if not self.position_dans_le_damier(position, "D"):
            raise QuoridorError("La position est invalide (en dehors du damier).")

        if tuple(position) not in self.déplacements_admissibles(
            graphe, jeton_du_joueur
        ):
            raise QuoridorError("La position est invalide pour l'état actuel du jeu.")

        self.joueurs[jeton_du_joueur]["position"] = position

    def placer_un_mur(self, position, orientation, jeton_du_joueur):
        """Placer un mur.

        Pour le joueur spécifié, placer un mur à la position spécifiée.

        Args:
            position (List[int, int]): La liste [x, y] de la position du mur.
            orientation (str): L'orientation du mur ('MH' ou 'MV').
            jeton_du_joueur (int): L'indice du joueur pour rapidement itérer.

        Raises:
            QuoridorError: Le joueur a déjà placé tous ses murs.
            QuoridorError: La position est invalide (en dehors du damier).
            QuoridorError: Un mur occupe déjà cette position.
            QuoridorError: Vous ne pouvez pas enfermer un joueur.
        """
        if not self.reste_des_murs(jeton_du_joueur):
            raise QuoridorError("Le joueur a déjà placé tous ses murs.")
        if not self.position_dans_le_damier(position, orientation):
            raise QuoridorError("La position est invalide (en dehors du damier).")
        if self.position_du_mur_déjà_occupée(position, orientation):
            raise QuoridorError("Un mur occupe déjà cette position.")
        type_du_mur = "verticaux" if orientation == "MV" else "horizontaux"
        if self.enferme_un_joueur(position, type_du_mur):
            raise QuoridorError("Vous ne pouvez pas enfermer un joueur.")
        self.murs[type_du_mur].append(position)
        self.joueurs[jeton_du_joueur]["murs"] -= 1

    def appliquer_un_coup(self, joueur, coup, position):
        """Appliquer un coup

        Cette méthode permet d'appliquer un coup à l'état actuel du jeu.

        Si le coup appliqué provient du joueur 2, vous devez incrémenter le tour.

        Args:
            joueur (str): Le nom du joueur.
            coup (str): Le type de coup
                'D' pour déplacer le jeton
                'MH' pour placer un mur horizontal
                'MV' pour placer un mur vertical
            position (List[int, int]): La liste [x, y] de la position du coup.

        Raises:
            QuoridorError: Le joueur n'existe pas.
            QuoridorError: Le type de coup est invalide.
            QuoridorError: La partie est déjà terminée.

            --- Peuvent être levées par déplacer_un_joueur ou placer_un_mur ---
            QuoridorError: Le joueur a déjà placé tous ses murs.
            QuoridorError: Un mur occupe déjà cette position.
            QuoridorError: Vous ne pouvez pas enfermer un joueur.
            QuoridorError: La position est invalide (en dehors du damier).
            QuoridorError: La position est invalide pour l'état actuel du jeu.

        Returns:
            tuple: Un tuple composé d'un type de coup et de la position.
               Le type de coup est une chaîne de caractères.
               La position est une liste de 2 entier [x, y].
        """

        jeton_du_joueur = next(
            (i for i, j in enumerate(self.joueurs) if j["nom"] == joueur), None
        )
        if jeton_du_joueur is None:
            raise QuoridorError("Le joueur n'existe pas.")

        if coup not in ["D", "MH", "MV"]:
            raise QuoridorError("Le type de coup est invalide.")

        if self.partie_terminée():
            raise QuoridorError("La partie est déjà terminée.")

        if coup == "D":
            self.déplacer_un_joueur(position, jeton_du_joueur)
        else:
            self.placer_un_mur(position, coup, jeton_du_joueur)

        if jeton_du_joueur == 1:
            self.tour += 1

        return coup, position

    def sélectionner_un_coup(self, joueur):
        """Récupérer le coup

        Notez que seul 2 questions devrait être posée à l'utilisateur.

        Notez aussi que cette méthode ne devrait pas modifier l'état du jeu.

        En cas de coup invalide, cette méthode doit afficher le message d'erreur
         et redemander un coup jusqu'à ce qu'un coup valide soit entré.

        Args:
            joueur (str): le nom du joueur.

        Returns:
            tuple: Un tuple composé d'un type de coup et de la position.
               Le type de coup est une chaîne de caractères.
               La position est une liste de 2 entier [x, y].
        """
        while True:
            coup = input("Quel coup voulez-vous jouer? ('D', 'MH', 'MV') : ").strip()
            position_str = input(
                "Donnez la position du coup à jouer ('x, y') : "
            ).strip()
            try:
                position = [int(coord.strip()) for coord in position_str.split(",")]
            except ValueError:
                print("Format de position invalide, utilisez 'x, y'.")
                continue

            try:
                état_copie = self.état_partie()
                copie_de_la_partie = Quoridor(**état_copie)
                copie_de_la_partie.appliquer_un_coup(joueur, coup, position)
                return coup, position
            except QuoridorError as erreur:
                print(erreur)

    def jouer_un_coup(self, joueur):
        """Cette méthode permet de déterminer et d'appliquer un coup automatique
        pour le joueur spécifié.

        Args:
            joueur (str): le nom du joueur.

        Returns:
            tuple: Un tuple composé d'un type de coup et de la position.
               Le type de coup est une chaîne de caractères.
               La position est une liste de 2 entier [x, y].
        """
        jeton_du_joueur = next(
            (i for i, j in enumerate(self.joueurs) if j["nom"] == joueur), None
        )
        if jeton_du_joueur is None:
            raise QuoridorError("Le joueur n'existe pas.")
        if self.partie_terminée():
            raise QuoridorError("La partie est déjà terminée.")

        ai = QuoridorAI(**self.état_partie())

        coup, position = ai.choisir_un_coup(jeton_du_joueur)
        self.appliquer_un_coup(joueur, coup, position)
        return coup, position


# ============================================================
# SECTION : JOUEUR AUTOMATIQUE (BOT)
# ============================================================


class QuoridorAI(Quoridor):
    """Classe pour encapsuler "l'IA" de Quoridor.

    Hérite de la classe Quoridor et ajoute des méthodes de stratégie
    permettant de choisir automatiquement un coup en fonction de l'état
    actuel de la partie. L'IA utilise une combinaison de règles simples
    (coup gagnant immédiat, avance vers le but, ouverture stratégique)
    et l'algorithme MiniMax avec élagage alpha-bêta.
    """

    def choisir_un_coup(self, jeton_du_joueur):
        """Déterminer le coup optimal pour le joueur spécifié.

        Cette méthode analyse l'état actuel du jeu et choisit un coup
        en suivant une stratégie hiérarchisée :
            - Jouer immédiatement un coup gagnant si possible.
            - Avancer vers le but si aucun mur n'est disponible.
            - Comparer la distance au but avec l'adversaire si celui-ci
              n'a plus de murs.
            - Jouer une ouverture stratégique en économisant les murs.
            - Sinon, utiliser l'algorithme MiniMax avec élagage alpha-bêta
              pour sélectionner le meilleur coup.

        Args:
            jeton_du_joueur (int): L'indice du joueur pour rapidement itérer.

        Returns:
            tuple: Un tuple (coup, position) où :
                - coup (str): Le type de coup ('D' pour déplacement,
                              'MH' pour mur horizontal,
                              'MV' pour mur vertical).
                - position (List[int, int]): La position [x, y] du coup choisi.
        """
        graphe = self.graphe_actuel()

        objectif = "B1" if jeton_du_joueur == 0 else "B2"

        # Coup gagnant immédiat
        déplacements = self.déplacements_admissibles(graphe, jeton_du_joueur)
        for x, y in déplacements:
            if y == (9 if jeton_du_joueur == 0 else 1):
                return "D", [x, y]
        # Plus de mur : avancer vers le but
        if not self.reste_des_murs(jeton_du_joueur):
            position = self.avancer_vers_le_but(graphe, jeton_du_joueur, objectif)
            return "D", position

        # Si le joueur adverse n'a plus de mur : avancer vers le but si on est plus proche
        if not self.reste_des_murs(1 - jeton_du_joueur):
            distance_adversaire = self.distance_au_but(graphe, 1 - jeton_du_joueur)
            distance_joueur = self.distance_au_but(graphe, jeton_du_joueur)
            if distance_joueur <= distance_adversaire:
                position = self.avancer_vers_le_but(graphe, jeton_du_joueur, objectif)
                return "D", position

        # Ouverture stratégique : contrôle du centre
        # Éviter cependant que le joueur adverse place trop de murs avant qu'on riposte avec MiniMax
        if (self.joueurs[jeton_du_joueur]["murs"] == 10
            and self.joueurs[1 - jeton_du_joueur]["murs"] > 5):
            y_joueur = self.joueurs[jeton_du_joueur]["position"][1]
            y_adversaire = self.joueurs[1 - jeton_du_joueur]["position"][1]
            if jeton_du_joueur == 0:
                if y_joueur < 4 and y_adversaire > 6:
                    position = self.avancer_vers_le_but(graphe, jeton_du_joueur, (5, 5))
                    return "D", position
            else:
                if y_joueur > 6 and y_adversaire < 4:
                    position = self.avancer_vers_le_but(graphe, jeton_du_joueur, (5, 5))
                    return "D", position

        # Sinon, MiniMax entre en jeu
        meilleur_coup = self.minimax(
            profondeur=2,
            élagage=(float("-inf"), float("inf")),
            est_maximisant=True,
            jeton_du_joueur=jeton_du_joueur,
        )

        coup, position = meilleur_coup["coup"], meilleur_coup["position"]
        return coup, position

    def avancer_vers_le_but(self, graphe, jeton_du_joueur, objectif):
        """Détermine le prochain déplacement le plus rapide vers le but.

        Args:
            graphe (networkx.DiGraph): Le graphe représentant l'état actuel du jeu.
            jeton_du_joueur (int): L'indice du joueur pour rapidement itérer.
            objectif: L'objectif à atteindre.

        Returns:
            list | None: La position [x, y] du prochain déplacement, ou None si invalide.
        """
        position_du_joueur = tuple(self.joueurs[jeton_du_joueur]["position"])
        chemin = nx.shortest_path(graphe, position_du_joueur, objectif)

        # Ne retourner que le tuple (Pas 'B1' ou 'B2')
        if isinstance(chemin[1], tuple):
            return list(chemin[1])
        return None

    def minimax(self, profondeur, élagage, est_maximisant, jeton_du_joueur):
        """Implémente l'algorithme MiniMax avec élagage alpha-bêta.

        jeton_du_joueur alterne entre 0 et 1 à chaque appel récursif pour bien alterner entre
        le joueur maximisant et le joueur minimisant.

        Args:
            profondeur (int): La profondeur maximale de recherche.
            élagage (tuple): Un tuple (alpha, beta) pour l'élagage.
            est_maximisant (bool): True si le joueur actuel est le maximisant.
            jeton_du_joueur (int): L'indice du joueur pour rapidement itérer.

        Returns:
            dict: Un dictionnaire avec les clés 'score', 'coup' et 'position'.
        """
        jeton_maximisant = jeton_du_joueur if est_maximisant else 1 - jeton_du_joueur
        # Score terminal basé sur le gagnant
        gagnant = self.partie_terminée()
        if gagnant:
            return {
                "score": 100000 if gagnant == self.joueurs[jeton_maximisant]["nom"] else -100000,
                "coup": None,
                "position": None,
            }

        # Cas de base : évaluation heuristique et arrêt de la récursion
        if profondeur == 0:
            # Évaluer la position pour le joueur maximisant
            score = self.évaluer_la_position(jeton_maximisant)
            return {"score": score, "coup": None, "position": None}

        alpha, beta = élagage

        meilleur = {
            "score": float("-inf") if est_maximisant else float("inf"),
            "coup": None,
            "position": None,
        }

        for coup, position in self.générer_les_coups_à_tester(jeton_du_joueur):
            try:
                copie = QuoridorAI(**self.état_partie())
                copie.appliquer_un_coup(
                    copie.joueurs[jeton_du_joueur]["nom"], coup, position
                )

                résultat = copie.minimax(
                    profondeur - 1,
                    (alpha, beta),
                    not est_maximisant,
                    1 - jeton_du_joueur,
                )

                if est_maximisant and résultat["score"] > meilleur["score"]:
                    meilleur = {
                        "score": résultat["score"],
                        "coup": coup,
                        "position": position,
                    }
                    alpha = max(alpha, résultat["score"])
                elif not est_maximisant and résultat["score"] < meilleur["score"]:
                    meilleur = {
                        "score": résultat["score"],
                        "coup": coup,
                        "position": position,
                    }
                    beta = min(beta, résultat["score"])

                if beta <= alpha:
                    break
            except QuoridorError:
                continue

        return meilleur

    def générer_les_coups_à_tester(self, jeton_du_joueur):
        """Génère une liste de coups à tester pour le MiniMax.

        Args:
            jeton_du_joueur (int): L'indice du joueur pour rapidement itérer.

        Returns:
            list: Une liste de tuples (coup, position) à tester.
        """

        graphe = self.graphe_actuel()

        # Position stratégique : avancer vers le but par le chemin le plus court
        objectif = "B1" if jeton_du_joueur == 0 else "B2"
        position_stratégique = self.avancer_vers_le_but(
            graphe, jeton_du_joueur, objectif
        )

        # Déplacements possibles, avec priorité au chemin stratégique
        déplacements_admissibles = self.déplacements_admissibles(
            graphe, jeton_du_joueur
        )
        déplacements_triés = sorted(
            [("D", list(pos)) for pos in déplacements_admissibles],
            key=lambda coup: coup[1] != position_stratégique,
        )

        # Ajouter ensuite les murs à tester
        murs = []
        config_murs = {
            "MH": (range(1, 9), range(2, 10)),
            "MV": (range(2, 10), range(1, 9)),
        }
        # Filtrage rapide des murs, sans vérifier l'enfermement
        # pour fin de performance (vérification faite avec MiniMax :
        # ils seront ignorés s'ils sont invalides)
        for orientation, (x_range, y_range) in config_murs.items():
            for x in x_range:
                for y in y_range:
                    if self.position_du_mur_déjà_occupée([x, y], orientation):
                        continue
                    murs.append((orientation, [x, y]))

        return list(déplacements_triés + murs)

    def évaluer_la_position(self, jeton_maximisant):
        """Évalue la position actuelle du jeu pour le joueur maximisant.


        Args:
            jeton_maximisant (int): L'indice du joueur_maximisant pour rapidement itérer.

        Returns:
            int: Le score évalué de la position.
        """
        graphe = self.graphe_actuel()

        # Distance au but
        distance_joueur = self.distance_au_but(
            graphe, jeton_maximisant)
        distance_adversaire = self.distance_au_but(
            graphe, 1 - jeton_maximisant)

        # Murs restants
        murs_joueur = self.joueurs[jeton_maximisant]["murs"]
        murs_adversaire = self.joueurs[1 - jeton_maximisant]["murs"]

        # Mobilité
        mobilité_joueur = len(self.déplacements_admissibles(
            graphe, jeton_maximisant))
        mobilité_adversaire = len(self.déplacements_admissibles(
            graphe, 1 - jeton_maximisant))

        # Phase de jeu selon le tour
        if self.tour <= 15:  # début
            poids_distance, poids_murs, poids_mobilité = 500, 100, 50
        elif self.tour <= 30:  # milieu
            poids_distance, poids_murs, poids_mobilité = 1000, 50, 20
        else:  # fin
            poids_distance, poids_murs, poids_mobilité = 2000, 10, 5

        # Scores pondérés
        score_distance = (distance_adversaire - distance_joueur) * poids_distance
        score_murs = (murs_joueur - murs_adversaire) * poids_murs
        score_mobilité = (mobilité_joueur - mobilité_adversaire) * poids_mobilité

        return score_distance + score_murs + score_mobilité


# ============================================================
# SECTION : INTERPRÉTEUR
# ============================================================


def interpréter_la_ligne_de_commande():
    """Génère un interpréteur de commande.

    Returns:
        Namespace: Un objet Namespace tel que retourné par parser.parse_args().
                   Cette objet aura l'attribut «idul» représentant l'idul du joueur.
    """
    parser = argparse.ArgumentParser(prog="main.py", description="Quoridor")
    parser.add_argument(
        "-a", "--automatique", action="store_true", help="Activer le mode automatique."
    )
    parser.add_argument(
        "-x", "--graphique", action="store_true", help="Activer le mode graphique."
    )
    parser.add_argument("idul", help="IDUL du joueur")
    return parser.parse_args()
