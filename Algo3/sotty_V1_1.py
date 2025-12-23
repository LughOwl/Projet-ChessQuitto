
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
    def get_piece_nom(self,nom:str,couleur: str) -> Piece:
        for p in self.pieces :

            if p.nom == nom and p.vivante and p.couleur == couleur:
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

    def est_echec(self, couleur: str) -> bool:
        adv = [a for a in self.pieces if a.couleur != couleur and a.vivante]
        roi = next((r for r in self.pieces if r.nom == "reine-roi" and r.couleur == couleur and r.vivante) , None )
        if(roi is None):
            return False
        for p in adv:
            if roi.position in p.get_deplacements_possibles(self):
                return True
        return False

    def est_echec_math(self ,couleur: str)-> bool:

        roi = next((r for r in self.pieces if r.nom == "reine-roi" and r.couleur == couleur and r.vivante), None)
        danger = 0
        adv = [a for a in self.pieces if a.couleur != couleur and a.vivante]
        if (roi is None):
            return False
        if not self.est_echec(couleur):
            return False
        nb_echec = 0
        for emp in roi.get_deplacements_possibles(self):
            plateau2 = self.copie()
            plateau2.deplacer_piece(roi.position, emp)
            if(plateau2.est_echec(couleur)):
                nb_echec += 1



        return len(roi.get_deplacements_possibles(self)) == nb_echec

    def ponderation_echec_2coups(self, couleur: str) -> bool:
        roi = next((p for p in self.pieces if p.nom == "reine-roi" and p.couleur == couleur and p.vivante), None)
        if roi is None:
            return 0

        adversaires = [p for p in self.pieces if p.couleur != couleur and p.vivante]
        menace_count = 0

        for piece in adversaires:
            deplacements1 = piece.get_deplacements_possibles(self)
            if not deplacements1:
                continue

            for cible1 in deplacements1:
                nouveau_plateau = self.copie()
                nouveau_plateau.deplacer_piece(piece.position, cible1)

                moved_piece = nouveau_plateau.get_piece(*cible1)
                if moved_piece is None:
                    continue

                attaques = moved_piece.get_deplacements_possibles(nouveau_plateau)
                if roi.position in attaques:
                    menace_count += 6
                    break

        return menace_count

    def afficher(self):
        print("A  B  C  D")
        grille = [["__" for i in range(TAILLE)] for j in range(TAILLE)]


        for p in self.pieces:
            if not p.vivante:
                continue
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




    def deplacer_piece(self, depart : Tuple[int,int], dest: Tuple[int, int]) -> bool:
        piece = self.get_piece(*depart)
        cible = self.get_piece(*dest)
        if piece is None:
            return False

        capture = False
        if cible and cible.vivante and cible.couleur != piece.couleur:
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


            if p_IA.position in centre:
                score_centre += len(deplacements)

            score_mobilite += len(deplacements)

            if mon_roi and p_IA != mon_roi:
                if p_IA.position in mon_roi.get_deplacements_possibles(self):
                    score_securite_roi += len(deplacements)

            piece_danger = 0
            piece_offensive = 0

            for p_H in piece_Humain:

                if p_IA in p_H.get_deplacements_possibles(self):
                    piece_danger = max(piece_danger, VALEURS.get(p_IA.nom, 0))

                if p_H in deplacements:
                    piece_offensive = max(piece_offensive, VALEURS.get(p_H.nom, 0))

            score_danger -= piece_danger
            score_offensif += piece_offensive

        posibilite_echec = self.ponderation_echec_2coups(piece_Humain[0].couleur)-self.ponderation_echec_2coups(couleurIA)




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

    def evaluation_deplacement(self, couleurIA: str) -> float:

        mat_IA = sum(VALEURS[p.nom] for p in self.pieces if p.couleur == couleurIA and p.vivante)
        mat_adv = sum(VALEURS[p.nom] for p in self.pieces if p.couleur != couleurIA and p.vivante)
        score_danger = 0
        score_offensive = 0

        echec_Humain = 0
        defense_roi = 0
        posibilite_echec = 0


        piece_IA = [ p for p in self.pieces if p.couleur == couleurIA  and p.vivante]
        piece_Humain = [p for p in self.pieces if p.couleur != couleurIA and p.vivante]
        roi_IA = next((p for p in self.pieces if p.couleur == couleurIA and p.nom == "reine-roi" and p.vivante), None)
        roi_Humain = next((p for p in self.pieces if p.couleur != couleurIA and p.nom == "reine-roi" and p.vivante), None)

        piece_danger = 0
        piece_offensive = 0

        if not roi_IA:
            return float("-inf")
        if not roi_Humain:
            return float("inf")



        if self.est_echec_math(roi_Humain.couleur) :
            return float("inf")
        if self.est_echec_math(couleurIA) or self.est_echec(couleurIA):
            return float("-inf")

        if self.est_echec(couleurIA):
            echec_Humain += 100


        for p_IA in piece_IA:

            for p_H in piece_Humain:

                if p_IA in p_H.get_deplacements_possibles(self):
                    piece_danger = max(piece_danger, VALEURS.get(p_IA.nom, 0))

                if p_H in p_IA.get_deplacements_possibles(self):
                    piece_offensive = max(piece_offensive, VALEURS.get(p_H.nom, 0))

            score_danger -= piece_danger
            score_offensive += piece_offensive




        for emp in roi_IA.get_deplacements_possibles(self):
            x,y = emp
            if self.get_piece(x,y) is not None and self.get_piece(x,y).couleur == couleurIA:
                defense_roi += len(self.get_piece(x,y))

        mat_diff = mat_IA - mat_adv
        posibilite_echec = self.ponderation_echec_2coups(piece_Humain[0].couleur)- self.ponderation_echec_2coups(couleurIA)

        return ( mat_diff + posibilite_echec +defense_roi +score_offensive+score_offensive+echec_Humain )








##############################


def valMax_deplacement(plateau: Plateau,
                       piece_vivante_Ia: List[str],
                       piece_vivante_Humain: List[str],
                       couleurIA: str,
                       couleurHumain: str,
                       mouvmenent_sansprise: int = 0,
                       profondeur: int = 0,
                       alpha: float = float('-inf'),
                       beta: float = float('inf')
                       ) -> Tuple[str, float, Union[Tuple[int, int], str]]:
    if mouvmenent_sansprise >= 5 or plateau.est_echec_math(couleurIA) or plateau.est_echec_math(
            couleurHumain) or piece_vivante_Humain == [] or piece_vivante_Ia == [] or profondeur >= PROFONDEUR_JEU:
        return "r", plateau.evaluation_deplacement(couleurIA), "r"

    pieceMax = None
    emplacementMax = None
    valeurMax = float('-inf')
    roi = next((r for r in plateau.pieces if r.nom == "reine-roi" and r.couleur == couleurIA and r.vivante), None)

    if plateau.est_echec(couleurIA) and not plateau.est_echec_math(couleurIA):

        for emp in roi.get_deplacements_possibles(plateau):
            valide = True
            for adv in piece_vivante_Humain:
                plateau2 = plateau.copie()
                plateau2.deplacer_piece(roi.position, emp)
                if plateau2.get_piece_nom(adv, couleurHumain) is not None and emp in plateau2.get_piece_nom(adv, couleurHumain).get_deplacements_possibles(plateau2):
                    valide = False
                    break

            if not valide:
                continue

            plateau2 = plateau.copie()
            defunt = plateau2.get_piece(*emp)
            if plateau2.deplacer_piece(roi.position, emp):
                _1, val, _2 = valMin_deplacement(plateau2, [p.nom for p in plateau2.pieces if
                                                            p.couleur == couleurIA and p.vivante],
                                                 [p.nom for p in plateau2.pieces if
                                                  p.couleur == couleurHumain and p.vivante],
                                                 couleurIA,
                                                 couleurHumain,
                                                 mouvmenent_sansprise, profondeur + 1, alpha, beta)
                val += VALEURS.get(defunt.nom, 0)
            else:
                _1, val, _2 = valMin_deplacement(plateau2, [p.nom for p in plateau2.pieces if
                                                            p.couleur == couleurIA and p.vivante],
                                                 [p.nom for p in plateau2.pieces if
                                                  p.couleur == couleurHumain and p.vivante],
                                                 couleurIA,
                                                 couleurHumain,
                                                 mouvmenent_sansprise + 1, profondeur + 1, alpha, beta)
            if val >= valeurMax:
                valeurMax = val
                emplacementMax = emp
                pieceMax = roi

            alpha = max(alpha, valeurMax)
            if beta <= alpha:
                return pieceMax, valeurMax, emplacementMax
        return pieceMax, valeurMax, emplacementMax

    for p in piece_vivante_Ia:

        for emp in plateau.get_piece_nom(p, couleurIA).get_deplacements_possibles(plateau):

            plateau2 = plateau.copie()
            defunt = plateau2.get_piece(*emp)
            if plateau2.deplacer_piece(plateau.get_piece_nom(p, couleurIA).position, emp):

                _1, val, _2 = valMin_deplacement(plateau2, [p.nom for p in plateau2.pieces if
                                                            p.couleur == couleurIA and p.vivante],
                                                 [p.nom for p in plateau2.pieces if
                                                  p.couleur == couleurHumain and p.vivante],
                                                 couleurIA,
                                                 couleurHumain,
                                                 mouvmenent_sansprise, profondeur + 1, alpha, beta)
                val += VALEURS.get(defunt.nom, 0)
            else:
                _1, val, _2 = valMin_deplacement(plateau2, [p.nom for p in plateau2.pieces if
                                                            p.couleur == couleurIA and p.vivante],
                                                 [p.nom for p in plateau2.pieces if
                                                  p.couleur == couleurHumain and p.vivante],
                                                 couleurIA,
                                                 couleurHumain,
                                                 mouvmenent_sansprise + 1, profondeur + 1, alpha, beta)
            if val >= valeurMax:
                valeurMax = val
                emplacementMax = emp
                pieceMax = plateau.get_piece_nom(p, couleurIA)

            alpha = max(alpha, valeurMax)
            if beta <= alpha:
                return pieceMax, valeurMax, emplacementMax

    return pieceMax, valeurMax, emplacementMax


def valMin_deplacement(plateau: Plateau,
                       piece_vivante_Ia: List[str],
                       piece_vivante_Humain: List[str],
                       couleurIA: str,
                       couleurHumain: str,
                       mouvmenent_sansprise: int,
                       profondeur: int = 0,
                       alpha: float = float("-inf"),
                       beta: float = float("inf")):
    if mouvmenent_sansprise >= 5 or plateau.est_echec_math(couleurIA) or plateau.est_echec_math(
            couleurHumain) or piece_vivante_Humain == [] or piece_vivante_Ia == [] or profondeur >= PROFONDEUR_JEU:
        return "r", plateau.evaluation_deplacement(couleurIA), "r"

    pieceMin = None
    emplacementMin = None
    valeurMin = float('inf')
    roi = next((r for r in plateau.pieces if r.nom == "reine-roi" and r.couleur == couleurHumain and r.vivante), None)

    if plateau.est_echec(couleurHumain) and not plateau.est_echec_math(couleurHumain):
        for emp in roi.get_deplacements_possibles(plateau):

            valide = True
            for adv in piece_vivante_Ia:
                plateau2 = plateau.copie()
                plateau2.deplacer_piece(roi.position, emp)

                if plateau2.get_piece_nom(adv, couleurIA) is not None and emp in plateau2.get_piece_nom(adv, couleurIA).get_deplacements_possibles(plateau2):
                    valide = False
                    break

            if not valide:
                continue

            plateau2 = plateau.copie()
            defunt = plateau2.get_piece(*emp)
            if plateau2.deplacer_piece(roi.position, emp):
                _1, val, _2 = valMax_deplacement(plateau2, [p.nom for p in plateau2.pieces if
                                                            p.couleur == couleurIA and p.vivante],
                                                 [p.nom for p in plateau2.pieces if
                                                  p.couleur == couleurHumain and p.vivante],
                                                 couleurIA,
                                                 couleurHumain,
                                                 mouvmenent_sansprise, profondeur + 1, alpha, beta)
                val -= VALEURS.get(defunt.nom, 0)
            else:
                _1, val, _2 = valMax_deplacement(plateau2, [p.nom for p in plateau2.pieces if
                                                            p.couleur == couleurIA and p.vivante],
                                                 [p.nom for p in plateau2.pieces if
                                                  p.couleur == couleurHumain and p.vivante],
                                                 couleurIA,
                                                 couleurHumain,
                                                 mouvmenent_sansprise + 1, profondeur + 1, alpha, beta)
            if val <= valeurMin:
                valeurMin = val
                emplacementMin = emp
                pieceMin = roi

            beta = min(beta, valeurMin)
            if beta <= alpha:
                return pieceMin, valeurMin, emplacementMin
        return pieceMin, valeurMin, emplacementMin

    for p in piece_vivante_Humain:

        for emp in plateau.get_piece_nom(p, couleurHumain).get_deplacements_possibles(plateau):

            plateau2 = plateau.copie()
            defunt = plateau2.get_piece(*emp)
            defunt = plateau2.get_piece(*emp)
            if plateau2.deplacer_piece(plateau.get_piece_nom(p, couleurHumain).position, emp):
                _1, val, _2 = valMax_deplacement(plateau2, [p.nom for p in plateau2.pieces if
                                                            p.couleur == couleurIA and p.vivante],
                                                 [p.nom for p in plateau2.pieces if
                                                  p.couleur == couleurHumain and p.vivante],
                                                 couleurIA,
                                                 couleurHumain,
                                                 mouvmenent_sansprise, profondeur + 1, alpha, beta)
                val -= VALEURS.get(defunt.nom, 0)
            else:
                _1, val, _2 = valMax_deplacement(plateau2, [p.nom for p in plateau2.pieces if
                                                            p.couleur == couleurIA and p.vivante],
                                                 [p.nom for p in plateau2.pieces if
                                                  p.couleur == couleurHumain and p.vivante],
                                                 couleurIA,
                                                 couleurHumain,
                                                 mouvmenent_sansprise + 1, profondeur + 1, alpha, beta)
            if val <= valeurMin:
                valeurMin = val
                emplacementMin = emp
                pieceMin = plateau.get_piece_nom(p, couleurHumain)

            beta = min(beta, valeurMin)
            if beta <= alpha:
                return pieceMin, valeurMin, emplacementMin

    return pieceMin, valeurMin, emplacementMin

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

    jeuTest = jeu.copie()
    jeuTest.placer_piece(choicePiece_str, couleurHumain, (choice_x, choice_y))
    if (roi_Ia != [] and roi_Ia[0].position in jeuTest.get_piece(choice_x, choice_y).get_deplacements_possibles(jeuTest)):
        print("vous ne pouvez pas mettre une piece en position d echec pour l adversaire dans la phase de placement.")
        continue

    jeu.placer_piece(choicePiece_str, couleurHumain, (choice_x, choice_y))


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

deplacement_sans_prise = 0
echec_Ia = False
echec_Humain = False

echec_math_Ia = False
echec_math_Humain = False
piece_vivante_Humain = [ p.nom for p in jeu.pieces if p.couleur == couleurHumain and p.vivante ]
piece_vivante_IA = [ p.nom for p in jeu.pieces if p.couleur == couleurIA and p.vivante ]





while not jeu.est_echec_math(couleurHumain) and not jeu.est_echec_math(couleurIA) and deplacement_sans_prise <= 5    :
    print("calcul en cours .....")
    piece_IA,_,dep_IA = valMax_deplacement(jeu, piece_vivante_IA,piece_vivante_Humain,couleurIA,couleurHumain)

    if jeu.deplacer_piece(piece_IA.position,dep_IA):
        print("L ' IA a pris une piece")
    else:
        deplacement_sans_prise += 1

    print("mouvement sans prise :", deplacement_sans_prise,"/ 5")
    jeu.afficher()

    if( jeu.est_echec(couleurHumain) ):
        print("IA : ECHEC !!!!!!!!!")

    if(jeu.est_echec_math(couleurHumain)):
        print("IA: echec et math !!!!!!")
        break

    piece_vivante_Humain = [p.nom for p in jeu.pieces if p.couleur == couleurHumain and p.vivante]

    for p in piece_vivante_Humain:
        print( piece_vivante_Humain.index(p) , " : ", p )



    choix_piece = int(input( "choix pièce à déplacer : "))
    piece_choisi = jeu.get_piece_nom(piece_vivante_Humain[choix_piece], couleurHumain)

    choice_x_str = str(input("choisir colonne: "))
    if choice_x_str == "A":
        choice_x = 0
    elif choice_x_str == "B":
        choice_x = 1
    elif choice_x_str == "C":
        choice_x = 2
    elif choice_x_str == "D":
        choice_x = 3

    choix_y = int(input("choisir ligne: ")) - 1


    if(jeu.deplacer_piece(piece_choisi.position, (choice_x, choix_y))) :
        print("vous avez manger une piece")
    else :
        deplacement_sans_prise += 1

    piece_vivante_IA = [p.nom for p in jeu.pieces if p.couleur == couleurIA and p.vivante]


    if (jeu.est_echec(couleurIA)):
        print("Humain : ECHEC !!!!!")
    if (jeu.est_echec_math(couleurIA)):
        print("Humain : ECHEC EST MATH !!!!")

    print("mouvement sans prise :", deplacement_sans_prise,"/ 5")
    jeu.afficher()

if jeu.est_echec_math(couleurHumain):
    print("L'IA  a gagner par echec")

if jeu.est_echec_math(couleurIA):
    print("L'IA a perdui par echec")

if deplacement_sans_prise >= 5 :
    print("fiiiiiin")

    score_IA = sum(VALEURS.get(p,0) for p in piece_vivante_IA)
    score_Humain = sum(VALEURS.get(p,0) for p in piece_vivante_Humain)



