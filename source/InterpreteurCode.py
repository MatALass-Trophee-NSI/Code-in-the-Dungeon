class Interpreteur:

    def __init__(self, game_view):
        self.game = game_view
        self.player = game_view.player_sprite
        self.scaler = game_view.scaler
        self.variables = {}
        self.compteur_actions = 0
        self.max_actions = 30
        self.script_en_cours = False
        self.file_attente = []
        self.sortir_boucle = False

    def execute_script(self, nom_fichier):
        if self.script_en_cours:
            return
        try:
            with open(nom_fichier, "r", encoding="utf-8") as fichier:
                lignes = fichier.readlines()
        except FileNotFoundError:
            print(f"Script introuvable : {nom_fichier}")
            return
        self.variables = {}
        self.compteur_actions = 0
        self.script_en_cours = True
        self.executer_bloc(lignes, 0, len(lignes))
        if not self.file_attente:
            self.script_en_cours = False

    def execute_lignes(self, lignes):
        if self.script_en_cours:
            return
        self.variables = {}
        self.compteur_actions = 0
        self.script_en_cours = True
        self.executer_bloc(lignes, 0, len(lignes))
        self.script_en_cours = False

    def executer_bloc(self, lignes, debut, fin, destination=None):
        if destination is None:
            destination = self.file_attente
        i = debut
        while i < fin:
            if self.sortir_boucle:
                return
            ligne = lignes[i]
            texte = ligne.rstrip('\n').rstrip('\r')
            if not texte.strip():
                i += 1
                continue
            indentation_ligne = self.compter_espaces(texte)
            contenu = texte.strip()

            # Gestion du for
            if contenu.startswith("for ") and "in range" in contenu and contenu.endswith(":"):
                nom_variable, nombre_repetitions = self.extraire_infos_boucle_for(contenu)
                j = i + 1
                while j < fin and (not lignes[j].strip() or self.compter_espaces(lignes[j]) > indentation_ligne):
                    j += 1
                for valeur in range(nombre_repetitions):
                    if self.compteur_actions > self.max_actions:
                        print("Limite d'actions atteinte, script arrêté.")
                        self.script_en_cours = False
                        return
                    if self.sortir_boucle:
                        self.sortir_boucle = False
                        break
                    if nom_variable:
                        self.variables[nom_variable] = valeur
                    self.executer_bloc(lignes, i + 1, j, destination)
                i = j
                continue

            # Gestion du while
            if contenu.startswith("while ") and contenu.endswith(":"):
                condition = contenu[6:-1].strip()
                j = i + 1
                while j < fin and (not lignes[j].strip() or self.compter_espaces(lignes[j]) > indentation_ligne):
                    j += 1
                destination.append(("while_check", condition, lignes, i + 1, j))
                i = j
                continue

            # Gestion du if — on ne pré-évalue PAS les conditions ici.
            # On stocke le bloc entier dans la file pour que on_update l'évalue
            # au bon moment (notamment pour les conditions de touche).
            if contenu.startswith("if ") and contenu.endswith(":"):
                condition = contenu[3:-1].strip()
                j = i + 1
                while j < fin and (not lignes[j].strip() or self.compter_espaces(lignes[j]) > indentation_ligne):
                    j += 1
                liste_blocs = [("if", condition, i + 1, j)]
                k = j
                while k < fin:
                    suite = lignes[k].strip()
                    if not suite:
                        k += 1
                        continue
                    if self.compter_espaces(lignes[k]) != indentation_ligne:
                        break
                    if suite.startswith("elif ") and suite.endswith(":"):
                        condition_elif = suite[5:-1].strip()
                        m = k + 1
                        while m < fin and (not lignes[m].strip() or self.compter_espaces(lignes[m]) > indentation_ligne):
                            m += 1
                        liste_blocs.append(("elif", condition_elif, k + 1, m))
                        k = m
                    elif suite == "else:" or (suite.startswith("else ") and suite.endswith(":")):
                        m = k + 1
                        while m < fin and (not lignes[m].strip() or self.compter_espaces(lignes[m]) > indentation_ligne):
                            m += 1
                        liste_blocs.append(("else", None, k + 1, m))
                        k = m
                        break
                    else:
                        break
                # On pousse le bloc entier dans la file — évaluation différée
                destination.append(("if_bloc", liste_blocs, lignes))
                i = liste_blocs[-1][3]
                continue

            if contenu.startswith("elif ") or contenu == "else:":
                i += 1
                continue

            self.executer_commande(contenu, destination)
            i += 1

    def executer_commande(self, commande, destination=None):
        if destination is None:
            destination = self.file_attente
        self.compteur_actions += 1
        if self.compteur_actions > self.max_actions:
            print("Limite d'actions atteinte, script arrêté.")
            self.script_en_cours = False
            return
        if "=" in commande and "==" not in commande and "!=" not in commande and "<=" not in commande and ">=" not in commande:
            parties = commande.split("=", 1)
            nom_var = parties[0].strip()
            expression = parties[1].strip()
            if len(nom_var) == 1 and nom_var.islower():
                self.variables[nom_var] = self.evaluer_expression(expression)
            return
        nom_commande = commande.replace("()", "").strip()
        if nom_commande == "break":
            destination.append(("break",))
            return
        correspondances = {
            "go_up": self.game.go_up, "go_down": self.game.go_down,
            "go_left": self.game.go_left, "go_right": self.game.go_right,
            "turn_left": self.game.turn_left, "turn_right": self.game.turn_right,
            "slash": self.game.slash, "shoot": self.game.shoot, "push": self.game.push
        }
        if nom_commande in correspondances:
            destination.append(correspondances[nom_commande])
        else:
            print(f"Commande inconnue : '{commande}'")

    def evaluer_condition(self, condition):
        condition = condition.strip()
        if condition in ("right_key", "left_key", "up_key", "down_key"):
            return "attendre_touche"
        if condition == "ennemi":
            return self.ennemi_dans_range()
        if condition == "piege":
            return self.piege_dans_range()
        if condition == "obstacle":
            return self.obstacle_dans_range()
        for operateur in [">=", "<=", "!=", "==", ">", "<"]:
            if operateur in condition:
                parties = condition.split(operateur, 1)
                gauche = self.evaluer_expression(parties[0].strip())
                droite = self.evaluer_expression(parties[1].strip())
                if operateur == "==": return gauche == droite
                elif operateur == "!=": return gauche != droite
                elif operateur == ">": return gauche > droite
                elif operateur == "<": return gauche < droite
                elif operateur == ">=": return gauche >= droite
                elif operateur == "<=": return gauche <= droite
        print(f"Condition non reconnue : '{condition}'")
        return False

    def evaluer_expression(self, expression):
        expression = expression.strip()
        if len(expression) == 1 and expression.islower():
            return self.variables.get(expression, 0)
        try:
            return int(expression)
        except ValueError:
            pass
        for operateur in ["**", "//", "+", "-", "*", "/", "%"]:
            index = expression.rfind(operateur)
            if index > 0:
                gauche = self.evaluer_expression(expression[:index].strip())
                droite = self.evaluer_expression(expression[index + len(operateur):].strip())
                if operateur == "+": return gauche + droite
                elif operateur == "-": return gauche - droite
                elif operateur == "*": return gauche * droite
                elif operateur == "**": return gauche ** droite
                elif operateur == "//": return gauche // droite
                elif operateur == "/": return gauche / droite if droite != 0 else 0
                elif operateur == "%": return gauche % droite if droite != 0 else 0
        print(f"Expression non reconnue : '{expression}'")
        return 0

    def extraire_infos_boucle_for(self, ligne):
        try:
            corps = ligne[4:-1].strip()
            partie_var, partie_range = corps.split("in", 1)
            nom_variable = partie_var.strip()
            if nom_variable == "_":
                nom_variable = None
            debut_parenthese = partie_range.index("(") + 1
            fin_parenthese = partie_range.index(")")
            valeur_n = partie_range[debut_parenthese:fin_parenthese].strip()
            nombre = int(self.evaluer_expression(valeur_n))
            nombre = max(0, min(nombre, self.max_actions))
            return nom_variable, nombre
        except Exception as erreur:
            print(f"Erreur dans le for : {erreur}")
            return None, 0

    def compter_espaces(self, ligne):
        return len(ligne) - len(ligne.lstrip(' '))

    def ennemi_dans_range(self):
        if not hasattr(self.game, 'range') or not self.game.range:
            return False
        rx, ry = self.game.range
        marge = self.scaler.size(30)
        for mob in self.game.mob_list:
            if abs(mob.center_x - rx) < marge and abs(mob.center_y - ry) < marge:
                return True
        return False

    def piege_dans_range(self):
        if not hasattr(self.game, 'range') or not self.game.range:
            return False
        rx, ry = self.game.range
        marge = self.scaler.size(30)
        for (px, py) in self.game.cases_avec_pieges:
            if abs(px - rx) < marge and abs(py - ry) < marge:
                return True
        return False

    def obstacle_dans_range(self):
        if not hasattr(self.game, 'range') or not self.game.range:
            return False
        rx, ry = self.game.range
        marge = self.scaler.size(30)
        for (ox, oy) in self.game.cases_avec_obstacles:
            if abs(ox - rx) < marge and abs(oy - ry) < marge:
                return True
        return False