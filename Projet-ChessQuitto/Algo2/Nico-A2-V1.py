import math

# --- Constantes du Jeu ---
TAILLE_PLATEAU = 4
COLONNES = ['A', 'B', 'C', 'D']
LIGNES = ['1', '2', '3', '4']

PIECES = {
    # 'Reine': ('BR', 'NR', 900),  # Reine supprimée
    'Tour': ('BT', 'NT', 500),
    'Fou': ('BF', 'NF', 330),
    'Cavalier': ('BC', 'NC', 320),
    'Pion': ('BP', 'NP', 100)  # Ajout du Pion avec sa valeur stratégique
}

# Nouvelles valeurs pour le comptage final des points (sans la Reine, avec le Pion)
PIECE_FINAL_VALUES = {
    # 'Reine': 5, # Reine supprimée
    'Tour': 4,
    'Cavalier': 3,
    'Fou': 2,
    'Pion': 1  # Valeur finale du Pion
}

ORDRE_STRATEGIQUE_BLANC = ['Tour', 'Cavalier', 'Fou', 'Pion']   # Ordre ajusté sans la Reine
ORDRE_STRATEGIQUE_NOIR = ['Tour', 'Fou', 'Cavalier', 'Pion']     # Ordre ajusté sans la Reine

# Profondeur de recherche de l'IA. 6 est un bon équilibre entre force et vitesse.
profondeur_jeu = 6

# Mappages pour la conversion des noms et symboles
SYMBOLE_VERS_NOM = {sym: nom for nom, syms in PIECES.items() for sym in syms[:2]}
NOM_VERS_SYMBOLE = {nom: (sym_b, sym_n) for nom, (sym_b, sym_n, _) in PIECES.items()}


class Chessquitto:
    """
    Classe principale du jeu, contenant toute la logique, y compris une IA performante.
    """
    def __init__(self):
        self.plateau = [['..' for _ in range(TAILLE_PLATEAU)] for _ in range(TAILLE_PLATEAU)]
        self.joueur_actuel = 'Blanc'
        self.pieces_joueurs = {'Blanc': [], 'Noir': []}
        self.nb_coups_depuis_capture = 0
        self.phase_jeu = 'placement'

    def initialiser_plateau(self):
        self.plateau = [['..' for _ in range(TAILLE_PLATEAU)] for _ in range(TAILLE_PLATEAU)]
        self.joueur_actuel = 'Blanc'
        self.pieces_joueurs = {
            'Blanc': ['BP', 'BT', 'BF', 'BC'], # Remplacé BR par BP
            'Noir': ['NP', 'NT', 'NF', 'NC']   # Remplacé NR par NP
        }
        self.nb_coups_depuis_capture = 0
        self.phase_jeu = 'placement'

    def afficher_plateau(self):
        print("\n    " + " ".join([f"{col}." for col in COLONNES]))
        print("  " + "---" * TAILLE_PLATEAU)
        for r in range(TAILLE_PLATEAU):
            print(f".{LIGNES[r]}|{' '.join(self.plateau[r][c] for c in range(TAILLE_PLATEAU))}|")
        print("  " + "---" * TAILLE_PLATEAU)

    # --- Fonctions utilitaires ---
    def est_coordonnee_valide(self, coord_str):
        return len(coord_str) == 2 and coord_str[0].upper() in COLONNES and coord_str[1] in LIGNES

    def parse_coordonnee(self, coord_str):
        return LIGNES.index(coord_str[1]), COLONNES.index(coord_str[0].upper())

    def unparse_coordonnee(self, r, c):
        return f"{COLONNES[c]}{LIGNES[r]}"

    def get_piece_a(self, r, c):
        return self.plateau[r][c] if 0 <= r < TAILLE_PLATEAU and 0 <= c < TAILLE_PLATEAU else None

    def get_pieces_joueur_sur_plateau(self, couleur_joueur, plateau_etat):
        pieces = []
        for r in range(TAILLE_PLATEAU):
            for c in range(TAILLE_PLATEAU):
                symbole = plateau_etat[r][c]
                if symbole != '..':
                    if (couleur_joueur == 'Blanc') == symbole.startswith('B'):
                        pieces.append((symbole, (r, c)))
        return pieces

    def est_piece_adversaire(self, joueur_actuel, symbole_piece_cible):
        if symbole_piece_cible == '..': return False
        return (joueur_actuel == 'Blanc') != symbole_piece_cible.startswith('B')

    def get_valeur_piece(self, symbole_piece, for_scoring=False):
        """
        Retourne la valeur d'une pièce.
        Si for_scoring est True, retourne la valeur pour le comptage final des points.
        Sinon, retourne la valeur stratégique utilisée par l'IA.
        """
        if symbole_piece == '..': return 0
        nom_piece = SYMBOLE_VERS_NOM.get(symbole_piece)
        if for_scoring:
            return PIECE_FINAL_VALUES.get(nom_piece, 0)
        else:
            return PIECES.get(nom_piece, [0,0,0])[2]

    # --- Logique de Mouvement (Corrigée et Robuste) ---
    def get_coups_possibles(self, symbole_piece, debut_r, debut_c, couleur_joueur, plateau_etat):
        coups = []
        nom_piece = SYMBOLE_VERS_NOM.get(symbole_piece)

        def est_coup_valide(r, c):
            if not (0 <= r < TAILLE_PLATEAU and 0 <= c < TAILLE_PLATEAU): return False
            piece_cible = plateau_etat[r][c]
            if piece_cible != '..':
                if (couleur_joueur == 'Blanc') == piece_cible.startswith('B'):
                    return False
            return True
        
        def est_capture_valide(r, c):
            if not (0 <= r < TAILLE_PLATEAU and 0 <= c < TAILLE_PLATEAU): return False
            piece_cible = plateau_etat[r][c]
            # La capture est valide seulement s'il y a une pièce adverse
            return piece_cible != '..' and self.est_piece_adversaire(couleur_joueur, piece_cible)


        def ajouter_coups_glissants(dr, dc):
            r, c = debut_r + dr, debut_c + dc
            while est_coup_valide(r, c):
                coups.append((r, c))
                if plateau_etat[r][c] != '..': break
                r, c = r + dr, c + dc
        
        # Logique de mouvement pour les pièces existantes
        if nom_piece == 'Tour':
            for dr, dc in [(0, 1), (0, -1), (1, 0), (-1, 0)]: ajouter_coups_glissants(dr, dc)
        elif nom_piece == 'Fou':
            for dr, dc in [(1, 1), (1, -1), (-1, 1), (-1, -1)]: ajouter_coups_glissants(dr, dc)
        elif nom_piece == 'Cavalier':
            coups_cavalier = [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]
            for dr, dc in coups_cavalier:
                r, c = debut_r + dr, debut_c + dc
                if est_coup_valide(r, c):
                    coups.append((r, c))
        # NOUVELLE LOGIQUE POUR LE PION
        elif nom_piece == 'Pion':
            # Mouvement avant/arrière d'une seule case
            for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]: # Haut, Bas, Gauche, Droite
                r, c = debut_r + dr, debut_c + dc
                if est_coup_valide(r, c) and plateau_etat[r][c] == '..': # Le pion ne capture pas en ligne droite
                    coups.append((r, c))
            
            # Capture en diagonale (4 directions)
            for dr, dc in [(-1, -1), (-1, 1), (1, -1), (1, 1)]: # Diagonales
                r, c = debut_r + dr, debut_c + dc
                if est_capture_valide(r, c): # Le pion capture si une pièce adverse est sur la diagonale
                    coups.append((r, c))

        return coups

    def get_cases_attaquees(self, plateau_etat, couleur_attaquant):
        cases_attaquees = set()
        pieces = self.get_pieces_joueur_sur_plateau(couleur_attaquant, plateau_etat)
        for symbole, (r, c) in pieces:
            # On utilise get_coups_possibles car il définit les cases qu'une pièce peut "atteindre", ce qui est sa zone d'attaque.
            cases_attaquees.update(self.get_coups_possibles(symbole, r, c, couleur_attaquant, plateau_etat))
        return cases_attaquees
    
    def est_case_defendue(self, plateau_simule, r, c, couleur_attaquant):
        """Vérifie si une case (r,c) est défendue par une pièce de couleur_attaquant."""
        pieces_alliees = self.get_pieces_joueur_sur_plateau(couleur_attaquant, plateau_simule)
        for symbole_allie, (ar, ac) in pieces_alliees:
            if (r, c) in self.get_coups_possibles(symbole_allie, ar, ac, couleur_attaquant, plateau_simule):
                return True
        return False

    # --- Logique de l'Intelligence Artificielle ---

    def evaluer_placement_coup(self, symbole_piece_a_placer, pos_placement, ia_couleur, plateau_simule):
        """Évalue un placement selon une stratégie (agressive ou défensive)."""
        score = 0
        r, c = pos_placement
        nom_piece_a_placer = SYMBOLE_VERS_NOM[symbole_piece_a_placer]
        
        couleur_adversaire = 'Noir' if ia_couleur == 'Blanc' else 'Blanc'
        
        # Pénalité si la pièce est placée sur une case attaquée par l'adversaire
        if (r,c) in self.get_cases_attaquees(plateau_simule, couleur_adversaire):
            score -= self.get_valeur_piece(symbole_piece_a_placer) * 10 # Forte pénalité si en prise

        # BONUS DE DÉFENSE: Inciter à créer des structures où les pièces se protègent.
        if self.est_case_defendue(plateau_simule, r, c, ia_couleur):
            score += self.get_valeur_piece(symbole_piece_a_placer) * 5 # Bonus pour une pièce défendue

        attaques_depuis_placement = self.get_coups_possibles(symbole_piece_a_placer, r, c, ia_couleur, plateau_simule)
        
        if ia_couleur == 'Blanc':
            # STRATÉGIE BLANCHE (Agressive): Mobilité, Contrôle central, Menaces.
            
            # Bonus pour la mobilité
            score += len(attaques_depuis_placement) * 10
            
            # Bonus pour le contrôle du centre (les 4 cases centrales)
            if (r,c) in [(1,1), (1,2), (2,1), (2,2)]:
                score += 50
            
            # Bonus pour menacer des pièces adverses
            for fr, fc in attaques_depuis_placement:
                if self.est_piece_adversaire(ia_couleur, plateau_simule[fr][fc]):
                    score += self.get_valeur_piece(plateau_simule[fr][fc]) * 15 # Plus incitatif à menacer
            
            # Bonus pour attaquer une case déjà attaquée par l'adversaire (contre-attaque)
            cases_attaquees_par_noir = self.get_cases_attaquees(plateau_simule, 'Noir')
            if (r,c) in cases_attaquees_par_noir:
                score += 30 # Bon pour contester le contrôle adverse
            
            # Préférence pour placer les tours sur les colonnes extérieures ou centrales pour White
            if nom_piece_a_placer == 'Tour' and (c == 0 or c == TAILLE_PLATEAU - 1 or c == 1 or c == TAILLE_PLATEAU - 2):
                score += 15
            
            # Le pion (pour les Blancs) peut être placé pour avancer vers l'adversaire
            if nom_piece_a_placer == 'Pion':
                score += (TAILLE_PLATEAU - 1 - r) * 5 # Plus le pion est en avant, plus le score est élevé (pour Blanc)


        else: # ia_couleur == 'Noir'
            # STRATÉGIE NOIRE (Défensive): Sécurité, Forteresse.
            
            # Préférence pour les bords pour créer une forteresse (moins de cases à défendre)
            dist_centre = abs(r - 1.5) + abs(c - 1.5)
            score += dist_centre * 10 
            
            # Bonus spécifique pour la forteresse: Cavalier/Fou/Pion défendu par Tour
            if nom_piece_a_placer in ['Cavalier', 'Fou', 'Pion']:
                # Vérifier si la pièce peut être défendue par une Tour déjà placée
                pieces_alliees_deja_placees = [p_sym for p_sym, p_pos in self.get_pieces_joueur_sur_plateau(ia_couleur, plateau_simule) if p_pos != pos_placement]
                
                # Simuler le placement de la pièce pour vérifier si elle est défendue
                temp_plateau = [row[:] for row in plateau_simule]
                temp_plateau[r][c] = symbole_piece_a_placer

                # Vérifier si la pièce placée est défendue par une Tour ALLIEE
                for piece_alliee_sym, (pr, pc) in self.get_pieces_joueur_sur_plateau(ia_couleur, temp_plateau):
                    if piece_alliee_sym == NOM_VERS_SYMBOLE['Tour'][1]: # Seule la Tour noire
                        if (r,c) in self.get_coups_possibles(piece_alliee_sym, pr, pc, ia_couleur, temp_plateau):
                            score += 150 # Très gros bonus si la pièce est défendue par Tour
                            break
            
            # Inciter la Tour à défendre
            if nom_piece_a_placer == 'Tour':
                # Bonus si elle peut défendre un Cavalier, Fou ou Pion
                for piece_alliee_sym, (pr, pc) in self.get_pieces_joueur_sur_plateau(ia_couleur, plateau_simule):
                    if SYMBOLE_VERS_NOM[piece_alliee_sym] in ['Cavalier', 'Fou', 'Pion']:
                        # Simuler le placement de la Tour
                        temp_plateau = [row[:] for row in plateau_simule]
                        temp_plateau[r][c] = symbole_piece_a_placer
                        if (pr, pc) in self.get_coups_possibles(symbole_piece_a_placer, r, c, ia_couleur, temp_plateau):
                            score += 100 # Bon bonus pour défendre les pièces clés

            # Les Noirs préfèrent des positions moins exposées
            score += (TAILLE_PLATEAU * 2 - len(attaques_depuis_placement)) * 5 # Moins de mobilité est parfois acceptable pour la sécurité

            # Le pion (pour les Noirs) peut être placé pour défendre ou créer un mur
            if nom_piece_a_placer == 'Pion':
                score += r * 5 # Plus le pion est en arrière, plus le score est élevé (pour Noir)

        return score

    def choisir_meilleur_placement(self, ia_couleur):
        """Choisit le meilleur placement en utilisant la fonction d'évaluation."""
        ordre = ORDRE_STRATEGIQUE_BLANC if ia_couleur == 'Blanc' else ORDRE_STRATEGIQUE_NOIR
        
        # Trouver la première pièce non encore placée pour le joueur actuel
        nom_piece_a_placer = None
        for nom_p in ordre:
            sym_p = NOM_VERS_SYMBOLE[nom_p][0 if ia_couleur == 'Blanc' else 1]
            if sym_p in self.pieces_joueurs[ia_couleur]:
                nom_piece_a_placer = nom_p
                break
        
        if nom_piece_a_placer is None: # Toutes les pièces sont déjà placées
            return None, None

        symbole_piece = NOM_VERS_SYMBOLE[nom_piece_a_placer][0 if ia_couleur == 'Blanc' else 1]

        meilleur_coup, meilleur_score = None, -math.inf
        
        for r in range(TAILLE_PLATEAU):
            for c in range(TAILLE_PLATEAU):
                if self.plateau[r][c] == '..':
                    # Simuler le placement
                    plateau_simule = [row[:] for row in self.plateau]
                    plateau_simule[r][c] = symbole_piece
                    
                    score = self.evaluer_placement_coup(symbole_piece, (r,c), ia_couleur, plateau_simule)
                    
                    if score > meilleur_score:
                        meilleur_score, meilleur_coup = score, (r,c)
        return symbole_piece, meilleur_coup

    def evaluer_plateau(self, plateau_etat, joueur_pour_eval, est_capture_recemment=False):
        """Heuristique avancée pour évaluer la qualité d'une position pendant la phase de capture."""
        score_blanc, score_noir = 0, 0
        
        couleur_adverse_pour_eval = 'Noir' if joueur_pour_eval == 'Blanc' else 'Blanc'

        # 1. ÉVALUATION DU MATÉRIEL
        pieces_blanches = self.get_pieces_joueur_sur_plateau('Blanc', plateau_etat)
        pieces_noires = self.get_pieces_joueur_sur_plateau('Noir', plateau_etat)
        
        # BONUS TRÈS ÉLEVÉ SI TOUTES LES PIÈCES ADVERSES SONT CAPTURÉES (Victoire)
        if joueur_pour_eval == 'Blanc' and not pieces_noires:
            return math.inf # Score de victoire maximal
        if joueur_pour_eval == 'Noir' and not pieces_blanches:
            return math.inf # Score de victoire maximal (pour le joueur Noir)

        # Si le joueur adverse n'a plus de pièce, le score pour lui est négatif infini (défaite)
        if joueur_pour_eval == 'Blanc' and not pieces_blanches:
            return -math.inf
        if joueur_pour_eval == 'Noir' and not pieces_noires:
            return -math.inf
            
        score_blanc += sum(self.get_valeur_piece(p[0]) for p in pieces_blanches)
        score_noir += sum(self.get_valeur_piece(p[0]) for p in pieces_noires)
        
        # Bonus pour la capture récente
        if est_capture_recemment:
            if joueur_pour_eval == 'Blanc':
                score_blanc += 100 # Bonus pour l'agressivité et la capture
            else: # Noir
                score_noir += 100 # Bonus pour la défense active et la capture

        # 2. ÉVALUATION POSITIONNELLE (Mobilité, Contrôle, Menaces, Sécurité)
        mobilite_blanche, menaces_blanches, controle_blanc, securite_blanche = 0, 0, 0, 0
        for symbole, (r, c) in pieces_blanches:
            coups = self.get_coups_possibles(symbole, r, c, 'Blanc', plateau_etat)
            mobilite_blanche += len(coups)
            
            # Contrôle du centre
            if (r,c) in [(1,1), (1,2), (2,1), (2,2)]: controle_blanc += 1
            
            # Menaces sur l'adversaire
            for fr, fc in coups:
                if self.est_piece_adversaire('Blanc', plateau_etat[fr][fc]):
                    menaces_blanches += self.get_valeur_piece(plateau_etat[fr][fc]) * 0.8 # Plus incitatif
            
            # Sécurité de la pièce (est-elle défendue ?)
            if self.est_case_defendue(plateau_etat, r, c, 'Blanc'):
                securite_blanche += self.get_valeur_piece(symbole) * 0.1 # Petit bonus pour être défendu

            # Pénalité si la pièce est attaquée
            if (r,c) in self.get_cases_attaquees(plateau_etat, 'Noir'):
                securite_blanche -= self.get_valeur_piece(symbole) * 0.7 # Forte pénalité si en prise
            
            # Positionnement spécifique au pion pour les Blancs (avancer)
            if SYMBOLE_VERS_NOM[symbole] == 'Pion':
                securite_blanche += (TAILLE_PLATEAU - 1 - r) * 2 # Plus le pion est en avant (vers le bas), plus le bonus est grand

        mobilite_noire, menaces_noires, controle_noir, securite_noire = 0, 0, 0, 0
        for symbole, (r, c) in pieces_noires:
            coups = self.get_coups_possibles(symbole, r, c, 'Noir', plateau_etat)
            mobilite_noire += len(coups)
            
            # Contrôle du centre (moins important pour Noir)
            if (r,c) in [(1,1), (1,2), (2,1), (2,2)]: controle_noir += 0.5
            
            # Menaces sur l'adversaire
            for fr, fc in coups:
                if self.est_piece_adversaire('Noir', plateau_etat[fr][fc]):
                    menaces_noires += self.get_valeur_piece(plateau_etat[fr][fc]) * 0.7

            # Sécurité de la pièce (est-elle défendue ?)
            if self.est_case_defendue(plateau_etat, r, c, 'Noir'):
                securite_noire += self.get_valeur_piece(symbole) * 0.3 # Bonus plus important pour Noir

            # Pénalité si la pièce est attaquée
            if (r,c) in self.get_cases_attaquees(plateau_etat, 'Blanc'):
                securite_noire -= self.get_valeur_piece(symbole) * 1.0 # Pénalité très forte pour Noir si en prise
            
            # Positionnement spécifique au pion pour les Noirs (reculer/défendre)
            if SYMBOLE_VERS_NOM[symbole] == 'Pion':
                securite_noire += r * 2 # Plus le pion est en arrière (vers le haut), plus le bonus est grand
        
        # Combinaison des scores avec des poids pour équilibrer leur importance
        # Les poids sont ajustés pour refléter les stratégies agressives/défensives
        score_positionnel_blanc = (mobilite_blanche * 0.1) + (menaces_blanches * 0.2) + (controle_blanc * 0.3) + securite_blanche
        score_positionnel_noir = (mobilite_noire * 0.05) + (menaces_noires * 0.1) + (controle_noir * 0.1) + securite_noire
        
        score_total = (score_blanc - score_noir) + (score_positionnel_blanc - score_positionnel_noir)
        
        return score_total if joueur_pour_eval == 'Blanc' else -score_total

    def alpha_beta(self, plateau_etat, profondeur, alpha, beta, est_joueur_max, nb_coups_depuis_capture_val, ia_joueur_couleur):
        partie_finie, _ = self.verifier_fin_partie(plateau_etat, nb_coups_depuis_capture_val)
        
        # Déterminer la couleur du joueur dont c'est le tour dans cette itération de l'arbre
        couleur_actuelle_minmax = ia_joueur_couleur if est_joueur_max else ('Blanc' if ia_joueur_couleur == 'Noir' else 'Noir')
        
        # La couleur pour laquelle on évalue la position finale
        joueur_eval_final = ia_joueur_couleur # L'évaluation doit toujours être du point de vue de l'IA

        if profondeur == 0 or partie_finie:
            # Si c'est une feuille de l'arbre de recherche ou une fin de partie
            # Nous devons vérifier si le coup actuel a été une capture pour donner un bonus spécifique
            # C'est un peu délicat à passer dans alpha_beta car on simule des coups.
            # L'approche la plus simple est d'intégrer la vérification des pièces restantes dans evaluer_plateau.
            return self.evaluer_plateau(plateau_etat, joueur_eval_final), None

        meilleur_coup = None
        
        # Générer tous les coups possibles pour le joueur dont c'est le tour
        tous_les_coups_possibles = []
        for symbole, (r, c) in self.get_pieces_joueur_sur_plateau(couleur_actuelle_minmax, plateau_etat):
            for fin_r, fin_c in self.get_coups_possibles(symbole, r, c, couleur_actuelle_minmax, plateau_etat):
                tous_les_coups_possibles.append(((r, c), (fin_r, fin_c)))
        
        # Si aucun coup n'est possible, c'est un pat ou une fin de partie immédiate
        if not tous_les_coups_possibles:
            return self.evaluer_plateau(plateau_etat, joueur_eval_final), None

        if est_joueur_max: # Maximisation pour l'IA
            max_eval = -math.inf
            for (r, c), (fin_r, fin_c) in tous_les_coups_possibles:
                nouveau_plateau = [row[:] for row in plateau_etat] # Copie profonde
                piece_capt = nouveau_plateau[fin_r][fin_c] # Pièce potentiellement capturée
                
                nouv_nb_coups = nb_coups_depuis_capture_val + 1
                est_capture_ce_coup = False
                if piece_capt != '..': # Capture
                    nouv_nb_coups = 0
                    est_capture_ce_coup = True
                    
                nouveau_plateau[fin_r][fin_c] = nouveau_plateau[r][c]
                nouveau_plateau[r][c] = '..'
                
                # Passer l'information de capture à la fonction d'évaluation
                eval, _ = self.alpha_beta(nouveau_plateau, profondeur - 1, alpha, beta, False, nouv_nb_coups, ia_joueur_couleur)
                
                if eval > max_eval:
                    max_eval, meilleur_coup = eval, ((r, c), (fin_r, fin_c))
                alpha = max(alpha, eval)
                if beta <= alpha: break
            return max_eval, meilleur_coup
        else: # Minimisation pour l'adversaire
            min_eval = math.inf
            for (r, c), (fin_r, fin_c) in tous_les_coups_possibles:
                nouveau_plateau = [row[:] for row in plateau_etat] # Copie profonde
                piece_capt = nouveau_plateau[fin_r][fin_c] # Pièce potentiellement capturée

                nouv_nb_coups = nb_coups_depuis_capture_val + 1
                if piece_capt != '..': # Capture
                    nouv_nb_coups = 0

                nouveau_plateau[fin_r][fin_c] = nouveau_plateau[r][c]
                nouveau_plateau[r][c] = '..'
                
                eval, _ = self.alpha_beta(nouveau_plateau, profondeur - 1, alpha, beta, True, nouv_nb_coups, ia_joueur_couleur)
                
                if eval < min_eval:
                    min_eval, meilleur_coup = eval, ((r, c), (fin_r, fin_c))
                beta = min(beta, eval)
                if beta <= alpha: break
            return min_eval, meilleur_coup
            
    # --- Boucle de Jeu et Gestion de la Partie ---
    
    def appliquer_coup_et_mettre_a_jour(self, r_dep, c_dep, r_fin, c_fin):
        """Applique un coup au plateau principal et met à jour l'état du jeu."""
        piece_cible = self.plateau[r_fin][c_fin]
        if piece_cible != '..':
            print(f"Capture de la pièce {piece_cible} !")
            self.nb_coups_depuis_capture = 0
        else:
            self.nb_coups_depuis_capture += 1
            
        self.plateau[r_fin][c_fin] = self.plateau[r_dep][c_dep]
        self.plateau[r_dep][c_dep] = '..'
        self.joueur_actuel = 'Noir' if self.joueur_actuel == 'Blanc' else 'Blanc'

    def verifier_fin_partie(self, plateau_etat, nb_coups_depuis_capture_val):
        pieces_blanches = self.get_pieces_joueur_sur_plateau('Blanc', plateau_etat)
        pieces_noires = self.get_pieces_joueur_sur_plateau('Noir', plateau_etat)
        
        # Victoire par élimination de toutes les pièces
        if not pieces_blanches: return True, 'Noir' # Noir gagne
        if not pieces_noires: return True, 'Blanc' # Blanc gagne
        
        # Vérifier si un joueur n'a plus de coups possibles (Pat avec le pion)
        # Ceci est important pour l'état actuel de la partie, pas pour la simulation dans AlphaBeta
        # En AlphaBeta, cela est géré par l'évaluation du plateau à profondeur 0 ou fin de partie.
        if self.phase_jeu == 'capture':
            joueur_dont_cest_le_tour = self.joueur_actuel
            
            a_des_coups = False
            pieces_du_joueur = self.get_pieces_joueur_sur_plateau(joueur_dont_cest_le_tour, plateau_etat)
            for symbole, (r, c) in pieces_du_joueur:
                if self.get_coups_possibles(symbole, r, c, joueur_dont_cest_le_tour, plateau_etat):
                    a_des_coups = True
                    break
            if not a_des_coups:
                return True, 'Nul (Pat)'

        if nb_coups_depuis_capture_val >= 5:
            # Utilisez PIECE_FINAL_VALUES pour le comptage des points finaux
            valeur_blanche = sum(self.get_valeur_piece(p[0], for_scoring=True) for p in pieces_blanches)
            valeur_noire = sum(self.get_valeur_piece(p[0], for_scoring=True) for p in pieces_noires)
            if valeur_blanche > valeur_noire: return True, 'Blanc'
            elif valeur_noire > valeur_blanche: return True, 'Noir'
            else: return True, 'Nul (Score)'
        return False, None

    def obtenir_saisie_joueur(self, invite, fonction_validation, message_erreur):
        while True:
            user_input = input(invite).strip().upper()
            if fonction_validation(user_input): return user_input
            print(message_erreur)
    
    def jouer_partie(self):
        self.initialiser_plateau()
        ia_commence = self.obtenir_saisie_joueur("L'IA commence ? (O/N): ", lambda x: x in ['O', 'N'], "Saisie incorrecte.") == 'O'
        ia_joueur, humain_joueur = ('Blanc', 'Noir') if ia_commence else ('Noir', 'Blanc')
        print(f"\nIA: {ia_joueur}, Humain: {humain_joueur}.")

        # --- Phase de placement ---
        print("\n--- Phase de placement ---")
        # Les pièces restantes à placer pour chaque joueur
        pieces_a_placer_blanc = list(self.pieces_joueurs['Blanc'])
        pieces_a_placer_noir = list(self.pieces_joueurs['Noir'])

        for i in range(len(PIECES) * 2): # 4 pièces par joueur, donc 8 placements au total
            self.afficher_plateau()
            joueur_tour = 'Blanc' if (i % 2 == 0) else 'Noir'
            print(f"\nTour de {joueur_tour} (placement).")
            
            if joueur_tour == ia_joueur:
                print("L'IA réfléchit où placer sa pièce...")
                # La logique de choisir_meilleur_placement gère quelle pièce placer ensuite
                p_sym, pos = self.choisir_meilleur_placement(ia_joueur)
                if p_sym and pos:
                    self.plateau[pos[0]][pos[1]] = p_sym
                    # Supprimer la pièce de la liste des pièces à placer du joueur IA
                    if ia_joueur == 'Blanc':
                        pieces_a_placer_blanc.remove(p_sym)
                        self.pieces_joueurs['Blanc'] = pieces_a_placer_blanc
                    else:
                        pieces_a_placer_noir.remove(p_sym)
                        self.pieces_joueurs['Noir'] = pieces_a_placer_noir
                    print(f"L'IA a placé {p_sym} en {self.unparse_coordonnee(pos[0], pos[1])}.")
                else:
                    print("L'IA n'a plus de pièce à placer.") # Ne devrait pas arriver si le placement est bien géré
            else: # Tour de l'humain
                p_dispo = pieces_a_placer_blanc if humain_joueur == 'Blanc' else pieces_a_placer_noir
                if not p_dispo: 
                    print("Vous n'avez plus de pièce à placer.")
                    continue
                
                print(f"Pièces disponibles pour le placement: {p_dispo}")
                p_sym_input = self.obtenir_saisie_joueur(f"Choisir une pièce à placer parmi {p_dispo}: ", lambda p: p in p_dispo, "Pièce invalide ou déjà placée.")
                
                # Conversion du symbole saisi par l'humain en le symbole correct (B/N)
                nom_piece_saisie = SYMBOLE_VERS_NOM[p_sym_input]
                p_sym = NOM_VERS_SYMBOLE[nom_piece_saisie][0 if humain_joueur == 'Blanc' else 1]


                while True:
                    coord = self.obtenir_saisie_joueur("Où la placer (ex: A1)? ", self.est_coordonnee_valide, "Coordonnée invalide.")
                    r, c = self.parse_coordonnee(coord)
                    if self.get_piece_a(r, c) == '..':
                        self.plateau[r][c] = p_sym
                        # Supprimer la pièce de la liste des pièces à placer de l'humain
                        if humain_joueur == 'Blanc':
                            pieces_a_placer_blanc.remove(p_sym)
                            self.pieces_joueurs['Blanc'] = pieces_a_placer_blanc
                        else:
                            pieces_a_placer_noir.remove(p_sym)
                            self.pieces_joueurs['Noir'] = pieces_a_placer_noir
                        break
                    else: 
                        print("Case occupée. Veuillez choisir une case vide.")

        # --- Phase de capture ---
        self.phase_jeu = 'capture'
        print("\n--- Phase de capture ---")
        self.joueur_actuel = 'Blanc' 

        while True:
            self.afficher_plateau()
            # verifier_fin_partie doit être appelée avec le self.plateau actuel
            partie_finie, gagnant = self.verifier_fin_partie(self.plateau, self.nb_coups_depuis_capture)
            if partie_finie:
                print("\n--- Partie terminée ---")
                print(f"Résultat : {gagnant} gagne !")
                break

            print(f"\nTour de {self.joueur_actuel}. Coups sans capture: {self.nb_coups_depuis_capture}")
            if self.joueur_actuel == ia_joueur:
                print("L'IA réfléchit...")
                
                # S'assurer que l'IA a des pièces sur le plateau pour pouvoir jouer
                if not self.get_pieces_joueur_sur_plateau(ia_joueur, self.plateau):
                    print(f"L'IA n'a plus de pièces à jouer. {humain_joueur} gagne !")
                    break

                # Le joueur max est l'IA, le min est l'adversaire (humain)
                eval_score, meilleur_coup = self.alpha_beta(self.plateau, profondeur_jeu, -math.inf, math.inf, True, self.nb_coups_depuis_capture, ia_joueur)
                
                if meilleur_coup:
                    (dr, dc), (fr, fc) = meilleur_coup
                    print(f"L'IA déplace {self.get_piece_a(dr, dc)} de {self.unparse_coordonnee(dr, dc)} à {self.unparse_coordonnee(fr, fc)}.")
                    self.appliquer_coup_et_mettre_a_jour(dr, dc, fr, fc)
                else:
                    # Ce cas peut signifier un Pat si aucune pièce ne peut bouger
                    print(f"L'IA ne peut pas effectuer de mouvement valide. Partie nulle ou Pat.")
                    break # Sortir de la boucle du jeu
            else: # Tour de l'humain
                # S'assurer que l'humain a des pièces sur le plateau pour pouvoir jouer
                if not self.get_pieces_joueur_sur_plateau(humain_joueur, self.plateau):
                    print(f"Vous n'avez plus de pièces à jouer. L'IA ({ia_joueur}) gagne !")
                    break

                while True:
                    coord_dep = self.obtenir_saisie_joueur("Pièce à déplacer (ex: A1): ", self.est_coordonnee_valide, "Coordonnée invalide.")
                    r, c = self.parse_coordonnee(coord_dep)
                    piece = self.get_piece_a(r, c)
                    if piece != '..' and not self.est_piece_adversaire(humain_joueur, piece):
                        coups = self.get_coups_possibles(piece, r, c, humain_joueur, self.plateau)
                        if not coups:
                            print("Cette pièce n'a aucun coup possible.")
                            continue
                        print(f"Coups possibles: {[self.unparse_coordonnee(cr,cc) for cr,cc in coups]}")
                        coord_fin = self.obtenir_saisie_joueur("Destination (ex: B2): ", self.est_coordonnee_valide, "Coordonnée invalide.")
                        fr, fc = self.parse_coordonnee(coord_fin)
                        if (fr, fc) in coups:
                            self.appliquer_coup_et_mettre_a_jour(r, c, fr, fc)
                            break
                        else: print("Mouvement illégal.")
                    else: print("Case vide ou pièce adverse. Veuillez choisir votre propre pièce.")

if __name__ == "__main__":
    jeu = Chessquitto()
    jeu.jouer_partie()