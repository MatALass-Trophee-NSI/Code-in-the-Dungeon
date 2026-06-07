from music_manager import MusicManager
import arcade
from game_view import GameView
from characters import Gobelin, Squelette, Golem, Zombie


class TutorialView(GameView):

    def __init__(self):
        
        self.etape = 1
        self.timer_fin = 0.0
        self.squelette_tuto = None
        self.golem_tuto = None
        self.joueur_a_pousse = False
        self.transition_vague_golem = False  # True pendant la vague entre étape 6 et 7
        self.slots_permanents = set()
        super().__init__()

        # Le deck est verrouillé pendant tout le tuto
        self.fonctions_modifiables = False
        # Panneau de texte en haut à gauche
        self.texte_tuto = arcade.Text("", self.scaler.x(70), self.scaler.y(730), (220, 195, 130), self.scaler.size(15), anchor_x="left", anchor_y="top", multiline=True, width=self.scaler.size(330))
        # Texte "passer avec T" discret en haut
        self.texte_skip = arcade.Text("[ T ] Passer le tutoriel", self.scaler.x(960), self.scaler.y(970),arcade.color.WHITE, self.scaler.size(13), anchor_x="center", anchor_y="center", italic=True)

        self.cible_x = self.scaler.x(990)
        self.cible_y = self.scaler.y(510)

        self.ecrire_code_etape(self.etape)
        self.mettre_a_jour_texte()

    def ecrire_code_etape(self, etape):
        if etape == 8:
            return

        codes_par_etape = {
            1: {1: "go_up()\ngo_up()\ngo_up()\ngo_up()\ngo_up()", 2: "slash()"},
            # Étape 2 : F1 et F2 déjà en place, rien à réécrire
            4: {
                3: (
                    "if up_key:\n"
                    "    go_up()\n"
                    "    go_up()\n"
                    "elif down_key:\n"
                    "    go_down()\n"
                    "    go_down()\n"
                    "elif left_key:\n"
                    "    go_left()\n"
                    "    go_left()\n"
                    "elif right_key:\n"
                    "    go_right()\n"
                    "    go_right()"
                )
            },
            5: {4: "turn_left()\ngo_right()\ngo_up()\nslash()\nslash()"}, 6: {5: "push()"}, 7: { 6: "shoot()"}}

        slots = codes_par_etape.get(etape, {})

        try:
            for i in range(1, 7):
                if i in slots:
                    # Ce slot a un nouveau contenu : on l'écrit et on le verrouille
                    with open(f"f{i}.txt", "w", encoding="utf-8") as f:
                        f.write(slots[i])
                    self.slots_permanents.add(i)
                elif i not in self.slots_permanents and etape > 1:
                    # Slot non permanent et non défini pour cette étape : on vide
                    with open(f"f{i}.txt", "w", encoding="utf-8") as f:
                        f.write("")
        except Exception as erreur:
            print(f"Erreur écriture tuto : {erreur}")

    def mettre_a_jour_texte(self):

        if self.etape == 1:
            self.texte_tuto.text = (
                "─── ÉTAGE 0 ───\n"
                "DÉPLACEMENT\n\n"
                "Un code est déjà dans F1.\n"
                "Appuie sur [1] au clavier\n"
                "ou clique sur F1 en bas\n"
                "pour l'exécuter.\n\n"
                "Atteins la case verte !"
            )
        elif self.etape == 2:
            self.texte_tuto.text = (
                "─── ÉTAGE 0 ───\n"
                "COMBAT : SLASH\n\n"
                "Un zombie est apparu !\n\n"
                "F2 contient slash().\n"
                "Appuie sur [2] ou clique\n"
                "sur F2 pour l'éliminer !"
            )
        elif self.etape == 3:
            # La vague s'affiche au centre, on vide le panneau
            self.texte_tuto.text = ""

        elif self.etape == 4:
            self.texte_tuto.text = (
                "─── ÉTAGE 0 ───\n"
                "DÉPLACEMENT AVANCÉ\n\n"
                "F3 te déplace de 2 cases\n"
                "dans ta direction.\n\n"
                "Appuie sur [3] ou F3,\n"
                "puis sur ↑ pour\n"
                "t'approcher du squelette !"
            )
        elif self.etape == 5:
            self.texte_tuto.text = (
                "─── ÉTAGE 0 ───\n"
                "POINT FAIBLE\n\n"
                "Ce squelette est\n"
                "INVULNÉRABLE par sa face !\n\n"
                "F4 te fait contourner\n"
                "et attaquer sur le côté.\n\n"
                "Appuie sur [4] ou F4 !"
            )
        elif self.etape == 6:
            self.texte_tuto.text = (
                "─── ÉTAGE 0 ───\n"
                "COMBAT : PUSH\n\n"
                "Un golem est adjacent !\n\n"
                "F5 contient push().\n"
                "Appuie sur [5] ou F5\n"
                "pour le repousser !\n\n"
                "(2 pushs pour l'éliminer)"
            )
        elif self.etape == 7:
            self.texte_tuto.text = (
                "─── ÉTAGE 0 ───\n"
                "COMBAT : SHOOT\n\n"
                "Un gobelin à distance !\n\n"
                "F6 contient shoot().\n"
                "Appuie sur [6] ou F6\n"
                "pour l'abattre !"
            )
        elif self.etape == 8:
            self.texte_tuto.text = (
                "─── ÉTAGE 0 ───\n"
                "TUTORIEL TERMINÉ !\n\n"
                "Bonne chance dans\n"
                "les profondeurs...\n\n"
                "La descente commence\n"
                "à l'Étage -1.")

    def pieges(self, pourcentage):
        self.batch_pieges.clear()
        self.pieges_list = arcade.SpriteList()
        self.cases_vides = []
        self.cases_avec_obstacles = []
        self.cases_avec_pieges = []
        self.pieges_inactifs = []
        self.batch_pieges_inactifs.clear()

        for x in range(0, 1921, 60):
            for y in range(0, 1081, 60):
                cx = self.scaler.x(x - 30)
                cy = self.scaler.y(y - 30)
                if cx >= 0 and cy >= 0:
                    self.cases_vides.append((cx, cy))

    def mob(self, pourcentage):
        self.mob_list = arcade.SpriteList()

    def mob_vague(self, pourcentage):
        pass

    def tour(self):
        pass

    def push(self):
        # On mémorise les positions avant le push
        positions_avant = []
        for mob in self.mob_list:
            positions_avant.append((mob.center_x, mob.center_y))
        super().push()
        positions_apres = []
        for mob in self.mob_list:
            positions_apres.append((mob.center_x, mob.center_y))
        # Si un mob a bougé, le push a réussi
        if self.etape == 6 and positions_avant != positions_apres:
            self.joueur_a_pousse = True

    def on_show_view(self):
        # Le tutoriel utilise la musique des menus
        if not hasattr(self.window, 'music_manager'):
            self.window.music_manager = MusicManager()
        self.window.music_manager.jouer('menu', volume=getattr(self.window, 'volume_musique', 1.0))
        self.window.background_color = arcade.color.ARSENIC

    def passer_etape_2(self):
        self.etape = 2
        # F1 et F2 sont déjà en place depuis l'étape 1
        self.mettre_a_jour_texte()

        mob = Zombie(scale=1 * self.scaler.scale)
        mob.center_x = self.player_sprite.center_x
        mob.center_y = self.player_sprite.center_y + self.scaler.y(60)
        mob.hp = 1 # one-shot
        mob.max_hp = 1
        mob.damage = 0 # pas de dégâts au joueur pendant le tuto
        self.mob_list.append(mob)

    def demarrer_transition_vague(self):
        self.etape = 3
        self.mettre_a_jour_texte()

        self.afficher_vague = True
        self.vague_timer = 2.0
        self.Text_vague = arcade.Text("Vague : 2", self.scaler.x(960), self.scaler.y(650), font_size=self.scaler.size(55), anchor_x="center", anchor_y="center", color=arcade.color.AIR_FORCE_BLUE)

    def passer_etape_4(self):
        self.etape = 4
        self.ecrire_code_etape(self.etape)
        self.mettre_a_jour_texte()

        self.squelette_tuto = Squelette(scale=1 * self.scaler.scale)
        self.squelette_tuto.center_x = self.scaler.x(990)
        self.squelette_tuto.center_y = self.scaler.y(690)
        self.squelette_tuto.hp = 1
        self.squelette_tuto.max_hp = 1
        self.squelette_tuto.damage = 0
        self.mob_list.append(self.squelette_tuto)

    def passer_etape_5(self):
        self.etape = 5
        self.ecrire_code_etape(self.etape)
        self.mettre_a_jour_texte()

    def passer_etape_6(self):
        self.etape = 6
        self.joueur_a_pousse = False
        self.ecrire_code_etape(self.etape)
        self.mettre_a_jour_texte()

        # Golem spawné directement dans la range du joueur (1 case dans sa direction)
        case = self.scaler.size(60)
        if self.perso_haut:
            gx = self.player_sprite.center_x
            gy = self.player_sprite.center_y + case
        elif self.perso_bas:
            gx = self.player_sprite.center_x
            gy = self.player_sprite.center_y - case
        elif self.perso_droite:
            gx = self.player_sprite.center_x + case
            gy = self.player_sprite.center_y
        else:
            gx = self.player_sprite.center_x - case
            gy = self.player_sprite.center_y

        self.golem_tuto = Golem(scale=1 * self.scaler.scale)
        self.golem_tuto.center_x = gx
        self.golem_tuto.center_y = gy
        self.golem_tuto.hp = 15
        self.golem_tuto.max_hp = 15
        self.golem_tuto.damage = 0
        # Forcer le chargement de la texture en faisant regarder le golem vers le joueur
        self.golem_tuto.regarder_vers(self.player_sprite.center_x, self.player_sprite.center_y)
        self.mob_list.append(self.golem_tuto)

    def demarrer_transition_vague_golem(self):
        # Transition vague entre l'étape golem (6) et l'étape shoot (7)
        self.transition_vague_golem = True
        self.afficher_vague = True
        self.vague_timer = 2.0
        self.Text_vague = arcade.Text("Vague : 3", self.scaler.x(960), self.scaler.y(650), font_size=self.scaler.size(55), anchor_x="center", anchor_y="center", color=arcade.color.AIR_FORCE_BLUE)

    def passer_etape_7(self):
        self.etape = 7
        self.ecrire_code_etape(self.etape)
        self.mettre_a_jour_texte()

        # On vide les mobs
        self.mob_list = arcade.SpriteList()

        case = self.scaler.size(60)
        if self.perso_haut:
            gx = self.player_sprite.center_x
            gy = self.player_sprite.center_y + 2 * case
        elif self.perso_bas:
            gx = self.player_sprite.center_x
            gy = self.player_sprite.center_y - 2 * case
        elif self.perso_droite:
            gx = self.player_sprite.center_x + 2 * case
            gy = self.player_sprite.center_y
        else:
            gx = self.player_sprite.center_x - 2 * case
            gy = self.player_sprite.center_y

        gobelin = Gobelin(scale=1 * self.scaler.scale)
        gobelin.center_x = gx
        gobelin.center_y = gy
        gobelin.hp = 1
        gobelin.max_hp = 1
        gobelin.damage = 0
        self.mob_list.append(gobelin)

    def terminer_tuto(self):
        self.etape = 8
        self.timer_fin = 3.0
        self.mettre_a_jour_texte()

    def on_draw(self):
        super().on_draw()

        # GameView écrit "Etage -1" (etage=0). On recouvre avec "Etage 0"
        arcade.draw_lbwh_rectangle_filled(self.scaler.x(1825), self.scaler.y(936), self.scaler.size(75), self.scaler.size(22), (30, 25, 40))
        arcade.draw_text("Etage 0", self.scaler.x(1860), self.scaler.y(945), (200, 185, 145), self.scaler.size(16), anchor_x="center", anchor_y="center", bold=True)

        # Case cible verte
        if self.etape == 1:
            arcade.draw_lbwh_rectangle_filled(self.cible_x - self.scaler.size(30), self.cible_y - self.scaler.size(30), self.scaler.size(60), self.scaler.size(60), (50, 200, 50, 90))
            arcade.draw_lbwh_rectangle_outline(self.cible_x - self.scaler.size(30), self.cible_y - self.scaler.size(30), self.scaler.size(60), self.scaler.size(60), (80, 255, 80), self.scaler.size(2))

        # Fond semi-transparent du panneau d'instructions
        arcade.draw_lbwh_rectangle_filled(self.scaler.x(50), self.scaler.y(390), self.scaler.size(370), self.scaler.size(360), (20, 15, 30, 185))
        arcade.draw_lbwh_rectangle_outline(self.scaler.x(50), self.scaler.y(390), self.scaler.size(370), self.scaler.size(360), (100, 80, 50), self.scaler.size(2))

        self.texte_tuto.draw()
        self.texte_skip.draw()

    def on_update(self, delta_time):
        super().on_update(delta_time)

        marge = self.scaler.size(30)

        if self.etape == 1:
            if (abs(self.player_sprite.center_x - self.cible_x) < marge and abs(self.player_sprite.center_y - self.cible_y) < marge):
                self.passer_etape_2()

        elif self.etape == 2:
            if len(self.mob_list) == 0:
                self.demarrer_transition_vague()

        elif self.etape == 3:
            if not self.afficher_vague:
                self.passer_etape_4()

        elif self.etape == 4:
            if (self.squelette_tuto is not None and self.squelette_tuto.alive and self.sont_adjacent(self.player_sprite, self.squelette_tuto)):
                self.passer_etape_5()

        elif self.etape == 5:
            if len(self.mob_list) == 0:
                self.passer_etape_6()

        elif self.etape == 6:
            if self.transition_vague_golem:
                if not self.afficher_vague:
                    self.transition_vague_golem = False
                    self.passer_etape_7()
            elif self.joueur_a_pousse:
                self.demarrer_transition_vague_golem()

        elif self.etape == 7:
            if len(self.mob_list) == 0:
                self.terminer_tuto()

        elif self.etape == 8:
            self.timer_fin -= delta_time
            if self.timer_fin <= 0:
                from menu import DeckViewTuto
                game_view = GameView()
                self.window.show_view(DeckViewTuto(game_view))

    def on_key_press(self, symbol, modifiers):

        if symbol == arcade.key.T:
            from menu import DeckViewTuto
            game_view = GameView()
            self.window.show_view(DeckViewTuto(game_view))
            return

        super().on_key_press(symbol, modifiers)