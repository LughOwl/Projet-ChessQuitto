from typing import List, Tuple, Optional
import copy
import random

# Définition des constantes pour les couleurs et la taille du plateau
BLANC = "blanc"
NOIR = "noir"
TAILLE = 4

# Valeurs attribuées à chaque type de pièce pour l'évaluation
VALEURS = {
    "reine": 9,
    "tour": 5,
    "fou": 3,
    "cavalier": 3
}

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
            directions = [(1,0), (-1,0), (0,1), (0,-1)]
        elif self.nom == "fou":
            directions = [(1,1), (1,-1), (-1,1), (-1,-1)]
        elif self.nom == "reine":
            directions = [(1,0), (-1,0), (0,1), (0,-1), (1,1), (1,-1), (-1,1), (-1,-1)]
        elif self.nom == "cavalier":
            return [(x+dx, y+dy) for dx, dy in [
                (1, 2), (2, 1), (2, -1), (1, -2),
                (-1, -2), (-2, -1), (-2, 1), (-1, 2)
            ] if plateau.case_valide(x+dx, y+dy, self.couleur)]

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


# Classe représentant le plateau et contenant toutes les pièces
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

    # Fonction heuristique prenant en compte : valeur, mobilité, centre
    def evaluation_amelioree(self, joueur: str) -> float:
        valeur_pieces = 0
        mobilite = 0
        controle_centre = 0
        for p in self.pieces:
            if not p.vivante:
                continue
# Valeurs attribuées à chaque type de pièce pour l'évaluation
            valeur = VALEURS.get(p.nom, 0)
            signe = 1 if p.couleur == joueur else -1
            valeur_pieces += signe * valeur

    # Retourne tous les déplacements valides pour cette pièce selon ses règles
            deplacements = p.get_deplacements_possibles(self)
            mobilite += signe * len(deplacements) * 0.1

            x, y = p.position
            if (x, y) in [(1,1), (1,2), (2,1), (2,2)]:
                controle_centre += signe * 0.3

        return round(valeur_pieces + mobilite + controle_centre, 2)

    def afficher(self):
        grille = [["." for _ in range(TAILLE)] for _ in range(TAILLE)]
        for p in self.pieces:
            if p.vivante:
                x, y = p.position
# Définition des constantes pour les couleurs et la taille du plateau
                symbole = p.nom[0].upper() if p.couleur == BLANC else p.nom[0].lower()
                grille[y][x] = symbole
        for row in reversed(grille):
            print(" ".join(row))
        print()


# Classe principale qui gère la logique du jeu (placement + partie)
class Jeu:
    def __init__(self):
        self.plateau = Plateau()
# Définition des constantes pour les couleurs et la taille du plateau
        self.joueur_actuel = BLANC
        self.mode_humain = input("Souhaitez-vous jouer contre l'IA ? (o/n) ").strip().lower() == 'o'
# Définition des constantes pour les couleurs et la taille du plateau
        self.joueur_humain = random.choice([BLANC, NOIR]) if self.mode_humain else None
        self.deplacements_sans_capture = 0
        if self.mode_humain:
            print(f"Le joueur humain joue : {self.joueur_humain}\n")
        else:
            print("Mode deux IA activé.\n")

    def autre(self, joueur: str) -> str:
# Définition des constantes pour les couleurs et la taille du plateau
        return NOIR if joueur == BLANC else BLANC

    # Algorithme alphabêta utilisé durant la phase de placement
    def alphabeta_placement(self, plateau: Plateau, pieces_restantes: List[str], joueur: str, profondeur: int, alpha: int, beta: int) -> float:
        if profondeur == 0 or not pieces_restantes:
    # Fonction heuristique prenant en compte : valeur, mobilité, centre
            return plateau.evaluation_amelioree(joueur)
        max_joueur = (joueur == self.joueur_actuel)
        piece = pieces_restantes[0]
        cases_vides = [(x, y) for x in range(TAILLE) for y in range(TAILLE) if not plateau.est_occupee(x, y)]
        if max_joueur:
            max_eval = -float('inf')
            for case in cases_vides:
                copie = plateau.copie()
                copie.placer_piece(piece, joueur, case)
    # Algorithme alphabêta utilisé durant la phase de placement
                eval = self.alphabeta_placement(copie, pieces_restantes[1:], self.autre(joueur), profondeur-1, alpha, beta)
                max_eval = max(max_eval, eval)
                alpha = max(alpha, eval)
                if beta <= alpha:
                    break
            return max_eval
        else:
            min_eval = float('inf')
            for case in cases_vides:
                copie = plateau.copie()
                copie.placer_piece(piece, joueur, case)
    # Algorithme alphabêta utilisé durant la phase de placement
                eval = self.alphabeta_placement(copie, pieces_restantes[1:], self.autre(joueur), profondeur-1, alpha, beta)
                min_eval = min(min_eval, eval)
                beta = min(beta, eval)
                if beta <= alpha:
                    break
            return min_eval

    # IA choisit la meilleure case pour placer une pièce avec alphabêta
    def meilleur_placement(self, piece: str, joueur: str, profondeur: int = PROFONDEUR_PLACEMENT) -> Tuple[int, int]:
        best_score = -float('inf')
        best_move = None
        cases_vides = [(x, y) for x in range(TAILLE) for y in range(TAILLE) if not self.plateau.est_occupee(x, y)]
        for case in cases_vides:
            copie = self.plateau.copie()
            copie.placer_piece(piece, joueur, case)
    # Algorithme alphabêta utilisé durant la phase de placement
            score = self.alphabeta_placement(copie, [], self.autre(joueur), profondeur-1, -float('inf'), float('inf'))
            if score > best_score:
                best_score = score
                best_move = case
        return best_move

    # Phase de placement : les joueurs placent leur pièce à tour de rôle
    def phase_placement(self):
        print("=== Phase de placement des pièces ===")
        pieces_restantes = {
            BLANC: ORDRE_PLACEMENT.copy(),
            NOIR: ORDRE_PLACEMENT.copy()
        }
        total_placements = len(ORDRE_PLACEMENT) * 2
        for i in range(total_placements):
            joueur = BLANC if i % 2 == 0 else NOIR
            if self.mode_humain and joueur == self.joueur_humain:
                print(f"Pièces restantes à placer :")
                for idx, nom in enumerate(pieces_restantes[joueur]):
                    print(f"{idx}: {nom}")
                while True:
                    try:
                        idx_piece = int(input("Choisissez la pièce à placer : "))
                        piece = pieces_restantes[joueur][idx_piece]
                        x = int(input("x = "))
                        y = int(input("y = "))
                        if self.plateau.placer_piece(piece, joueur, (x, y)):
                            pieces_restantes[joueur].pop(idx_piece)
                            break
                        else:
                            print("Case occupée ou invalide.")
                    except Exception:
                        print("Entrée invalide.")
            else:
                # IA : choisir la première pièce disponible
                piece = pieces_restantes[joueur][0]
                print(f"{joueur} (IA) réfléchit pour placer {piece}...")
                pos = self.meilleur_placement(piece, joueur)
                self.plateau.placer_piece(piece, joueur, pos)
                pieces_restantes[joueur].pop(0)
                print(f"{joueur} place {piece} en {pos}")
            self.plateau.afficher()

    # Vérifie si la partie est terminée (plus de pièces ou 5 coups sans capture)
    def terminer(self) -> Optional[str]:
        vivants = [p for p in self.plateau.pieces if p.vivante]
# Définition des constantes pour les couleurs et la taille du plateau
        blancs = [p for p in vivants if p.couleur == BLANC]
        noirs = [p for p in vivants if p.couleur == NOIR]
        if not blancs:
            return NOIR
        if not noirs:
# Définition des constantes pour les couleurs et la taille du plateau
            return BLANC
        if self.deplacements_sans_capture >= 5:
# Valeurs attribuées à chaque type de pièce pour l'évaluation
            score_blanc = sum(VALEURS[p.nom] for p in blancs)
# Valeurs attribuées à chaque type de pièce pour l'évaluation
            score_noir = sum(VALEURS[p.nom] for p in noirs)
            if score_blanc > score_noir:
# Définition des constantes pour les couleurs et la taille du plateau
                return BLANC
            elif score_noir > score_blanc:
                return NOIR
            else:
                return "nul"
        return None

    # Algorithme alphabêta utilisé durant les déplacements
    def minmax(self, plateau: Plateau, joueur: str, profondeur: int, alpha: int, beta: int) -> float:
        if profondeur == 0:
    # Fonction heuristique prenant en compte : valeur, mobilité, centre
            return plateau.evaluation_amelioree(self.joueur_actuel)
        pieces = [p for p in plateau.pieces if p.vivante and p.couleur == joueur]
        max_joueur = (joueur == self.joueur_actuel)
        if max_joueur:
            max_eval = -float("inf")
            for p in pieces:
    # Retourne tous les déplacements valides pour cette pièce selon ses règles
                for move in p.get_deplacements_possibles(plateau):
                    copie = plateau.copie()
                    piece_copie = copie.get_piece(*p.position)
                    copie.deplacer_piece(piece_copie, move)
    # Algorithme alphabêta utilisé durant les déplacements
                    eval = self.minmax(copie, self.autre(joueur), profondeur-1, alpha, beta)
                    max_eval = max(max_eval, eval)
                    alpha = max(alpha, eval)
                    if beta <= alpha:
                        break
            return max_eval
        else:
            min_eval = float("inf")
            for p in pieces:
    # Retourne tous les déplacements valides pour cette pièce selon ses règles
                for move in p.get_deplacements_possibles(plateau):
                    copie = plateau.copie()
                    piece_copie = copie.get_piece(*p.position)
                    copie.deplacer_piece(piece_copie, move)
    # Algorithme alphabêta utilisé durant les déplacements
                    eval = self.minmax(copie, self.autre(joueur), profondeur-1, alpha, beta)
                    min_eval = min(min_eval, eval)
                    beta = min(beta, eval)
                    if beta <= alpha:
                        break
            return min_eval

    # IA joue un coup en utilisant minmax pour choisir le meilleur mouvement
    def jouer_coup_ia(self, profondeur: int = PROFONDEUR_JEU):
        meilleur_score = -float("inf")
        meilleur_coup = None
        for p in [p for p in self.plateau.pieces if p.vivante and p.couleur == self.joueur_actuel]:
    # Retourne tous les déplacements valides pour cette pièce selon ses règles
            for move in p.get_deplacements_possibles(self.plateau):
                copie = self.plateau.copie()
                piece_copie = copie.get_piece(*p.position)
                copie.deplacer_piece(piece_copie, move)
    # Algorithme alphabêta utilisé durant les déplacements
                score = self.minmax(copie, self.autre(self.joueur_actuel), profondeur-1, -float('inf'), float('inf'))
                if score > meilleur_score:
                    meilleur_score = score
                    meilleur_coup = (p, move)
        if meilleur_coup:
            piece, dest = meilleur_coup
            print(f"{self.joueur_actuel} joue {piece.nom} de {piece.position} à {dest}")
            a_capture = self.plateau.deplacer_piece(piece, dest)
            self.deplacements_sans_capture = 0 if a_capture else self.deplacements_sans_capture + 1

    # Le joueur humain choisit un coup depuis la console
    def jouer_coup_humain(self):
        pieces = [p for p in self.plateau.pieces if p.vivante and p.couleur == self.joueur_actuel]
        print("Pièces disponibles :")
        for i, p in enumerate(pieces):
            print(f"{i}: {p.nom} à {p.position}")
        idx = int(input("Choisissez une pièce : "))
        piece = pieces[idx]
    # Retourne tous les déplacements valides pour cette pièce selon ses règles
        coups = piece.get_deplacements_possibles(self.plateau)
        print(f"Coups possibles : {coups}")
        idc = int(input("Choisissez le coup : "))
        capture = self.plateau.deplacer_piece(piece, coups[idc])
        self.deplacements_sans_capture = 0 if capture else self.deplacements_sans_capture + 1

    # Boucle principale du jeu : alterne les tours jusqu'à la fin
    def boucle_console(self):
    # Phase de placement : les joueurs placent leur pièce à tour de rôle
        self.phase_placement()
        print("=== Phase de jeu ===")
    # Vérifie si la partie est terminée (plus de pièces ou 5 coups sans capture)
        while not self.terminer():
            self.plateau.afficher()
            if self.mode_humain and self.joueur_actuel == self.joueur_humain:
    # Le joueur humain choisit un coup depuis la console
                self.jouer_coup_humain()
            else:
    # IA joue un coup en utilisant minmax pour choisir le meilleur mouvement
                self.jouer_coup_ia()
            self.joueur_actuel = self.autre(self.joueur_actuel)
        self.plateau.afficher()
    # Vérifie si la partie est terminée (plus de pièces ou 5 coups sans capture)
        print(f"Partie terminée. Gagnant : {self.terminer()}")


# Point d'entrée du programme
if __name__ == "__main__":
    # Boucle principale du jeu : alterne les tours jusqu'à la fin
    Jeu().boucle_console()
