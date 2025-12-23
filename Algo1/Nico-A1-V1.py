import math

# --- Constantes du Jeu ---
TAILLE_PLATEAU = 4
COLONNES = ['A', 'B', 'C', 'D']
LIGNES = ['1', '2', '3', '4']

# Définitions des pièces : (symbole_blanc, symbole_noir, valeur)
PIECES = {
    'Reine': ('BR', 'NR', 5),
    'Tour': ('BT', 'NT', 4),
    'Fou': ('BF', 'NF', 2),
    'Cavalier': ('BC', 'NC', 3)
}
profondeur_placement = 5
profondeur_jeu = 6

# Mappage des symboles vers les noms de pièces pour une recherche facile
SYMBOLE_VERS_NOM = {}
for nom, (sym_b, sym_n, _) in PIECES.items():
    SYMBOLE_VERS_NOM[sym_b] = nom
    SYMBOLE_VERS_NOM[sym_n] = nom


class Chessquitto:
    def __init__(self):
        self.plateau = [['..' for _ in range(TAILLE_PLATEAU)] for _ in range(TAILLE_PLATEAU)]
        self.joueur_actuel = 'Blanc'  # 'Blanc' ou 'Noir'
        self.pieces_joueurs = {'Blanc': [], 'Noir': []}  # Ces listes sont modifiées dans le jeu réel
        self.pieces_capturees = {'Blanc': [], 'Noir': []}
        self.nb_coups_depuis_capture = 0
        self.phase_jeu = 'placement'  # 'placement' ou 'capture'

    def initialiser_plateau(self):
        self.plateau = [['..' for _ in range(TAILLE_PLATEAU)] for _ in range(TAILLE_PLATEAU)]
        self.joueur_actuel = 'Blanc'
        self.pieces_joueurs = {
            'Blanc': ['BR', 'BT', 'BF', 'BC'],
            'Noir': ['NR', 'NT', 'NF', 'NC']
        }
        self.pieces_capturees = {'Blanc': [], 'Noir': []}
        self.nb_coups_depuis_capture = 0
        self.phase_jeu = 'placement'

    def afficher_plateau(self):
        print("    " + " ".join([f"{col}." for col in COLONNES]))
        print("  " + "---" * TAILLE_PLATEAU)
        for r in range(TAILLE_PLATEAU):
            row_display = [self.plateau[r][c] for c in range(TAILLE_PLATEAU)]
            print(f".{LIGNES[r]}|{' '.join(row_display)}|")
        print("  " + "---" * TAILLE_PLATEAU)

    def est_coordonnee_valide(self, coord_str):
        if len(coord_str) != 2:
            return False
        col, row = coord_str[0].upper(), coord_str[1]
        return col in COLONNES and row in LIGNES

    def parse_coordonnee(self, coord_str):
        col, row = coord_str[0].upper(), coord_str[1]
        c = COLONNES.index(col)
        r = LIGNES.index(row)
        return r, c

    def unparse_coordonnee(self, r, c):
        return f"{COLONNES[c]}{LIGNES[r]}"

    def get_piece_a(self, r, c):
        if 0 <= r < TAILLE_PLATEAU and 0 <= c < TAILLE_PLATEAU:
            return self.plateau[r][c]
        return None

    def get_pieces_joueur_sur_plateau(self, couleur_joueur, plateau_etat=None):
        plateau_a_utiliser = plateau_etat if plateau_etat is not None else self.plateau

        pieces_sur_plateau = []
        for r in range(TAILLE_PLATEAU):
            for c in range(TAILLE_PLATEAU):
                symbole_piece = plateau_a_utiliser[r][c]
                if symbole_piece != '..':
                    if (couleur_joueur == 'Blanc' and symbole_piece.startswith('B')) or \
                            (couleur_joueur == 'Noir' and symbole_piece.startswith('N')):
                        pieces_sur_plateau.append((symbole_piece, (r, c)))
        return pieces_sur_plateau

    def est_piece_adversaire(self, joueur_actuel, symbole_piece_cible):
        if symbole_piece_cible == '..':
            return False
        if joueur_actuel == 'Blanc' and symbole_piece_cible.startswith('N'):
            return True
        if joueur_actuel == 'Noir' and symbole_piece_cible.startswith('B'):
            return True
        return False

    def get_valeur_piece(self, symbole_piece):
        if symbole_piece == '..':
            return 0
        nom_piece = SYMBOLE_VERS_NOM.get(symbole_piece)
        if nom_piece:
            for nom, (b_sym, n_sym, val) in PIECES.items():
                if b_sym == symbole_piece or n_sym == symbole_piece:
                    return val
        return 0

    def get_coups_possibles(self, symbole_piece, debut_r, debut_c, couleur_joueur, plateau_etat):
        coups = []
        nom_piece = SYMBOLE_VERS_NOM.get(symbole_piece)

        def est_coup_valide(r, c):
            if not (0 <= r < TAILLE_PLATEAU and 0 <= c < TAILLE_PLATEAU):
                return False
            piece_cible = plateau_etat[r][c]
            if piece_cible != '..':
                if (couleur_joueur == 'Blanc' and piece_cible.startswith('B')) or \
                        (couleur_joueur == 'Noir' and piece_cible.startswith('N')):
                    return False
            return True

        def ajouter_coups_glissants(dr, dc):
            r, c = debut_r + dr, debut_c + dc
            while est_coup_valide(r, c):
                coups.append((r, c))
                if plateau_etat[r][c] != '..':  # S'arrete s'il y a une pièce'
                    break
                r, c = r + dr, c + dc

        if nom_piece == 'Reine':
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    ajouter_coups_glissants(dr, dc)
        elif nom_piece == 'Tour':
            for dr, dc in [(0, 1), (0, -1), (1, 0), (-1, 0)]:
                ajouter_coups_glissants(dr, dc)
        elif nom_piece == 'Fou':
            for dr, dc in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
                ajouter_coups_glissants(dr, dc)
        elif nom_piece == 'Cavalier':
            coups_cavalier = [
                (-2, -1), (-2, 1), (-1, -2), (-1, 2),
                (1, -2), (1, 2), (2, -1), (2, 1)
            ]
            for dr, dc in coups_cavalier:
                r, c = debut_r + dr, debut_c + dc
                if 0 <= r < TAILLE_PLATEAU and 0 <= c < TAILLE_PLATEAU:
                    piece_cible = plateau_etat[r][c]
                    if not ((couleur_joueur == 'Blanc' and piece_cible.startswith('B')) or
                            (couleur_joueur == 'Noir' and piece_cible.startswith('N'))):
                        coups.append((r, c))
        return coups

    def appliquer_coup(self, plateau_etat, debut_r, debut_c, fin_r, fin_c, couleur_joueur):
        nouveau_plateau = [row[:] for row in plateau_etat]
        piece_a_deplacer = nouveau_plateau[debut_r][debut_c]
        piece_cible = nouveau_plateau[fin_r][fin_c]

        resultat_coup = {
            'capture': False,
            'symbole_piece_capturee': None,
            'nouveau_plateau': nouveau_plateau
        }

        if piece_cible != '..':
            if self.est_piece_adversaire(couleur_joueur, piece_cible):
                resultat_coup['capture'] = True
                resultat_coup['symbole_piece_capturee'] = piece_cible
            else:
                # Tentative de capturer sa propre pièce ou de se déplacer sur sa propre pièce
                return None, False

        nouveau_plateau[fin_r][fin_c] = piece_a_deplacer
        nouveau_plateau[debut_r][debut_c] = '..'
        resultat_coup['nouveau_plateau'] = nouveau_plateau
        return resultat_coup, True

    def verifier_fin_partie(self, plateau_etat, nb_coups_depuis_capture_val):
        pieces_blanches_sur_plateau = self.get_pieces_joueur_sur_plateau('Blanc', plateau_etat)
        pieces_noires_sur_plateau = self.get_pieces_joueur_sur_plateau('Noir', plateau_etat)

        if len(pieces_blanches_sur_plateau) == 0:
            return True, 'Noir'
        if len(pieces_noires_sur_plateau) == 0:
            return True, 'Blanc'

        if nb_coups_depuis_capture_val >= 5:
            valeur_blanche = sum(self.get_valeur_piece(p_sym) for p_sym, _ in pieces_blanches_sur_plateau)
            valeur_noire = sum(self.get_valeur_piece(p_sym) for p_sym, _ in pieces_noires_sur_plateau)
            if valeur_blanche > valeur_noire:
                return True, 'Blanc'
            elif valeur_noire > valeur_blanche:
                return True, 'Noir'
            else:
                return True, 'Nul'
        return False, None

    # --- NOUVELLE FONCTION D'ÉVALUATION LÉGÈRE POUR LE PLACEMENT ---
    def evaluer_plateau_placement(self, plateau_etat, joueur_pour_eval):
        score_total = 0

        # Poids pour les bonus/malus
        POIDS_CENTRE = 0.3
        POIDS_PIECE_FORTE_ADJACENTE_AMI = 0.5  # Bonus si une pièce forte est à côté d'une autre pièce ami
        POIDS_PIECE_FORTE_COIN = -0.5  # Malus si une pièce forte est dans un coin

        # Définir le centre du plateau pour le calcul des positions
        centre_r = TAILLE_PLATEAU // 2 - 0.5
        centre_c = TAILLE_PLATEAU // 2 - 0.5

        # Couleurs
        couleur_ia = joueur_pour_eval
        couleur_adversaire = 'Noir' if couleur_ia == 'Blanc' else 'Blanc'

        # Évaluer les pièces de l'IA
        pieces_ia = self.get_pieces_joueur_sur_plateau(couleur_ia, plateau_etat)
        for symbole_piece, (r, c) in pieces_ia:
            valeur_piece = self.get_valeur_piece(symbole_piece)
            score_total += valeur_piece

            # Bonus pour le placement au centre (plus de mobilité, plus de contrôle)
            dist_au_centre = abs(r - centre_r) + abs(c - centre_c)
            score_total += POIDS_CENTRE * (TAILLE_PLATEAU * 2 - dist_au_centre)  # Plus proche du centre = plus de bonus

            # Bonus pour la protection simple : si une autre pièce amie est adjacente (horiz/vert/diag)
            # Ne vérifie pas la portée réelle, juste la proximité
            est_protegee_proximite = False
            if valeur_piece > 3:  # On se soucie plus des pièces de grande valeur
                for dr in [-1, 0, 1]:
                    for dc in [-1, 0, 1]:
                        if dr == 0 and dc == 0:
                            continue
                        adj_r, adj_c = r + dr, c + dc
                        if 0 <= adj_r < TAILLE_PLATEAU and 0 <= adj_c < TAILLE_PLATEAU:
                            symbole_adj = plateau_etat[adj_r][adj_c]
                            if symbole_adj != '..' and ((couleur_ia == 'Blanc' and symbole_adj.startswith('B')) or \
                                                        (couleur_ia == 'Noir' and symbole_adj.startswith('N'))):
                                est_protegee_proximite = True
                                break
                    if est_protegee_proximite:
                        break
            if est_protegee_proximite:
                score_total += valeur_piece * POIDS_PIECE_FORTE_ADJACENTE_AMI

            # Malus pour les coins si la pièce est forte
            if valeur_piece > 3 and ((r, c) == (0, 0) or (r, c) == (0, TAILLE_PLATEAU - 1) or \
                                     (r, c) == (TAILLE_PLATEAU - 1, 0) or (r, c) == (TAILLE_PLATEAU - 1,
                                                                                     TAILLE_PLATEAU - 1)):
                score_total += valeur_piece * POIDS_PIECE_FORTE_COIN

        # Évaluer les pièces de l'adversaire (et les soustraire au score de l'IA)
        pieces_adversaire = self.get_pieces_joueur_sur_plateau(couleur_adversaire, plateau_etat)
        for symbole_piece, (r, c) in pieces_adversaire:
            valeur_piece = self.get_valeur_piece(symbole_piece)
            score_total -= valeur_piece  # Moins la valeur des pièces adverses

            # On peut ajouter ici des pénalités pour l'adversaire ou des bonus pour l'IA
            # si l'adversaire place ses pièces dans des positions faibles (e.g. isolé, dans un coin)

            # Malus pour le placement au centre pour l'adversaire
            dist_au_centre = abs(r - centre_r) + abs(c - centre_c)
            score_total -= POIDS_CENTRE * (TAILLE_PLATEAU * 2 - dist_au_centre)

        return score_total

    # MODIFIÉ : Ajout de ia_joueur_couleur comme argument
    def alpha_beta(self, plateau_etat, profondeur, alpha, beta, est_joueur_max, nb_coups_depuis_capture_val,
                   ia_joueur_couleur):
        partie_finie, gagnant = self.verifier_fin_partie(plateau_etat, nb_coups_depuis_capture_val)

        if profondeur == 0 or partie_finie:
            # Si est_joueur_max est VRAI, l'évaluation doit être pour l'IA (ia_joueur_couleur)
            # Sinon, l'évaluation est pour l'adversaire de l'IA
            joueur_eval = ia_joueur_couleur if est_joueur_max else ('Blanc' if ia_joueur_couleur == 'Noir' else 'Noir')
            return self.evaluer_plateau_capture(plateau_etat, joueur_eval), None

            # Déterminer la couleur du joueur dont c'est le tour dans la simulation actuelle
        couleur_joueur_pour_generer_coups = ia_joueur_couleur if est_joueur_max else (
            'Blanc' if ia_joueur_couleur == 'Noir' else 'Noir')

        if est_joueur_max:
            max_eval = -math.inf
            meilleur_coup = None
        else:
            min_eval = math.inf
            meilleur_coup = None

        pieces_sur_plateau = self.get_pieces_joueur_sur_plateau(couleur_joueur_pour_generer_coups, plateau_etat)

        liste_coups_possibles = []
        for symbole_piece, (r, c) in pieces_sur_plateau:
            valid_moves = self.get_coups_possibles(symbole_piece, r, c, couleur_joueur_pour_generer_coups, plateau_etat)
            for fin_r, fin_c in valid_moves:
                liste_coups_possibles.append(((r, c), (fin_r, fin_c), symbole_piece))

        if not liste_coups_possibles:
            joueur_eval = ia_joueur_couleur if est_joueur_max else ('Blanc' if ia_joueur_couleur == 'Noir' else 'Noir')
            return self.evaluer_plateau_capture(plateau_etat, joueur_eval), None

        for (debut_r, debut_c), (fin_r, fin_c), symbole_piece in liste_coups_possibles:
            # IMPORTANT : le coup est appliqué par la couleur du joueur qui génère le coup dans cette branche
            resultat_coup, success = self.appliquer_coup(plateau_etat, debut_r, debut_c, fin_r, fin_c,
                                                         couleur_joueur_pour_generer_coups)

            if not success:
                continue

            nouveau_plateau = resultat_coup['nouveau_plateau']

            nouv_nb_coups_depuis_capture = 0 if resultat_coup['capture'] else nb_coups_depuis_capture_val + 1

            if est_joueur_max:
                current_eval, _ = self.alpha_beta(nouveau_plateau, profondeur - 1, alpha, beta, False,
                                                  nouv_nb_coups_depuis_capture, ia_joueur_couleur)
                if current_eval > max_eval:
                    max_eval = current_eval
                    meilleur_coup = ((debut_r, debut_c), (fin_r, fin_c))
                alpha = max(alpha, current_eval)
                if beta <= alpha:
                    break
            else:
                current_eval, _ = self.alpha_beta(nouveau_plateau, profondeur - 1, alpha, beta, True,
                                                  nouv_nb_coups_depuis_capture, ia_joueur_couleur)
                if current_eval < min_eval:
                    min_eval = current_eval
                    meilleur_coup = ((debut_r, debut_c), (fin_r, fin_c))
                beta = min(beta, current_eval)
                if beta <= alpha:
                    break

        return (max_eval if est_joueur_max else min_eval), meilleur_coup

    def obtenir_saisie_joueur(self, invite, fonction_validation, message_erreur):
        while True:
            user_input = input(invite).strip()
            if fonction_validation(user_input):
                return user_input
            else:
                print(message_erreur)

    # MODIFIÉ : Ajout de ia_joueur_couleur comme argument
    def alpha_beta_placement_recursive(self, plateau_etat, pieces_restantes_blanc, pieces_restantes_noir, profondeur,
                                       alpha, beta, est_joueur_max, ia_joueur_couleur):

        if profondeur == 0:
            return self.evaluer_plateau_placement(plateau_etat,
                                                  ia_joueur_couleur), None  # Utilise la fonction d'évaluation de PLACEMENT

        # Déterminer la couleur du joueur dont c'est le tour dans la simulation de placement
        sim_current_player_color = ia_joueur_couleur if est_joueur_max else (
            'Blanc' if ia_joueur_couleur == 'Noir' else 'Noir')
        pieces_a_jouer_ce_tour = pieces_restantes_blanc if sim_current_player_color == 'Blanc' else pieces_restantes_noir

        if not pieces_a_jouer_ce_tour:
            # Si le joueur actuel n'a plus de pièces à placer, passer au joueur suivant dans la simulation
            return self.alpha_beta_placement_recursive(
                plateau_etat,
                pieces_restantes_blanc,
                pieces_restantes_noir,
                profondeur - 1,
                alpha,
                beta,
                not est_joueur_max,
                ia_joueur_couleur
            )

        if est_joueur_max:
            max_eval = -math.inf
            meilleur_placement_pour_ce_tour = None
        else:
            min_eval = math.inf
            meilleur_placement_pour_ce_tour = None

        coups_de_placement_possibles = []
        for piece_sym in pieces_a_jouer_ce_tour:
            for r in range(TAILLE_PLATEAU):
                for c in range(TAILLE_PLATEAU):
                    if plateau_etat[r][c] == '..':
                        coups_de_placement_possibles.append((piece_sym, (r, c)))

        if not coups_de_placement_possibles:
            # Cas où il n'y a plus de cases vides (ne devrait pas arriver si les listes de pièces restantes sont gérées)
            return self.evaluer_plateau_placement(plateau_etat, ia_joueur_couleur), None

        for piece_sym, (r, c) in coups_de_placement_possibles:
            nouv_plateau = [row[:] for row in plateau_etat]
            nouv_plateau[r][c] = piece_sym

            nouv_pieces_restantes_blanc = pieces_restantes_blanc[:]
            nouv_pieces_restantes_noir = pieces_restantes_noir[:]

            if sim_current_player_color == 'Blanc':
                if piece_sym in nouv_pieces_restantes_blanc:
                    nouv_pieces_restantes_blanc.remove(piece_sym)
                else:
                    # Cette condition ne devrait normalement pas être atteinte si les `pieces_a_jouer_ce_tour` sont correctes
                    continue
            else:  # Noir
                if piece_sym in nouv_pieces_restantes_noir:
                    nouv_pieces_restantes_noir.remove(piece_sym)
                else:
                    # Cette condition ne devrait normalement pas être atteinte si les `pieces_a_jouer_ce_tour` sont correctes
                    continue

            current_eval, _ = self.alpha_beta_placement_recursive(
                nouv_plateau,
                nouv_pieces_restantes_blanc,
                nouv_pieces_restantes_noir,
                profondeur - 1,
                alpha,
                beta,
                not est_joueur_max,  # Alterner le joueur
                ia_joueur_couleur  # Conserver la couleur de l'IA pour l'évaluation finale
            )

            if est_joueur_max:
                if current_eval > max_eval:
                    max_eval = current_eval
                    meilleur_placement_pour_ce_tour = (piece_sym, (r, c))
                alpha = max(alpha, current_eval)
                if beta <= alpha:
                    break
            else:
                if current_eval < min_eval:
                    min_eval = current_eval
                    meilleur_placement_pour_ce_tour = (piece_sym, (r, c))
                beta = min(beta, current_eval)
                if beta <= alpha:
                    break

        return (max_eval if est_joueur_max else min_eval), meilleur_placement_pour_ce_tour

    # Fonction d'évaluation existante, renommée pour la phase de capture
    def evaluer_plateau_capture(self, plateau_etat, joueur_pour_eval):
        score_blanc = 0
        score_noir = 0

        pieces_blanches = self.get_pieces_joueur_sur_plateau('Blanc', plateau_etat)
        pieces_noires = self.get_pieces_joueur_sur_plateau('Noir', plateau_etat)

        cases_attaquees_blanc = self.get_cases_attaquees(plateau_etat, 'Blanc')
        cases_attaquees_noir = self.get_cases_attaquees(plateau_etat, 'Noir')

        for symbole_piece, (r, c) in pieces_blanches:
            valeur_piece = self.get_valeur_piece(symbole_piece)
            score_blanc += valeur_piece

            if (r, c) in cases_attaquees_noir:
                est_defendue = (r, c) in cases_attaquees_blanc

                if not est_defendue:
                    score_blanc -= valeur_piece * 1.5
                else:
                    score_blanc -= valeur_piece * 0.5

        for symbole_piece, (r, c) in pieces_noires:
            valeur_piece = self.get_valeur_piece(symbole_piece)
            score_noir += valeur_piece

            if (r, c) in cases_attaquees_blanc:
                est_defendue = (r, c) in cases_attaquees_noir
                if not est_defendue:
                    score_noir -= valeur_piece * 1.5
                else:
                    score_noir -= valeur_piece * 0.5

        score = score_blanc - score_noir

        if joueur_pour_eval == 'Noir':
            return -score

        return score

    # Fonction get_cases_attaquees (inchangée)
    def get_cases_attaquees(self, plateau_etat, couleur_attaquant):
        cases_attaquees = set()
        pieces_attaquant = self.get_pieces_joueur_sur_plateau(couleur_attaquant, plateau_etat)

        for symbole_piece, (r, c) in pieces_attaquant:
            temp_plateau = [row[:] for row in plateau_etat]  # Copie du plateau pour simuler sans modifier l'original
            temp_plateau[r][c] = symbole_piece  # Assurez-vous que la pièce est bien sur le plateau temporaire

            nom_piece = SYMBOLE_VERS_NOM.get(symbole_piece)

            if nom_piece == 'Cavalier':
                coups_cavalier = [
                    (-2, -1), (-2, 1), (-1, -2), (-1, 2),
                    (1, -2), (1, 2), (2, -1), (2, 1)
                ]
                for dr, dc in coups_cavalier:
                    target_r, target_c = r + dr, c + dc
                    if 0 <= target_r < TAILLE_PLATEAU and 0 <= target_c < TAILLE_PLATEAU:
                        cases_attaquees.add((target_r, target_c))
            else:
                directions = []
                if nom_piece == 'Reine':
                    directions = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
                elif nom_piece == 'Tour':
                    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
                elif nom_piece == 'Fou':
                    directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]

                for dr, dc in directions:
                    curr_r, curr_c = r + dr, c + dc
                    while 0 <= curr_r < TAILLE_PLATEAU and 0 <= curr_c < TAILLE_PLATEAU:
                        cases_attaquees.add((curr_r, curr_c))
                        # Les pièces glissantes sont bloquées par la première pièce rencontrée (même la leur)
                        if plateau_etat[curr_r][curr_c] != '..':
                            break
                        curr_r, curr_c = curr_r + dr, curr_c + dc
        return cases_attaquees

    def jouer_partie(self):
        self.initialiser_plateau()

        # --- Choix du joueur qui commence ---
        ia_commence_input = self.obtenir_saisie_joueur(
            "Est-ce que l'IA commence ? (O/N): ",
            lambda x: x.upper() in ['O', 'N'],
            "Saisie incorrecte. Veuillez répondre par 'O' ou 'N'."
        ).upper()
        ia_commence = (ia_commence_input == 'O')

        ia_joueur = 'Blanc' if ia_commence else 'Noir'
        humain_joueur = 'Noir' if ia_commence else 'Blanc'

        print(f"\n{ia_joueur} sera l'IA, {humain_joueur} sera l'Humain.")

        # --- Phase de placement des pièces ---
        print("\n--- Phase de placement des pièces ---")

        # Le nombre total de tours de placement est 8 (4 pièces chacun)
        for i in range(len(PIECES) * 2):
            self.afficher_plateau()

            # Déterminer quel joueur doit placer la pièce DANS LE JEU RÉEL
            joueur_couleur_actuel_reel = 'Blanc' if (i % 2 == 0) else 'Noir'

            print(f"\nC'est au tour de {joueur_couleur_actuel_reel} de placer une pièce.")

            if joueur_couleur_actuel_reel == ia_joueur:
                print("L'IA réfléchit où placer sa pièce de manière optimale...")

                # est_joueur_max pour l'alpha-beta_placement_recursive doit être True
                # car l'IA cherche toujours à maximiser son propre score.
                # La couleur de l'IA est passée pour que la fonction sache qui elle représente.
                score_placement, meilleur_coup_placement_ia = self.alpha_beta_placement_recursive(
                    self.plateau,
                    self.pieces_joueurs['Blanc'][:],
                    self.pieces_joueurs['Noir'][:],
                    profondeur_placement,
                    -math.inf,
                    +math.inf,
                    est_joueur_max=True,  # L'IA est toujours le joueur qui maximise (son propre score)
                    ia_joueur_couleur=ia_joueur  # Passez la couleur réelle de l'IA
                )

                if meilleur_coup_placement_ia:
                    piece_a_placer_ia, (pos_r, pos_c) = meilleur_coup_placement_ia
                    self.plateau[pos_r][pos_c] = piece_a_placer_ia

                    self.pieces_joueurs[ia_joueur].remove(piece_a_placer_ia)

                    print(f"L'IA a placé {piece_a_placer_ia} à {self.unparse_coordonnee(pos_r, pos_c)}.")
                else:
                    print("L'IA n'a pas pu trouver le meilleur placement. Problème ou fin des pièces.")
                    break
            else:  # Tour de l'humain
                pieces_disponibles_humain = self.pieces_joueurs[humain_joueur]

                if not pieces_disponibles_humain:
                    print(f"Le joueur {humain_joueur} n'a plus de pièces à placer. Saut du tour.")
                    continue

                print(f"Pièces disponibles : {pieces_disponibles_humain}")
                while True:
                    piece_a_placer_humain = self.obtenir_saisie_joueur(
                        "Quelle pièce voulez-vous placer (e.g., BR, BT, BF, BC) ? ",
                        lambda p: p in pieces_disponibles_humain,
                        "Pièce invalide ou déjà placée. Réessayez."
                    )

                    coordonnee_cible = self.obtenir_saisie_joueur(
                        "Sur quelle case voulez-vous la placer (e.g., A1) ? ",
                        self.est_coordonnee_valide,
                        "Coordonnée invalide. Réessayez."
                    )
                    r, c = self.parse_coordonnee(coordonnee_cible)

                    if self.get_piece_a(r, c) == '..':
                        self.plateau[r][c] = piece_a_placer_humain
                        self.pieces_joueurs[humain_joueur].remove(piece_a_placer_humain)
                        break
                    else:
                        print("Cette case est déjà occupée. Choisissez une autre case.")

        self.phase_jeu = 'capture'
        print("\n--- Phase de capture des pièces ---")

        # Le joueur actuel pour la phase de capture est le même que celui qui a commencé le placement
        self.joueur_actuel = 'Blanc'

        while True:
            self.afficher_plateau()
            partie_finie, gagnant = self.verifier_fin_partie(self.plateau, self.nb_coups_depuis_capture)
            if partie_finie:
                print("\n--- Partie terminée ---")
                if gagnant == 'Nul':
                    print("Match nul !")
                else:
                    print(f"Le joueur {gagnant} a gagné !")
                break

            print(f"\nC'est au tour de {self.joueur_actuel}.")

            if self.joueur_actuel == ia_joueur:
                print("L'IA réfléchit à son coup...")

                # Appelez alpha_beta en passant la couleur réelle de l'IA (ia_joueur)
                current_score, meilleur_coup_ia = self.alpha_beta(
                    self.plateau,
                    profondeur=profondeur_jeu,  # La profondeur peut être ajustée, 4 est un bon équilibre pour un petit plateau
                    alpha=-math.inf,
                    beta=math.inf,
                    est_joueur_max=True,  # L'IA est toujours le joueur qui maximise (son propre score)
                    nb_coups_depuis_capture_val=self.nb_coups_depuis_capture,
                    ia_joueur_couleur=ia_joueur  # Passez la couleur réelle de l'IA ici
                )

                if meilleur_coup_ia:
                    debut_r, debut_c = meilleur_coup_ia[0]
                    fin_r, fin_c = meilleur_coup_ia[1]

                    piece_a_deplacer = self.get_piece_a(debut_r, debut_c)

                    print(
                        f"L'IA déplace {piece_a_deplacer} de {self.unparse_coordonnee(debut_r, debut_c)} à {self.unparse_coordonnee(fin_r, fin_c)}.")

                    # Appliquez le coup en utilisant la couleur du joueur actuel (l'IA)
                    resultat_coup, success = self.appliquer_coup(self.plateau, debut_r, debut_c, fin_r, fin_c,
                                                                 ia_joueur)
                    if success:
                        self.plateau = resultat_coup['nouveau_plateau']
                        if resultat_coup['capture']:
                            print(f"L'IA a capturé {resultat_coup['symbole_piece_capturee']} !")
                            self.nb_coups_depuis_capture = 0
                        else:
                            self.nb_coups_depuis_capture += 1
                    else:
                        print(f"L'IA a tenté un coup invalide (ceci ne devrait pas arriver pour {piece_a_deplacer}).")
                        break  # Fin de la partie en cas d'erreur IA
                else:
                    print("L'IA n'a trouvé aucun coup valide. Partie terminée ou erreur.")
                    break
                self.joueur_actuel = humain_joueur  # Passe au joueur humain
            else:  # Tour de l'humain
                pieces_joueur_sur_plateau = self.get_pieces_joueur_sur_plateau(humain_joueur, self.plateau)

                if not pieces_joueur_sur_plateau:
                    print(f"Le joueur {humain_joueur} n'a plus de pièces. Fin de partie.")
                    break

                print("Vos pièces sur le plateau :")
                for piece_sym, (r, c) in pieces_joueur_sur_plateau:
                    print(f"- {piece_sym} à {self.unparse_coordonnee(r, c)}")

                position_piece_selectionnee = None
                symbole_piece_selectionnee = None
                while position_piece_selectionnee is None:
                    coordonnee_piece_str = self.obtenir_saisie_joueur(
                        "Sélectionnez la case de la pièce à déplacer (e.g., A1) : ",
                        self.est_coordonnee_valide,
                        "Coordonnée invalide. Réessayez."
                    )
                    r, c = self.parse_coordonnee(coordonnee_piece_str)
                    piece_a_coordonnee = self.get_piece_a(r, c)

                    if piece_a_coordonnee != '..' and \
                            ((humain_joueur == 'Blanc' and piece_a_coordonnee.startswith('B')) or \
                             (humain_joueur == 'Noir' and piece_a_coordonnee.startswith('N'))):
                        position_piece_selectionnee = (r, c)
                        symbole_piece_selectionnee = piece_a_coordonnee
                    else:
                        print("Ce n'est pas une de vos pièces ou la case est vide. Réessayez.")

                coups_possibles = self.get_coups_possibles(symbole_piece_selectionnee, position_piece_selectionnee[0],
                                                           position_piece_selectionnee[1], humain_joueur, self.plateau)

                if not coups_possibles:
                    print("Cette pièce n'a aucun coup valide. Choisissez une autre pièce.")
                    continue

                print(f"Coups possibles pour {symbole_piece_selectionnee} :")
                for coup_r, coup_c in coups_possibles:
                    print(f"- {self.unparse_coordonnee(coup_r, coup_c)}", end=" ")
                print()

                position_coup_cible = None
                while position_coup_cible is None:
                    coordonnee_cible_str = self.obtenir_saisie_joueur(
                        "Entrez la case de destination (e.g., B2) : ",
                        self.est_coordonnee_valide,
                        "Coordonnée invalide. Réessayez."
                    )
                    fin_r, fin_c = self.parse_coordonnee(coordonnee_cible_str)
                    if (fin_r, fin_c) in coups_possibles:
                        position_coup_cible = (fin_r, fin_c)
                    else:
                        print("Coup invalide pour cette pièce. Réessayez.")

                resultat_coup, success = self.appliquer_coup(self.plateau, position_piece_selectionnee[0],
                                                             position_piece_selectionnee[1], position_coup_cible[0],
                                                             position_coup_cible[1], humain_joueur)

                if success:
                    self.plateau = resultat_coup['nouveau_plateau']
                    if resultat_coup['capture']:
                        print(f"Vous avez capturé {resultat_coup['symbole_piece_capturee']} !")
                        self.nb_coups_depuis_capture = 0
                    else:
                        self.nb_coups_depuis_capture += 1
                else:
                    print("Coup invalide. Cela ne devrait pas arriver après la validation des coups possibles.")

                self.joueur_actuel = ia_joueur  # Passe au joueur IA


# Pour lancer le jeu
if __name__ == "__main__":
    jeu = Chessquitto()
    jeu.jouer_partie()
