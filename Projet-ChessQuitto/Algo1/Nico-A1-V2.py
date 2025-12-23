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

# L'ordre de placement pour l'IA
ORDRE_STRATEGIQUE_IA = ['Cavalier', 'Fou', 'Tour', 'Reine']

profondeur_jeu = 7

# Mappages
SYMBOLE_VERS_NOM = {sym: nom for nom, syms in PIECES.items() for sym in syms[:2]}
NOM_VERS_SYMBOLE = {nom: (sym_b, sym_n) for nom, (sym_b, sym_n, _) in PIECES.items()}


class Chessquitto:
    def __init__(self):
        self.plateau = [['..' for _ in range(TAILLE_PLATEAU)] for _ in range(TAILLE_PLATEAU)]
        self.joueur_actuel = 'Blanc'
        self.pieces_joueurs = {'Blanc': [], 'Noir': []}
        self.pieces_capturees = {'Blanc': [], 'Noir': []}
        self.nb_coups_depuis_capture = 0
        self.phase_jeu = 'placement'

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
        print("\n    " + " ".join([f"{col}." for col in COLONNES]))
        print("  " + "---" * TAILLE_PLATEAU)
        for r in range(TAILLE_PLATEAU):
            row_display = [self.plateau[r][c] for c in range(TAILLE_PLATEAU)]
            print(f".{LIGNES[r]}|{' '.join(row_display)}|")
        print("  " + "---" * TAILLE_PLATEAU)

    def est_coordonnee_valide(self, coord_str):
        if len(coord_str) != 2: return False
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
        pieces = []
        for r in range(TAILLE_PLATEAU):
            for c in range(TAILLE_PLATEAU):
                symbole = plateau_a_utiliser[r][c]
                if symbole != '..':
                    is_white = symbole.startswith('B')
                    if (couleur_joueur == 'Blanc' and is_white) or \
                       (couleur_joueur == 'Noir' and not is_white):
                        pieces.append((symbole, (r, c)))
        return pieces

    def est_piece_adversaire(self, joueur_actuel, symbole_piece_cible):
        if symbole_piece_cible == '..': return False
        if joueur_actuel == 'Blanc' and symbole_piece_cible.startswith('N'): return True
        if joueur_actuel == 'Noir' and symbole_piece_cible.startswith('B'): return True
        return False

    def get_valeur_piece(self, symbole_piece):
        if symbole_piece == '..': return 0
        nom_piece = SYMBOLE_VERS_NOM.get(symbole_piece)
        if nom_piece: return PIECES[nom_piece][2]
        return 0

    def get_coups_possibles(self, symbole_piece, debut_r, debut_c, couleur_joueur, plateau_etat):
        coups = []
        nom_piece = SYMBOLE_VERS_NOM.get(symbole_piece)

        def est_coup_valide(r, c):
            if not (0 <= r < TAILLE_PLATEAU and 0 <= c < TAILLE_PLATEAU): return False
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
                if plateau_etat[r][c] != '..': break
                r, c = r + dr, c + dc

        if nom_piece == 'Reine':
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0: continue
                    ajouter_coups_glissants(dr, dc)
        elif nom_piece == 'Tour':
            for dr, dc in [(0, 1), (0, -1), (1, 0), (-1, 0)]: ajouter_coups_glissants(dr, dc)
        elif nom_piece == 'Fou':
            for dr, dc in [(1, 1), (1, -1), (-1, 1), (-1, -1)]: ajouter_coups_glissants(dr, dc)
        elif nom_piece == 'Cavalier':
            coups_cavalier = [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]
            for dr, dc in coups_cavalier:
                r, c = debut_r + dr, debut_c + dc
                if est_coup_valide(r, c):
                    coups.append((r,c))
        return coups
    
    def appliquer_coup(self, plateau_etat, debut_r, debut_c, fin_r, fin_c, couleur_joueur):
        nouveau_plateau = [row[:] for row in plateau_etat]
        piece_a_deplacer = nouveau_plateau[debut_r][debut_c]
        piece_cible = nouveau_plateau[fin_r][fin_c]
        resultat_coup = {'capture': False, 'symbole_piece_capturee': None, 'nouveau_plateau': nouveau_plateau}
        if piece_cible != '..':
            if self.est_piece_adversaire(couleur_joueur, piece_cible):
                resultat_coup['capture'] = True
                resultat_coup['symbole_piece_capturee'] = piece_cible
            else:
                return None, False
        nouveau_plateau[fin_r][fin_c] = piece_a_deplacer
        nouveau_plateau[debut_r][debut_c] = '..'
        resultat_coup['nouveau_plateau'] = nouveau_plateau
        return resultat_coup, True

    def verifier_fin_partie(self, plateau_etat, nb_coups_depuis_capture_val):
        pieces_blanches_sur_plateau = self.get_pieces_joueur_sur_plateau('Blanc', plateau_etat)
        pieces_noires_sur_plateau = self.get_pieces_joueur_sur_plateau('Noir', plateau_etat)
        if not pieces_blanches_sur_plateau: return True, 'Noir'
        if not pieces_noires_sur_plateau: return True, 'Blanc'
        if nb_coups_depuis_capture_val >= 5:
            valeur_blanche = sum(self.get_valeur_piece(p_sym) for p_sym, _ in pieces_blanches_sur_plateau)
            valeur_noire = sum(self.get_valeur_piece(p_sym) for p_sym, _ in pieces_noires_sur_plateau)
            if valeur_blanche > valeur_noire: return True, 'Blanc'
            elif valeur_noire > valeur_blanche: return True, 'Noir'
            else: return True, 'Nul'
        return False, None

    def obtenir_saisie_joueur(self, invite, fonction_validation, message_erreur):
        while True:
            user_input = input(invite).strip().upper()
            if fonction_validation(user_input): return user_input
            else: print(message_erreur)

    def _get_attaques_pour_piece(self, symbole_piece, r, c, plateau_etat):
        """Helper pour obtenir les attaques d'une seule pièce sans obstacle ami."""
        plateau_simule = [row[:] for row in plateau_etat]
        # Pour les pièces glissantes, on ignore les pièces amies sur le chemin
        # en faisant comme si la case de départ était vide.
        plateau_simule[r][c] = '..' 
        couleur_piece = 'Blanc' if symbole_piece.startswith('B') else 'Noir'
        return set(self.get_coups_possibles(symbole_piece, r, c, couleur_piece, plateau_simule))

    def evaluer_placement_coup(self, symbole_piece, pos_placement, ia_couleur):
        """Évalue le score d'un placement potentiel."""
        score = 0
        r, c = pos_placement
        
        # Simuler le placement pour l'évaluation
        plateau_simule = [row[:] for row in self.plateau]
        plateau_simule[r][c] = symbole_piece

        if ia_couleur == 'Blanc':
            # STRATÉGIE BLANCHE : ATTAQUE, CONTRÔLE CENTRAL
            # Bonus de mobilité
            score += len(self._get_attaques_pour_piece(symbole_piece, r, c, plateau_simule)) * 5
            # Bonus de contrôle central
            dist_centre = abs(r - 1.5) + abs(c - 1.5)
            score += (3 - dist_centre) * 10
            
        else: # ia_couleur == 'Noir'
            # STRATÉGIE NOIRE : FORTERESSE, SÉCURITÉ, PROTECTION
            # 1. Sécurité : La case est-elle attaquée ?
            cases_attaques_par_blanc = self.get_cases_attaquees(plateau_simule, 'Blanc')
            if pos_placement in cases_attaques_par_blanc:
                return -1000  # Pénalité très lourde

            # 2. Protection : La pièce protège-t-elle des alliés importants ?
            pieces_noires_plateau = self.get_pieces_joueur_sur_plateau('Noir', plateau_simule)
            pos_cavalier = next((pos for sym, pos in pieces_noires_plateau if sym == 'NC'), None)
            pos_fou = next((pos for sym, pos in pieces_noires_plateau if sym == 'NF'), None)

            attaques_depuis_placement = self._get_attaques_pour_piece(symbole_piece, r, c, plateau_simule)

            # Le fou protège le cavalier
            if symbole_piece == 'NF' and pos_cavalier and pos_cavalier in attaques_depuis_placement:
                score += 100
            
            # La tour ou la reine protège le cavalier et/ou le fou
            if symbole_piece in ['NT', 'NR']:
                if pos_cavalier and pos_cavalier in attaques_depuis_placement:
                    score += 100 # Priorité au cavalier
                if pos_fou and pos_fou in attaques_depuis_placement:
                    score += 60 # Bonus pour le fou

        return score


    def choisir_meilleur_placement(self, ia_couleur):
        """Choisit le meilleur placement en utilisant la fonction d'évaluation."""
        pieces_placees = 4 - len(self.pieces_joueurs[ia_couleur])
        nom_piece_a_placer = ORDRE_STRATEGIQUE_IA[pieces_placees]
        symbole_piece = NOM_VERS_SYMBOLE[nom_piece_a_placer][0 if ia_couleur == 'Blanc' else 1]

        meilleur_coup = None
        meilleur_score = -math.inf
        
        cases_vides = [(r, c) for r in range(TAILLE_PLATEAU) for c in range(TAILLE_PLATEAU) if self.plateau[r][c] == '..']

        for pos in cases_vides:
            score = self.evaluer_placement_coup(symbole_piece, pos, ia_couleur)
            if score > meilleur_score:
                meilleur_score = score
                meilleur_coup = pos

        return symbole_piece, meilleur_coup

    def alpha_beta(self, plateau_etat, profondeur, alpha, beta, est_joueur_max, nb_coups_depuis_capture_val, ia_joueur_couleur):
        partie_finie, gagnant = self.verifier_fin_partie(plateau_etat, nb_coups_depuis_capture_val)
        if profondeur == 0 or partie_finie:
            joueur_eval = ia_joueur_couleur if est_joueur_max else ('Blanc' if ia_joueur_couleur == 'Noir' else 'Noir')
            return self.evaluer_plateau_capture(plateau_etat, joueur_eval), None

        couleur_joueur_tour = ia_joueur_couleur if est_joueur_max else ('Noir' if ia_joueur_couleur == 'Blanc' else 'Blanc')
        
        if est_joueur_max: max_eval, meilleur_coup = -math.inf, None
        else: min_eval, meilleur_coup = math.inf, None

        pieces_sur_plateau = self.get_pieces_joueur_sur_plateau(couleur_joueur_tour, plateau_etat)
        tous_les_coups = []
        for symbole_piece, (r, c) in pieces_sur_plateau:
            for fin_r, fin_c in self.get_coups_possibles(symbole_piece, r, c, couleur_joueur_tour, plateau_etat):
                tous_les_coups.append(((r, c), (fin_r, fin_c)))

        if not tous_les_coups:
            joueur_eval = ia_joueur_couleur if est_joueur_max else ('Blanc' if ia_joueur_couleur == 'Noir' else 'Noir')
            return self.evaluer_plateau_capture(plateau_etat, joueur_eval), None

        for debut, fin in tous_les_coups:
            resultat_coup, success = self.appliquer_coup(plateau_etat, debut[0], debut[1], fin[0], fin[1], couleur_joueur_tour)
            if not success: continue
            
            nouveau_plateau = resultat_coup['nouveau_plateau']
            nouv_nb_coups_depuis_capture = 0 if resultat_coup['capture'] else nb_coups_depuis_capture_val + 1
            
            eval, _ = self.alpha_beta(nouveau_plateau, profondeur - 1, alpha, beta, not est_joueur_max, nouv_nb_coups_depuis_capture, ia_joueur_couleur)

            if est_joueur_max:
                if eval > max_eval: max_eval, meilleur_coup = eval, (debut, fin)
                alpha = max(alpha, eval)
            else:
                if eval < min_eval: min_eval, meilleur_coup = eval, (debut, fin)
                beta = min(beta, eval)
            
            if beta <= alpha: break
        
        return (max_eval if est_joueur_max else min_eval), meilleur_coup

    def evaluer_plateau_capture(self, plateau_etat, joueur_pour_eval):
        score_blanc, score_noir = 0, 0
        pieces_blanches = self.get_pieces_joueur_sur_plateau('Blanc', plateau_etat)
        pieces_noires = self.get_pieces_joueur_sur_plateau('Noir', plateau_etat)
        
        for symbole_piece, (r, c) in pieces_blanches:
            valeur_piece = self.get_valeur_piece(symbole_piece)
            score_blanc += valeur_piece

        for symbole_piece, (r, c) in pieces_noires:
            valeur_piece = self.get_valeur_piece(symbole_piece)
            score_noir += valeur_piece

        score = score_blanc - score_noir
        return -score if joueur_pour_eval == 'Noir' else score

    def get_cases_attaquees(self, plateau_etat, couleur_attaquant):
        cases_attaquees = set()
        for symbole_piece, (r, c) in self.get_pieces_joueur_sur_plateau(couleur_attaquant, plateau_etat):
            cases_attaquees.update(self._get_attaques_pour_piece(symbole_piece, r, c, plateau_etat))
        return cases_attaquees
    
    def jouer_partie(self):
        self.initialiser_plateau()
        ia_commence_input = self.obtenir_saisie_joueur("L'IA commence ? (O/N): ", lambda x: x in ['O', 'N'], "Saisie incorrecte. 'O' ou 'N'.").upper()
        ia_commence = (ia_commence_input == 'O')
        ia_joueur = 'Blanc' if ia_commence else 'Noir'
        humain_joueur = 'Noir' if ia_commence else 'Blanc'
        print(f"\nIA: {ia_joueur}, Humain: {humain_joueur}.")

        # --- Phase de placement ---
        print("\n--- Phase de placement ---")
        for i in range(len(PIECES) * 2):
            self.afficher_plateau()
            joueur_actuel_placement = 'Blanc' if (i % 2 == 0) else 'Noir'
            print(f"\nTour de {joueur_actuel_placement} (placement).")

            if joueur_actuel_placement == ia_joueur:
                print("L'IA réfléchit où placer sa pièce...")
                piece_a_placer, pos = self.choisir_meilleur_placement(ia_joueur)
                
                if piece_a_placer and pos:
                    self.plateau[pos[0]][pos[1]] = piece_a_placer
                    self.pieces_joueurs[ia_joueur].remove(piece_a_placer)
                    print(f"L'IA a placé {piece_a_placer} en {self.unparse_coordonnee(pos[0], pos[1])}.")
                else:
                    print("L'IA n'a pas pu placer de pièce.")
                    break
            else: # Tour de l'humain
                pieces_disponibles = self.pieces_joueurs[humain_joueur]
                if not pieces_disponibles: continue
                
                print(f"Pièces disponibles : {pieces_disponibles}")
                piece_a_placer_humain = self.obtenir_saisie_joueur(
                    "Quelle pièce voulez-vous placer ? ",
                    lambda p: p in pieces_disponibles,
                    "Pièce invalide ou déjà placée. Réessayez."
                )

                while True:
                    coordonnee_cible = self.obtenir_saisie_joueur("Où la placer (ex: A1) ? ", self.est_coordonnee_valide, "Coordonnée invalide.")
                    r, c = self.parse_coordonnee(coordonnee_cible)
                    if self.get_piece_a(r, c) == '..':
                        self.plateau[r][c] = piece_a_placer_humain
                        self.pieces_joueurs[humain_joueur].remove(piece_a_placer_humain)
                        break
                    else:
                        print("Case déjà occupée.")

        # --- Phase de capture ---
        self.phase_jeu = 'capture'
        print("\n--- Phase de capture ---")
        self.joueur_actuel = 'Blanc'

        while True:
            self.afficher_plateau()
            partie_finie, gagnant = self.verifier_fin_partie(self.plateau, self.nb_coups_depuis_capture)
            if partie_finie:
                print("\n--- Partie terminée ---")
                if gagnant == 'Nul': print("Match nul !")
                else: print(f"Le joueur {gagnant} a gagné !")
                break

            print(f"\nTour de {self.joueur_actuel}.")
            if self.joueur_actuel == ia_joueur:
                print("L'IA réfléchit...")
                _, meilleur_coup = self.alpha_beta(self.plateau, profondeur_jeu, -math.inf, math.inf, True, self.nb_coups_depuis_capture, ia_joueur)
                if meilleur_coup:
                    (dr, dc), (fr, fc) = meilleur_coup
                    piece = self.get_piece_a(dr, dc)
                    print(f"L'IA déplace {piece} de {self.unparse_coordonnee(dr, dc)} à {self.unparse_coordonnee(fr, fc)}.")
                    res, success = self.appliquer_coup(self.plateau, dr, dc, fr, fc, ia_joueur)
                    if success:
                        self.plateau = res['nouveau_plateau']
                        if res['capture']:
                            print(f"L'IA a capturé {res['symbole_piece_capturee']} !")
                            self.nb_coups_depuis_capture = 0
                        else: self.nb_coups_depuis_capture += 1
                else:
                    print("L'IA ne trouve aucun coup valide.")
                    break
            else: # Tour de l'humain
                while True:
                    coord_piece_str = self.obtenir_saisie_joueur("Pièce à déplacer (ex: A1): ", self.est_coordonnee_valide, "Coordonnée invalide.")
                    r, c = self.parse_coordonnee(coord_piece_str)
                    piece = self.get_piece_a(r, c)
                    if piece != '..' and not self.est_piece_adversaire(humain_joueur, piece):
                        coups = self.get_coups_possibles(piece, r, c, humain_joueur, self.plateau)
                        if not coups:
                            print("Cette pièce n'a aucun coup possible. Choisissez-en une autre.")
                            continue
                        
                        print(f"Coups possibles pour {piece}: {[self.unparse_coordonnee(cr, cc) for cr, cc in coups]}")
                        coord_cible_str = self.obtenir_saisie_joueur("Destination (ex: B2): ", self.est_coordonnee_valide, "Coordonnée invalide.")
                        fr, fc = self.parse_coordonnee(coord_cible_str)

                        if (fr, fc) in coups:
                            res, success = self.appliquer_coup(self.plateau, r, c, fr, fc, humain_joueur)
                            if success:
                                self.plateau = res['nouveau_plateau']
                                if res['capture']:
                                    print(f"Vous avez capturé {res['symbole_piece_capturee']} !")
                                    self.nb_coups_depuis_capture = 0
                                else: self.nb_coups_depuis_capture += 1
                                break
                        else: print("Coup invalide.")
                    else: print("Case vide ou pièce adverse.")

            self.joueur_actuel = 'Noir' if self.joueur_actuel == 'Blanc' else 'Blanc'

# Pour lancer le jeu
if __name__ == "__main__":
    jeu = Chessquitto()
    jeu.jouer_partie()