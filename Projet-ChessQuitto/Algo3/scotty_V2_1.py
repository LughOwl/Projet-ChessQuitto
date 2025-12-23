from typing import List, Tuple, Optional, Union
import copy
import random

# Définition des constantes pour les couleurs et la taille du plateau
BLANC = "blanc"
NOIR = "noir"
TAILLE = 4

# Valeurs attribuées à chaque type de pièce pour l'évaluation
VALEURS = {
    "reine-roi": 9,
    "tour": 4,
    "fou": 2,
    "cavalier": 3
}

DISPLAY_NOIRE = {"reine-roi": "♚",
                 "tour": "♜",
                 "fou": "♝",
                 "cavalier": "♞"}

DISPLAY_BLANC = {"reine-roi": "♔",
                 "tour": "♖",
                 "fou": "♗",
                 "cavalier": "♘"}

# Ordre dans lequel les pièces sont placées pendant la phase de placement
ORDRE_PLACEMENT = ["tour", "fou", "cavalier", "reine"]

PROFONDEUR_PLACEMENT = 40
PROFONDEUR_JEU = 5


# Classe représentant une pièce (reine, tour, fou, cavalier)
class Piece:
    def __init__(self, nom: str, couleur: str, position: Tuple[int, int]):
        self.nom = nom
        self.couleur = couleur
        self.position = position
        self.vivante = True

    # Retourne tous les déplacements valides pour cette pièce selon ses règles
    def get_deplacements_possibles(self, plateau: 'Plateau') -> List[Tuple[int, int]]:
        x, y = self.position
        directions = []
        if self.nom == "tour":
            directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        elif self.nom == "fou":
            directions = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
        elif self.nom == "reine-roi":
            return [(x + dx, y + dy) for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1),
                                                    (1, 1), (1, -1),
                                                    (-1, 1), (-1, -1)] if
                    plateau.case_valide(x + dx, y + dy, self.couleur)]
        elif self.nom == "cavalier":
            return [(x + dx, y + dy) for dx, dy in [
                (1, 2), (2, 1), (2, -1), (1, -2),
                (-1, -2), (-2, -1), (-2, 1), (-1, 2)
            ] if plateau.case_valide(x + dx, y + dy, self.couleur)]

        deplacements = []
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            while 0 <= nx < TAILLE and 0 <= ny < TAILLE:
                if not plateau.est_occupee(nx, ny):
                    deplacements.append((nx, ny))
                elif plateau.get_piece(nx, ny).couleur != self.couleur:
                    deplacements.append((nx, ny))
                    break
                else:
                    break
                nx += dx
                ny += dy
        return deplacements


class Plateau:
    def __init__(self):
        self.pieces: List[Piece] = []

    def copie(self) -> 'Plateau':
        return copy.deepcopy(self)

    def get_piece(self, x: int, y: int) -> Optional[Piece]:
        for p in self.pieces:
            if p.vivante and p.position == (x, y):
                return p
        return None

    def est_occupee(self, x: int, y: int) -> bool:
        return any(p.vivante and p.position == (x, y) for p in self.pieces)

    def case_valide(self, x: int, y: int, couleur: str) -> bool:
        return 0 <= x < TAILLE and 0 <= y < TAILLE and (
                not self.est_occupee(x, y) or self.get_piece(x, y).couleur != couleur
        )

    def placer_piece(self, nom: str, couleur: str, position: Tuple[int, int]) -> bool:
        if not self.est_occupee(*position):
            self.pieces.append(Piece(nom, couleur, position))
            return True
        return False

    def deplacer_piece(self, piece: Piece, dest: Tuple[int, int]) -> bool:
        cible = self.get_piece(*dest)
        capture = False
        if cible:
            cible.vivante = False
            capture = True
        piece.position = dest
        return capture

    def afficher(self):
        print("A  B  C  D")
        grille = [["__" for i in range(TAILLE)] for j in range(TAILLE)]

        for p in self.pieces:
            x, y = p.position
            if p.couleur == NOIR:
                grille[y][x] = DISPLAY_NOIRE.get(p.nom, 0)
            if p.couleur == BLANC:
                grille[y][x] = DISPLAY_BLANC.get(p.nom, 0)

        ind = 4
        for i in reversed(grille):
            print(" ".join(i), end=" ")
            print(ind)

            ind -= 1
        print()

    def deplacer_piece(self, piece: Piece, dest: Tuple[int, int]) -> bool:
        cible = self.get_piece(*dest)
        capture = False
        if cible:
            cible.vivante = False
            capture = True
        piece.position = dest
        return capture

    def evaluation_placement(self, couleurIA: str) -> float:
        centre = {(1, 2), (2, 2), (1, 1), (2, 1)}

        score_centre = 0
        score_securite_roi = 0
        score_mobilite = 0
        score_danger = 0
        score_offensif = 0
        posibilite_echec = 0

        piece_IA = [p for p in self.pieces if p.couleur == couleurIA and p.vivante]
        piece_Humain = [p for p in self.pieces if p.couleur != couleurIA and p.vivante]
        mon_roi = next((r for r in piece_IA if r.nom == "reine-roi"), None)
        roi_adverse = next((r for r in piece_Humain if r.nom == "reine-roi"), None)
        for p_IA in piece_IA:
            deplacements = p_IA.get_deplacements_possibles(self)
            for emp in deplacements:
                plateau2 = self.copie()
                plateau2.pieces = [p for p in self.pieces if p.nom != p_IA.nom or p.couleur != couleurIA]
                new_piece = Piece(p_IA.nom, couleurIA, emp)
                if roi_adverse and roi_adverse.position in new_piece.get_deplacements_possibles(plateau2):
                    posibilite_echec += 6

            # Bonus si pièce au centre
            if p_IA.position in centre:
                score_centre += len(deplacements)

            # Mobilité générale
            score_mobilite += len(deplacements)

            # Sécurité du roi :
            if mon_roi and p_IA != mon_roi:
                if p_IA.position in mon_roi.get_deplacements_possibles(self):
                    score_securite_roi += len(deplacements)

            # Évaluation du danger et de l’offensive
            piece_danger = 0
            piece_offensive = 0

            for p_H in piece_Humain:

                if p_IA in p_H.get_deplacements_possibles(self):
                    piece_danger = max(piece_danger, VALEURS.get(p_IA.nom, 0))

                if p_H in deplacements:
                    piece_offensive = max(piece_offensive, VALEURS.get(p_H.nom, 0))

            score_danger -= piece_danger
            score_offensif += piece_offensive

        for p_H in piece_Humain:

            deplacements = p_H.get_deplacements_possibles(self)
            for emp in deplacements:
                plateau2 = self.copie()
                plateau2.pieces = [p for p in self.pieces if p.nom != p_H.nom or p.couleur != couleurHumain]
                new_piece = Piece(p_H.nom, couleurHumain, emp)
                if mon_roi and mon_roi.position in new_piece.get_deplacements_possibles(plateau2):
                    posibilite_echec -= 6

        # Pondérations ajustées
        total_score = (
                0.2 * score_mobilite +
                0.25 * posibilite_echec +
                0.2 * score_securite_roi +
                0.1 * score_offensif +
                0.15 * score_danger +
                0.1 * score_centre
        )

        return total_score


##############################


"""

def valMax_placement(plateau: Plateau,
                     mainJoueurR: List[str],
                     mainJoueurH: List[str],
                     couleurIA: str,
                     couleurHumain: str,
                        profondeur: int = 0,
                     alpha: float = float('-inf'),
                     beta: float = float('inf')
                    ) -> Tuple[str, float, Union[Tuple[int,int], str]]:



    # Critère d'arrêt
    if len(plateau.pieces) == 8 or profondeur >= PROFONDEUR_PLACEMENT:
        return "r", plateau.evaluation_placement(couleurIA), "r"

    pieceMax = None
    emplacementMax = None
    valeurMax = float('-inf')
    hand = mainjoueurR
    # Chercher le roi adverse pour restriction
    roi_adverse = [r for r in plateau.pieces if r.nom == "reine-roi" and r.couleur == couleurHumain]

    for p in hand:
        for i in range(4):
            for j in range(4):
                if plateau.est_occupee(i, j):
                    continue
                plateau2 = copy.deepcopy(plateau)
                pieceposer = Piece(p, couleurIA, (i, j))

                # Empêcher le roi ennemi d'être capturé
                if roi_adverse and roi_adverse[0].position in pieceposer.get_deplacements_possibles(plateau2):
                    continue

                plateau2.placer_piece(p, couleurIA, (i, j))
                _, val, _ = valMin_placement(plateau2,
                                             [pi for pi in hand if pi != p],
                                             mainJoueurH,
                                             couleurIA,
                                             couleurHumain,
                                             profondeur + 1,
                                             alpha,
                                             beta)

                if val > valeurMax:
                    valeurMax = val
                    pieceMax = p
                    emplacementMax = (i, j)

                # Mise à jour de alpha
                alpha = max(alpha, valeurMax)
                # Coupure beta
                if beta <= alpha:
                    return pieceMax, valeurMax, emplacementMax

    return pieceMax, valeurMax, emplacementMax



def valMin_placement(plateau: Plateau,
                     mainJoueurR: List[str],
                     mainJoueurH: List[str],

                     couleurIA: str,
                     couleurHumain: str,
                     profondeur: int = 0,
                     alpha: float = float('-inf'),
                     beta: float = float('inf')
                    ) -> Tuple[str, float, Union[Tuple[int,int], str]]:


    if len(plateau.pieces) == 8 or profondeur >= PROFONDEUR_PLACEMENT:
        return "r", plateau.evaluation_placement(couleurIA), "r"

    pieceMin = None
    emplacementMin = None
    valeurMin = float('inf')
    hand = mainJoueurH
    roi_adverse = [r for r in plateau.pieces if r.nom == "reine-roi" and r.couleur == couleurIA]

    for p in hand:
        for i in range(4):
            for j in range(4):
                if plateau.est_occupee(i, j):
                    continue
                plateau2 = copy.deepcopy(plateau)
                pieceposer = Piece(p, couleurHumain, (i, j))

                # Empêcher le roi ennemi d'être capturé
                if roi_adverse != [] and roi_adverse[0].position in pieceposer.get_deplacements_possibles(plateau2):
                    continue

                plateau2.placer_piece(p, BLANC, (i, j))
                _, val, _ = valMax_placement(plateau2, mainJoueurR,
                                             [pi for pi in hand if pi != p],

                                             couleurIA,
                                             couleurHumain,
                                             profondeur + 1,
                                             alpha, beta)

                if val < valeurMin:
                    valeurMin = val
                    pieceMin = p
                    emplacementMin = (i, j)

                # Mise à jour de beta
                beta = min(beta, valeurMin)
                # Coupure alpha
                if beta <= alpha:
                    return pieceMin, valeurMin, emplacementMin

    return pieceMin, valeurMin, emplacementMin
"""

##############################

jeu = Plateau()

mainjoueurR = [
    "reine-roi",
    "tour",
    "cavalier",
    "fou"

]
mainjoueurH = [
    "reine-roi",
    "tour",
    "cavalier",
    "fou"

]

print("0 : Noir")
print("1 : Blanc")
choiceColor = int(input("choix de la couleur : "))
if (choiceColor == 0):
    couleurHumain = NOIR
    couleurIA = BLANC
else:
    couleurHumain = BLANC
    couleurIA = NOIR

x_rand = random.choice([0, 3])
y_rand = random.choice([0, 3])

jeu.placer_piece("reine-roi", couleurIA, (x_rand, y_rand))
mainjoueurR.remove("reine-roi")

jeu.afficher()
while len(mainjoueurH) != 0:

    for ph in mainjoueurH:
        print(ph, ":", mainjoueurH.index(ph), end=", ")
    print()
    choicePiece = int(input("veulliez choisir une piece : "))
    choicePiece_str = mainjoueurH[choicePiece]
    choice_x_str = str(input("choisir colonne: "))
    if choice_x_str == "A":
        choice_x = 0
    elif choice_x_str == "B":
        choice_x = 1
    elif choice_x_str == "C":
        choice_x = 2
    elif choice_x_str == "D":
        choice_x = 3

    choice_y_int = int(input("choisir ligne: "))

    choice_y = choice_y_int - 1

    roi_Ia = [r for r in jeu.pieces if r.nom == "reine-roi" and r.couleur == couleurIA]

    jeu.placer_piece(choicePiece_str, couleurHumain, (choice_x, choice_y))

    if (roi_Ia != [] and roi_Ia[0].position in jeu.get_piece(choice_x, choice_y).get_deplacements_possibles(jeu)):
        print("vous ne pouvez pas mettre une piece en position d echec pour l adversaire dans la phase de placement.")
        continue

    mainjoueurH.remove(choicePiece_str)
    jeu.afficher()

    if mainjoueurR != []:
        print("Calcul en cours .....")

        roi_adverse = [r for r in jeu.pieces if r.nom == "reine-roi" and r.couleur == couleurHumain]
        eval_max = float("-inf")
        for i in range(TAILLE):
            for j in range(TAILLE):

                if (not jeu.est_occupee(i, j)):
                    for p in mainjoueurR:
                        plateau2 = jeu.copie()
                        new_piece = Piece(p, couleurIA, (i, j))
                        if (roi_adverse != [] and roi_adverse[0].position in new_piece.get_deplacements_possibles(
                                plateau2)):
                            continue
                        plateau2.placer_piece(p, couleurIA, (i, j))

                        if plateau2.evaluation_placement(couleurIA) >= eval_max:
                            eval_max = plateau2.evaluation_placement(couleurIA)
                            piece_max = p
                            emplacementMax = (i, j)

        mainjoueurR.remove(piece_max)

        jeu.placer_piece(piece_max, couleurIA, emplacementMax)
        jeu.afficher()

print("fin de la phase de placement")














