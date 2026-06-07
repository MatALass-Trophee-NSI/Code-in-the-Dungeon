class Fonctions():
    def __init__(self, code, bonus=None):
        self.code = code
        self.bonus = bonus if bonus else {}
        self.regles = {}
        self.erreurs = []

        try:
            with open("autorisations.csv", "r", encoding="utf-8") as fichier:
                for ligne in fichier:
                    parties = ligne.split('|')
                    if len(parties) >= 2:
                        nom = parties[0]
                        if not nom and not ligne.startswith('|'):
                            continue
                        try:
                            self.regles[nom] = {"max": int(parties[1].strip()), "utilise": 0}
                        except ValueError:
                            pass
        except FileNotFoundError:
            print("Fichier autorisations.csv introuvable.")

        for token, valeur_bonus in self.bonus.items():
            if token in self.regles:
                self.regles[token]["max"] += valeur_bonus

    def extraire_tokens(self, ligne):
        tokens = []
        mot_courant = ""
        for caractere in ligne:
            if caractere == " " or caractere == "\t":
                if mot_courant:
                    tokens.append(mot_courant)
                    mot_courant = ""
            elif caractere.isalnum() or caractere == "_":
                mot_courant += caractere
            else:
                if mot_courant:
                    tokens.append(mot_courant)
                    mot_courant = ""
                if caractere.strip():
                    tokens.append(caractere)
        if mot_courant:
            tokens.append(mot_courant)
        return tokens

    def verif(self):
        code_valide = True

        for numero_ligne, ligne_texte in enumerate(self.code):
            if not ligne_texte.strip():
                continue

            tokens = self.extraire_tokens(ligne_texte)

            for token in tokens:
                if token in self.regles:
                    self.regles[token]["utilise"] += 1
                    if self.regles[token]["utilise"] > self.regles[token]["max"]:
                        self.erreurs.append(
                            f"Ligne {numero_ligne + 1} : Limite dépassée pour '{token}' "f"(Max: {self.regles[token]['max']})")
                        code_valide = False
                else:
                    if token.strip():
                        self.erreurs.append(f"Ligne {numero_ligne + 1} : Élément non autorisé '{token}'")
                        code_valide = False

        if code_valide:
            print("Code valide ! Prêt pour l'exécution.")
            return True
        else:
            print("Erreurs trouvées dans le code :")
            for erreur in self.erreurs:
                print(f" - {erreur}")
            return False