"""Module de la classe QuoridorX

Classe:
    * InputZone - Zone de saisie intégrée dans la fenêtre Turtle.
    * QuoridorX - Interface graphique Turtle pour le jeu Quoridor.
"""

import turtle
import tkinter as tk
from quoridor import Quoridor
from quoridor_error import QuoridorError


class InputZone:
    """Encapsule la zone de saisie intégrée dans la fenêtre Turtle."""

    def __init__(self, root, palette, font):
        self.validated = tk.BooleanVar(value=False)
        self.var = tk.StringVar()

        # Frame principale
        self.frame = tk.Frame(root, bg=palette["fond"])
        self.frame.pack(side=tk.BOTTOM, fill=tk.X)

        # Label du prompt
        self.label = tk.Label(
            self.frame,
            text="",
            bg=palette["fond"],
            fg=palette["texte"],
            font=(font, 12),
            anchor="w",
            justify="left",
        )
        self.label.pack(side=tk.LEFT, padx=10, pady=8, expand=True, fill=tk.X)

        # Champ de saisie
        self.entry = tk.Entry(
            self.frame,
            textvariable=self.var,
            font=(font, 12),
        )
        self.entry.pack(side=tk.LEFT, padx=10, pady=8)

        # Bouton OK
        self.button = tk.Button(
            self.frame,
            text="OK",
            font=(font, 11),
            command=self._validate,
        )
        self.button.pack(side=tk.RIGHT, padx=10, pady=8)

        # Validation par Entrée
        self.entry.bind("<Return>", lambda event: self._validate())

    def _validate(self):
        self.validated.set(True)

    def ask(self, prompt):
        """Affiche un prompt et attend la validation."""
        self.label.config(text=prompt)
        self.var.set("")
        self.entry.focus_set()

        self.validated.set(False)
        self.frame.winfo_toplevel().wait_variable(self.validated)

        text = self.var.get().strip()
        return text if text else None

    def hide(self):
        """Masque complètement la zone de saisie."""
        self.frame.pack_forget()


class QuoridorX(Quoridor):
    """Interface graphique Turtle pour le jeu Quoridor."""

    # ========== Constantes graphiques ==========
    CASE_TAILLE = 50  # Taille d'une case
    ESPACE = 10  # Espace entre cases (pour murs)
    PAS = CASE_TAILLE + ESPACE  # Passer d'une case à l'autre

    PALETTE = {
        "case": "#d4a276",
        "joueurs": ["#ede0d4", "#603808"],
        "mur": "#8b5e34",
        "fond": "#f0d9b5",
        "texte": "#8b5e34",
        "ombre": "#a16d4b",
    }

    POLICE_TEXTE = "Outfit"

    # Calcul de l'origine pour centrer le damier
    LARGEUR_TOTALE = (9 * CASE_TAILLE) + (8 * ESPACE)
    ORIGINE_X = ORIGINE_Y = -(LARGEUR_TOTALE // 2)

    def __init__(self, joueurs, murs=None, tour=1, automatique=False):
        """Constructeur de la classe QuoridorX.

        Initialise l'interface graphique Turtle et les attributs du jeu par l'entremise
        du constructeur de la classe parente Quoridor.
        """
        super().__init__(joueurs, murs, tour)
        # Configuration de Turtle
        self.fenêtre = turtle.Screen()
        self.fenêtre.title("QuoridorX - Partie en cours")
        self.tk_root = self.fenêtre._root  # fenêtre Tkinter sous-jacente
        self.tk_root.attributes("-topmost", True)
        self.fenêtre.setup(width=1000, height=800)
        self.fenêtre.bgcolor(self.PALETTE["fond"])
        self.fenêtre.tracer(0)  # Affichage instantané
        self.crayon = turtle.Turtle()
        self.crayon.hideturtle()
        self.crayon.speed(0)
        self.crayon.penup()
        if not automatique:
            self.input_zone = InputZone(self.tk_root, self.PALETTE, self.POLICE_TEXTE)
        else:
            self.input_zone = None

    # ============================================================
    # SECTION : MÉTHODE PRINCIPALE
    # ============================================================

    def afficher(self):
        """Dessine l'état actuel du damier dans la fenêtre Turtle."""
        self.crayon.clear()

        # Damier
        self.dessiner_le_damier()

        # Infos joueurs
        for i, joueur in enumerate(self.joueurs):
            self.dessiner_infos_joueur(joueur, i)

        # Tour actuel
        self.dessiner_tour_actuel(self.tour)

        # Joueurs
        for i, joueur in enumerate(self.joueurs):
            x, y = joueur["position"]
            nom = joueur["nom"]
            couleur = self.PALETTE["joueurs"][i]
            self.dessiner_un_joueur(x, y, couleur, nom)

        # Murs
        for x, y in self.murs["horizontaux"]:
            self.dessiner_un_mur(x, y, "horizontal")
        for x, y in self.murs["verticaux"]:
            self.dessiner_un_mur(x, y, "vertical")

        self.fenêtre.update()

    def sélectionner_un_coup(self, joueur):
        """Récupère le coup du joueur via la zone de saisie intégrée."""
        message_erreur = ""

        while True:
            prompt_coup = (
                f"ATTENTION : {message_erreur}\n\nType de coup ('D', 'MH', 'MV') :"
                if message_erreur
                else "Quel coup voulez-vous jouer? ('D', 'MH', 'MV') :"
            )

            # 1. Type de coup
            coup_str = self.demander_texte(prompt_coup)
            if coup_str is None:
                message_erreur = (
                    "Vous ne pouvez pas passer votre tour. Choisissez un coup."
                )
                continue
            coup = coup_str.strip()

            # 2. Position
            position_str = self.demander_texte(
                f"Coup sélectionné : {coup}\nDonnez la position ('x, y') :"
            )
            if position_str is None:
                message_erreur = "Saisie annulée. Veuillez recommencer la procédure."
                continue

            try:
                position = [int(coord.strip()) for coord in position_str.split(",")]
            except ValueError:
                message_erreur = "Format de position invalide, utilisez 'x, y'."
                continue

            # 3. Validation du coup via une copie de la partie
            try:
                copie = Quoridor(**self.état_partie())
                copie.appliquer_un_coup(joueur, coup, position)
                return coup, position
            except QuoridorError as erreur:
                message_erreur = str(erreur)

    # ============================================================
    # SECTION : MÉTHODES UTILITAIRES
    # ============================================================

    def fenêtre_ouverte(self):
        """Regarde si la fenêtre est encore ouverte."""
        try:
            self.fenêtre.update()
            return True
        except turtle.Terminator:
            return False

    def demander_texte(self, prompt):
        """Récupère une saisie texte via la boîte de dialogue intégrée."""
        return self.input_zone.ask(prompt)

    def afficher_le_gagnant(self, gagnant):
        """Affiche le gagnant centré en haut du damier."""
        # Position centrée au-dessus du damier
        centre_x = self.ORIGINE_X + self.LARGEUR_TOTALE // 2
        centre_y = self.ORIGINE_Y + self.LARGEUR_TOTALE + 25

        self.crayon.goto(centre_x, centre_y)
        self.crayon.color(self.PALETTE["texte"])
        self.crayon.write(
            f"Le gagnant est {gagnant} !",
            align="center",
            font=(self.POLICE_TEXTE, 20, "bold"),
        )
        self.fenêtre.update()
        self.fenêtre.title("QuoridorX - Partie terminée")
        if self.input_zone:
            self.input_zone.hide()  # Masquer la zone de saisie

    def dessiner_le_damier(self):
        """Dessine le plateau fixe (cases + légendes)."""
        for x in range(1, 10):
            for y in range(1, 10):
                self.dessiner_une_case(x, y)
        self.dessiner_les_légendes()

    def dessiner_infos_joueur(self, joueur, jeton_du_joueur):
        """Dessine les infos d'un joueur à droite du damier."""
        base_x = self.ORIGINE_X + self.LARGEUR_TOTALE + 25
        base_y = (
            self.ORIGINE_Y + self.LARGEUR_TOTALE - 25
            if jeton_du_joueur == 1
            else self.ORIGINE_Y + 50
        )

        # Nom du joueur
        self.crayon.goto(base_x, base_y)
        self.crayon.color(self.PALETTE["texte"])
        self.crayon.write(joueur["nom"], font=(self.POLICE_TEXTE, 14, "bold"))

        # Murs restants (Dessin de petits murs)
        largeur, hauteur = 15, 8
        for i in range(joueur["murs"]):
            self.dessiner_un_rectangle(
                (base_x + i * (largeur + 2), base_y - 25),
                (largeur, hauteur),
                self.PALETTE["mur"],
                rayon=2,
            )

        # Distance au but
        coups = self.distance_au_but(self.graphe_actuel(), jeton_du_joueur)
        self.crayon.goto(base_x, base_y - 50)
        self.crayon.color("black")
        self.crayon.write(
            f"Distance au but : {coups}", font=(self.POLICE_TEXTE, 12, "normal")
        )

    def dessiner_tour_actuel(self, tour):
        """Dessine le tour actuel à droite du damier."""
        base_x = self.ORIGINE_X + self.LARGEUR_TOTALE + 25
        base_y = self.ORIGINE_Y + self.LARGEUR_TOTALE // 2
        self.crayon.goto(base_x, base_y)
        self.crayon.color(self.PALETTE["texte"])
        self.crayon.write("Tour actuel : ", font=(self.POLICE_TEXTE, 14, "normal"))

        self.crayon.goto(base_x + 115, base_y)
        self.crayon.color("black")
        self.crayon.write(str(tour), font=(self.POLICE_TEXTE, 16, "bold"))

    def convertir_coordonnée(self, x, y):
        """Convertit une coordonnée logique (1-9) en pixel Turtle."""
        return (
            self.ORIGINE_X + (x - 1) * self.PAS,
            self.ORIGINE_Y + (y - 1) * self.PAS,
        )

    def dessiner_un_rectangle(self, position, taille, couleur, rayon=8):
        """Dessine un rectangle plein."""
        x, y = position
        largeur, hauteur = taille
        self.crayon.goto(x + rayon, y)
        self.crayon.color(couleur)
        self.crayon.begin_fill()
        for _ in range(2):
            self.crayon.forward(largeur - 2 * rayon)
            self.crayon.circle(rayon, 90, steps=50)
            self.crayon.forward(hauteur - 2 * rayon)
            self.crayon.circle(rayon, 90, steps=50)
        self.crayon.end_fill()

    def dessiner_une_case(self, x, y):
        """Dessine une case du damier."""
        px, py = self.convertir_coordonnée(x, y)
        self.dessiner_un_rectangle(
            (px + 2, py - 2),
            (self.CASE_TAILLE, self.CASE_TAILLE),
            self.PALETTE["ombre"],
        )
        self.dessiner_un_rectangle(
            (px, py), (self.CASE_TAILLE, self.CASE_TAILLE), self.PALETTE["case"]
        )

    def dessiner_les_légendes(self):
        """Dessine les légendes des axes autour du damier."""
        # Bas
        for x in range(1, 10):
            px, py = self.convertir_coordonnée(x, 1)
            self.crayon.goto(px + self.CASE_TAILLE // 2, py - 25)
            self.crayon.color(self.PALETTE["texte"])
            self.crayon.write(
                str(x), align="center", font=(self.POLICE_TEXTE, 12, "bold")
            )
        # Gauche
        for y in range(1, 10):
            px, py = self.convertir_coordonnée(1, y)
            self.crayon.goto(px - 15, py + self.CASE_TAILLE // 2 - 10)
            self.crayon.color(self.PALETTE["texte"])
            self.crayon.write(
                str(y), align="center", font=(self.POLICE_TEXTE, 12, "bold")
            )

    def dessiner_un_joueur(self, x, y, couleur, nom):
        """Dessine un joueur (cercle centré dans la case)."""
        px, py = self.convertir_coordonnée(x, y)
        centre_x = px + self.CASE_TAILLE // 2
        centre_y = py + self.CASE_TAILLE // 2

        self.crayon.goto(centre_x, centre_y)
        self.crayon.dot(self.CASE_TAILLE - 10, couleur)
        # Première lettre du nom au centre du cercle
        self.crayon.goto(centre_x + 1.5, centre_y - 10)
        self.crayon.color("white")
        self.crayon.write(
            nom[0].upper(),
            align="center",
            font=(self.POLICE_TEXTE, 12, "bold"),
        )

    def dessiner_un_mur(self, x, y, orientation):
        """Dessine un mur horizontal ou vertical.

        Args:
            x (int): Coordonnée x logique.
            y (int): Coordonnée y logique.
            orientation (str): "horizontal" ou "vertical".
        """
        px, py = self.convertir_coordonnée(x, y)
        if orientation == "horizontal":
            mur_x, mur_y = px, py - self.ESPACE
            largeur = (2 * self.CASE_TAILLE) + self.ESPACE
            hauteur = self.ESPACE
        else:  # vertical
            mur_x, mur_y = px - self.ESPACE, py
            largeur = self.ESPACE
            hauteur = (2 * self.CASE_TAILLE) + self.ESPACE

        self.dessiner_un_rectangle(
            (mur_x, mur_y), (largeur, hauteur), self.PALETTE["mur"]
        )
