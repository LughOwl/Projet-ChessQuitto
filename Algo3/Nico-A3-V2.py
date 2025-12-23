import math

# --- Constantes ---
TAILLE_PLATEAU = 4
COLONNES, LIGNES = ['A', 'B', 'C', 'D'], ['1', '2', '3', '4']
PIECES = {'Roi': ('BR', 'NR', 20000), 'Tour': ('BT', 'NT', 500), 'Fou': ('BF', 'NF', 330), 'Cavalier': ('BC', 'NC', 320)}
PIECE_FINAL_VALUES = {'Roi': 5, 'Tour': 4, 'Cavalier': 3, 'Fou': 2}
ORDRE_STRATEGIQUE = {'Blanc': ['Tour', 'Cavalier', 'Fou'], 'Noir': ['Tour', 'Fou', 'Cavalier']}
profondeur_jeu = 6
CASES_CENTRALES = {(1, 1), (1, 2), (2, 1), (2, 2)}
COINS = {(0, 0), (0, 3), (3, 0), (3, 3)}

SYMBOLE_VERS_NOM = {sym: nom for nom, syms in PIECES.items() for sym in syms[:2]}
NOM_VERS_SYMBOLE = {nom: (sym_b, sym_n) for nom, (sym_b, sym_n, _) in PIECES.items()}

class ChessquittoKingVariant:
    def __init__(self):
        self.plateau = [['..' for _ in range(TAILLE_PLATEAU)] for _ in range(TAILLE_PLATEAU)]
        self.joueur_actuel = 'Blanc'
        self.pieces_joueurs_initiaux = {'Blanc': ['BR', 'BT', 'BF', 'BC'], 'Noir': ['NR', 'NT', 'NF', 'NC']}
        self.nb_coups_depuis_capture = 0
        self.phase_jeu = 'placement'

    # ... Fonctions utilitaires (inchangées) ...
    def afficher_plateau(self):
        print("\n    " + " ".join([f"{col}." for col in COLONNES]))
        print("  " + "---" * TAILLE_PLATEAU)
        for r, row in enumerate(self.plateau): print(f".{LIGNES[r]}|{' '.join(row)}|")
        print("  " + "---" * TAILLE_PLATEAU)
    def parse_coordonnee(self, coord_str):
        if not (isinstance(coord_str, str) and len(coord_str) == 2 and coord_str[0].upper() in COLONNES and coord_str[1] in LIGNES): return None
        return LIGNES.index(coord_str[1]), COLONNES.index(coord_str[0].upper())
    def unparse_coordonnee(self, r, c): return f"{COLONNES[c]}{LIGNES[r]}"
    def get_pieces_joueur(self, couleur, plateau): return [(s, (r, c)) for r, row in enumerate(plateau) for c, s in enumerate(row) if s != '..' and ((couleur == 'Blanc') == s.startswith('B'))]
    def get_valeur_piece(self, symbole): return PIECES.get(SYMBOLE_VERS_NOM.get(symbole, ''), (None, None, 0))[2]

    # ... Fonctions de logique du jeu (inchangées) ...
    def get_coups_possibles(self, symbole, r_dep, c_dep, couleur, plateau):
        coups, nom_piece = [], SYMBOLE_VERS_NOM.get(symbole)
        def est_valide(r, c):
            if not (0 <= r < TAILLE_PLATEAU and 0 <= c < TAILLE_PLATEAU): return False
            return plateau[r][c] == '..' or ((couleur == 'Blanc') != plateau[r][c].startswith('B'))
        def glisser(directions):
            for dr, dc in directions:
                r, c = r_dep + dr, c_dep + dc
                while est_valide(r, c):
                    coups.append((r, c));
                    if plateau[r][c] != '..': break
                    r, c = r + dr, c + dc
        def sauter(mouvements):
            for dr, dc in mouvements:
                if est_valide(r_dep + dr, c_dep + dc): coups.append((r_dep + dr, c_dep + dc))
        if nom_piece == 'Tour': glisser([(0, 1), (0, -1), (1, 0), (-1, 0)])
        elif nom_piece == 'Fou': glisser([(1, 1), (1, -1), (-1, 1), (-1, -1)])
        elif nom_piece == 'Cavalier': sauter([(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)])
        elif nom_piece == 'Roi': sauter([(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)])
        return coups
    def get_cases_attaquees(self, plateau, couleur):
        attaques = set()
        for symbole, (r_dep, c_dep) in self.get_pieces_joueur(couleur, plateau):
            nom_piece = SYMBOLE_VERS_NOM.get(symbole)
            if nom_piece in ['Tour', 'Fou']:
                directions = [(0,1), (0,-1), (1,0), (-1,0)] if nom_piece == 'Tour' else [(1,1), (1,-1), (-1,1), (-1,-1)]
                for dr, dc in directions:
                    r, c = r_dep + dr, c_dep + dc
                    while 0 <= r < TAILLE_PLATEAU and 0 <= c < TAILLE_PLATEAU:
                        attaques.add((r, c)); 
                        if plateau[r][c] != '..': break
                        r, c = r + dr, c + dc
            else:
                mouvements = [(-2,-1),(-2,1),(-1,-2),(-1,2),(1,-2),(1,2),(2,-1),(2,1)] if nom_piece == 'Cavalier' else [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]
                for dr, dc in mouvements:
                    r, c = r_dep + dr, c_dep + dc
                    if 0 <= r < TAILLE_PLATEAU and 0 <= c < TAILLE_PLATEAU: attaques.add((r, c))
        return attaques
    def est_en_echec(self, plateau, couleur):
        symbole_roi = 'BR' if couleur == 'Blanc' else 'NR'
        pos_roi = next((pos for sym, pos in self.get_pieces_joueur(couleur, plateau) if sym == symbole_roi), None)
        return pos_roi and pos_roi in self.get_cases_attaquees(plateau, 'Noir' if couleur == 'Blanc' else 'Blanc')
    def generer_coups_legaux(self, plateau, couleur):
        coups_legaux = []
        for symbole, (r_dep, c_dep) in self.get_pieces_joueur(couleur, plateau):
            for r_fin, c_fin in self.get_coups_possibles(symbole, r_dep, c_dep, couleur, plateau):
                plateau_simule = [row[:] for row in plateau]
                plateau_simule[r_fin][c_fin], plateau_simule[r_dep][c_dep] = plateau_simule[r_dep][c_dep], '..'
                if not self.est_en_echec(plateau_simule, couleur):
                    coups_legaux.append(((r_dep, c_dep), (r_fin, c_fin)))
        return coups_legaux

    # --- NOUVELLES FONCTIONS D'ÉVALUATION (HEURISTIQUES) ---

    def evaluer_placement(self, symbole, pos, couleur, plateau):
        score, (r, c), nom_piece = 0, pos, SYMBOLE_VERS_NOM.get(symbole)
        plateau_simule = [row[:] for row in plateau]; plateau_simule[r][c] = symbole
        
        if couleur == 'Blanc': # Stratégie agressive
            if pos in CASES_CENTRALES: score += 150
            if pos in self.get_cases_attaquees(plateau, couleur): score += 80
            # Evalue la couverture et les menaces créées par ce placement
            attaques_crees = self.get_cases_attaquees(plateau_simule, couleur)
            for case_attaquee in attaques_crees:
                piece_cible = plateau[case_attaquee[0]][case_attaquee[1]]
                if piece_cible != '..':
                    if piece_cible.startswith('N'): score += 20 # Menace
                    else: score += 10 # Défense
            score += len(attaques_crees) * 5

        else: # Stratégie défensive "Garde du Roi" pour les Noirs
            pos_roi_noir = next((p for s, p in self.get_pieces_joueur('Noir', plateau) if s == 'NR'), pos if nom_piece == 'Roi' else None)
            if not pos_roi_noir: return score # Ne devrait pas arriver

            if nom_piece == 'Roi':
                pos_roi_blanc = next((p for s, p in self.get_pieces_joueur('Blanc', plateau) if s == 'BR'), None)
                if pos_roi_blanc: score += (abs(r - pos_roi_blanc[0]) + abs(c - pos_roi_blanc[1])) * 100
            else: # Pour les autres pièces
                # Bonus pour être proche de son propre roi (garde rapprochée)
                dist_au_roi = math.hypot(r - pos_roi_noir[0], c - pos_roi_noir[1])
                if dist_au_roi < 2: score += 150
                # Bonus pour défendre les cases adjacentes au roi
                for dr, dc in [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]:
                    case_adjacente = (pos_roi_noir[0] + dr, pos_roi_noir[1] + dc)
                    if case_adjacente in self.get_cases_attaquees(plateau_simule, couleur):
                        score += 50
        return score

    def evaluer_plateau(self, plateau, couleur_ia):
        score_total = 0
        for couleur in ['Blanc', 'Noir']:
            signe = 1 if couleur == 'Blanc' else -1
            adversaire = 'Noir' if couleur == 'Blanc' else 'Blanc'
            attaques_amies = self.get_cases_attaquees(plateau, couleur)
            attaques_ennemies = self.get_cases_attaquees(plateau, adversaire)
            pos_roi_propre = next((p for s,p in self.get_pieces_joueur(couleur, plateau) if s.endswith('R')), None)
            
            for symbole, pos in self.get_pieces_joueur(couleur, plateau):
                valeur_piece = self.get_valeur_piece(symbole)
                # 1. Score matériel
                score_total += valeur_piece * signe
                # 2. Sécurité des pièces
                if pos in attaques_ennemies and not pos in attaques_amies:
                    score_total -= (valeur_piece * 0.75) * signe # Forte pénalité si non défendu
                # 3. Sécurité du Roi (malus si cases adjacentes attaquées)
                if pos_roi_propre:
                    for dr, dc in [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]:
                        case_adjacente = (pos_roi_propre[0] + dr, pos_roi_propre[1] + dc)
                        if case_adjacente in attaques_ennemies:
                            score_total -= 50 * signe
        return score_total if couleur_ia == 'Blanc' else -score_total

    # --- Moteur de l'IA (Alpha-Bêta) et Logique de Fin de Partie ---

    def alpha_beta(self, plateau, profondeur, alpha, beta, maximizing, couleur_ia, nb_coups):
        couleur_tour = couleur_ia if maximizing else ('Noir' if couleur_ia == 'Blanc' else 'Blanc')
        
        # Vérification de l'état terminal en début de nœud
        coups_legaux = self.generer_coups_legaux(plateau, couleur_tour)
        if not coups_legaux or profondeur == 0 or nb_coups >= 5:
            score = self.evaluer_plateau(plateau, couleur_ia)
            # Gestion de mat/pat au score pour forcer la décision
            if not coups_legaux:
                if self.est_en_echec(plateau, couleur_tour):
                    score = -math.inf if maximizing else math.inf # C'est un mat
                else:
                    score = 0 # C'est un pat
            return score, None

        meilleur_coup = None
        for coup in coups_legaux:
            plateau_suivant = [row[:] for row in plateau]
            est_capture = plateau_suivant[coup[1][0]][coup[1][1]] != '..'
            plateau_suivant[coup[1][0]][coup[1][1]], plateau_suivant[coup[0][0]][coup[0][1]] = plateau_suivant[coup[0][0]][coup[0][1]], '..'
            prochain_nb_coups = 0 if est_capture else nb_coups + 1
            eval, _ = self.alpha_beta(plateau_suivant, profondeur - 1, alpha, beta, not maximizing, couleur_ia, prochain_nb_coups)
            
            if maximizing:
                if eval > alpha: alpha, meilleur_coup = eval, coup
            else:
                if eval < beta: beta, meilleur_coup = eval, coup
            if beta <= alpha: break
        return (alpha, meilleur_coup) if maximizing else (beta, meilleur_coup)

    def verifier_fin_partie(self, plateau, nb_coups, joueur_a_verifier):
        if self.phase_jeu != 'capture': return False, None
        if not self.generer_coups_legaux(plateau, joueur_a_verifier):
            gagnant = 'Noir' if joueur_a_verifier == 'Blanc' else 'Blanc'
            return True, f"{gagnant} (Échec et Mat)" if self.est_en_echec(plateau, joueur_a_verifier) else "Nul (Pat)"
        if nb_coups >= 5:
            val_b = sum(PIECE_FINAL_VALUES.get(SYMBOLE_VERS_NOM.get(p[0]), 0) for p in self.get_pieces_joueur('Blanc', plateau))
            val_n = sum(PIECE_FINAL_VALUES.get(SYMBOLE_VERS_NOM.get(p[0]), 0) for p in self.get_pieces_joueur('Noir', plateau))
            if val_b != val_n: return True, f"{'Blanc' if val_b > val_n else 'Noir'} gagne aux points"
            return True, 'Nul (Égalité aux points)'
        return False, None

    # ... Fonctions de la boucle de jeu principale ...
    def jouer_partie(self):
        ia_joueur = 'Blanc' if input("L'IA commence ? (O/N): ").strip().upper() == 'O' else 'Noir'
        humain_joueur = 'Noir' if ia_joueur == 'Blanc' else 'Blanc'
        print(f"\nIA: {ia_joueur}, Humain: {humain_joueur}.")
        # Placement
        for etape in [1, 2]:
            print(f"\n--- Phase de placement : Étape {etape} ---")
            if etape == 1:
                for joueur in ['Blanc', 'Noir']:
                    self.afficher_plateau(); print(f"\nTour de {joueur} (placement OBLIGATOIRE du Roi).")
                    if joueur == ia_joueur: self.tour_placement_ia('Roi', ia_joueur)
                    else: self.tour_placement_humain(True, humain_joueur)
            else:
                for i in range(len(ORDRE_STRATEGIQUE['Blanc']) * 2):
                    joueur_tour = 'Blanc' if (i % 2 == 0) else 'Noir'
                    self.afficher_plateau(); print(f"\nTour de {joueur_tour} (placement).")
                    if joueur_tour == ia_joueur: self.tour_placement_ia(None, ia_joueur, i)
                    else: self.tour_placement_humain(False, humain_joueur)
        # Capture
        self.phase_jeu, self.joueur_actuel = 'capture', 'Blanc'
        print("\n--- Phase de capture ---")
        while True:
            self.afficher_plateau()
            fin, msg = self.verifier_fin_partie(self.plateau, self.nb_coups_depuis_capture, self.joueur_actuel)
            if fin: print(f"\n--- Partie terminée ---\nRésultat : {msg} !"); break
            
            print(f"\nTour de {self.joueur_actuel}. Coups sans capture: {self.nb_coups_depuis_capture}")
            if self.est_en_echec(self.plateau, self.joueur_actuel): print("ATTENTION : Vous êtes en échec !")
            if self.joueur_actuel == ia_joueur:
                print("L'IA réfléchit..."); 
                _, coup = self.alpha_beta(self.plateau, profondeur_jeu, -math.inf, math.inf, True, ia_joueur, self.nb_coups_depuis_capture)
                if coup: self.appliquer_coup(coup); print(f"L'IA joue {self.unparse_coordonnee(*coup[0])} -> {self.unparse_coordonnee(*coup[1])}.")
                else: print("ERREUR: L'IA est bloquée par un bug imprévu."); break
            else: self.tour_capture_humain(humain_joueur)
    def tour_placement_ia(self, nom_piece_force, couleur, index_tour=0):
        nom_piece = nom_piece_force if nom_piece_force else ORDRE_STRATEGIQUE[couleur][index_tour // 2]
        print(f"L'IA réfléchit où placer son/sa {nom_piece}...")
        p, (r,c) = self.choisir_meilleur_placement_ia(nom_piece, couleur)
        self.plateau[r][c] = p; print(f"L'IA a placé {p} en {self.unparse_coordonnee(r,c)}.")
    def choisir_meilleur_placement_ia(self, nom_piece, couleur):
        symbole = NOM_VERS_SYMBOLE[nom_piece][0 if couleur == 'Blanc' else 1]
        meilleur_pos, meilleur_score = None, -math.inf
        adversaire = 'Noir' if couleur == 'Blanc' else 'Blanc'
        for r in range(TAILLE_PLATEAU):
            for c in range(TAILLE_PLATEAU):
                if self.plateau[r][c] == '..':
                    plateau_test = [row[:] for row in self.plateau]; plateau_test[r][c] = symbole
                    if nom_piece == 'Roi' and self.est_en_echec(plateau_test, couleur): continue
                    roi_adverse_place = any(s.upper().endswith('R') for s, _ in self.get_pieces_joueur(adversaire, self.plateau))
                    if nom_piece != 'Roi' and roi_adverse_place and self.est_en_echec(plateau_test, adversaire): continue
                    score = self.evaluer_placement(symbole, (r,c), couleur, self.plateau)
                    if score > meilleur_score: meilleur_score, meilleur_pos = score, (r,c)
        return symbole, meilleur_pos
    def tour_placement_humain(self, est_tour_roi, couleur):
        symbole = ''
        if est_tour_roi: symbole = NOM_VERS_SYMBOLE['Roi'][0 if couleur == 'Blanc' else 1]
        else:
            pieces_placees = {p[0] for p in self.get_pieces_joueur(couleur, self.plateau)}
            p_dispo = [p for p in self.pieces_joueurs_initiaux[couleur] if p not in pieces_placees]
            symbole = input(f"Choisir parmi {p_dispo}: ").strip().upper()
            while symbole not in p_dispo: symbole = input(f"Choix invalide. Choisir parmi {p_dispo}: ").strip().upper()
        while True:
            coord = self.parse_coordonnee(input(f"Où placer {symbole}? ").strip())
            if not coord: print("Coordonnée invalide."); continue
            r,c = coord
            if self.plateau[r][c] != '..': print("Case occupée."); continue
            plateau_test = [row[:] for row in self.plateau]; plateau_test[r][c] = symbole
            adversaire = 'Noir' if couleur == 'Blanc' else 'Blanc'
            if est_tour_roi and self.est_en_echec(plateau_test, couleur): print("Le Roi ne peut être placé en échec."); continue
            roi_adverse_place = any(s.upper().endswith('R') for s, _ in self.get_pieces_joueur(adversaire, self.plateau))
            if not est_tour_roi and roi_adverse_place and self.est_en_echec(plateau_test, adversaire): print("Ce placement met le roi adverse en échec."); continue
            self.plateau[r][c] = symbole; break
    def tour_capture_humain(self, couleur):
        coups_legaux = self.generer_coups_legaux(self.plateau, couleur)
        if not coups_legaux: return
        while True:
            dep_str = input("Pièce à déplacer (ex: A1): ").strip().upper()
            dep = self.parse_coordonnee(dep_str)
            if not dep: print("Coordonnée invalide."); continue
            piece = self.plateau[dep[0]][dep[1]]
            if piece == '..' or ((couleur == 'Blanc') != piece.startswith('B')): print("Case vide ou pièce adverse."); continue
            coups_pour_cette_piece = [c for c in coups_legaux if c[0] == dep]
            if not coups_pour_cette_piece: print("Cette pièce n'a aucun coup légal."); continue
            print(f"Coups possibles: {[self.unparse_coordonnee(*c[1]) for c in coups_pour_cette_piece]}")
            fin_str = input(f"Destination pour {piece} en {dep_str}: ").strip().upper()
            fin = self.parse_coordonnee(fin_str)
            if fin and (dep, fin) in coups_pour_cette_piece: self.appliquer_coup((dep, fin)); break
            else: print("Mouvement illégal.")
    def appliquer_coup(self, coup):
        (r_dep, c_dep), (r_fin, c_fin) = coup
        if self.plateau[r_fin][c_fin] != '..': self.nb_coups_depuis_capture = 0
        else: self.nb_coups_depuis_capture += 1
        self.plateau[r_fin][c_fin], self.plateau[r_dep][c_dep] = self.plateau[r_dep][c_dep], '..'
        self.joueur_actuel = 'Noir' if self.joueur_actuel == 'Blanc' else 'Blanc'

if __name__ == "__main__":
    jeu = ChessquittoKingVariant()
    jeu.jouer_partie()