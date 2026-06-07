import arcade
import random
import math

from characters import *
from InterpreteurCode import Interpreteur
from music_manager import MusicManager

class GameView(arcade.View):

    def __init__(self, charger_sauvegarde=False):
        super().__init__()

        self.cases_avec_obstacles = []
        self.cases_avec_pieges = []
        self.cases_vides = []
        self.pieges_inactifs = []

        self.perso_bas = False
        self.perso_haut = True
        self.perso_droite = False
        self.perso_gauche = False

        self.right_key = False
        self.left_key = False
        self.up_key = False
        self.down_key = False

        self.tour_joueur = 1
        self.attaque_mob = False
        self.vague = 0
        self.vague_timer = 0
        self.afficher_vague = False
        self.Text_vague = None
        self.etage = 0
        self.etage_timer = 0
        self.afficher_etage = False
        self.Text_etage = None
        self.scaler = self.window.scaler
        self.range = ()

        # Effets visuels slash, push, projectile shoot
        self.effet_slash = None 
        self.effet_push = None 
        self.projectiles = []  
        # Cartes débloquées par le joueur
        self.cartes_debloquees = {}
        # Les fonctions ne sont modifiables qu'après la fin d'un étage
        self.fonctions_modifiables = False
        # Indique qu'on revient d'un choix de carte pour générer après l'étage
        self.vient_de_choix_carte = False

        # Sprite list pour le joueur et on ajoute aussi les infos du personnage
        self.player_list = arcade.SpriteList()
        self.player_sprite = Player("sprites/main_character_back.png", scale=0.14 * self.scaler.scale)
        self.player_sprite.center_x = self.scaler.x(990)
        self.player_sprite.center_y = self.scaler.y(210)
        self.player_list.append(self.player_sprite)

        self.texteP = arcade.Text("Fenêtre de jeu", self.scaler.x(960), self.scaler.y(800), font_size=self.scaler.size(65), bold=True, anchor_x='center', anchor_y="center")

        # On crée les batchs d'élements pour limiter l'impact sur le GPU
        self.batch = arcade.shape_list.ShapeElementList()
        self.batch_cadri = arcade.shape_list.ShapeElementList()
        self.batch2 = arcade.shape_list.ShapeElementList()
        self.batch_pieges_inactifs = arcade.shape_list.ShapeElementList()
        self.zone = arcade.shape_list.ShapeElementList()
        self.batch_pieges = arcade.shape_list.ShapeElementList()
        self.obstacles = arcade.SpriteList()
        self.pieges_list = arcade.SpriteList()
        
        #Sprites au sol
        self.floor = arcade.SpriteList()
        for x in range(30, 1921, 60):
            for y in range(30, 1081, 60):
                proba = random.randint(0,50)
                if proba >=15 :
                    sprite = arcade.Sprite("sprites/floor_def.jpg", self.scaler.scale * 0.062)
                    sprite.center_x = self.scaler.x(x)
                    sprite.center_y = self.scaler.y(y)
                    self.floor.append(sprite)
                elif 5<proba<15: 
                    sprite = arcade.Sprite("sprites/sol_kivaskousikousa.png", self.scaler.scale * 1)
                    sprite.center_x = self.scaler.x(x)
                    sprite.center_y = self.scaler.y(y)
                    self.floor.append(sprite)
                else : 
                    sprite = arcade.Sprite("sprites/sol_kivaspasbien.png", self.scaler.scale * 1)
                    sprite.center_x = self.scaler.x(x)
                    sprite.center_y = self.scaler.y(y)
                    self.floor.append(sprite)

        self.batch_cadri.append(arcade.shape_list.create_rectangle_filled(self.scaler.x(1), self.scaler.y(540), self.scaler.size(1), self.scaler.size(1080), color=(35, 33, 38)))
        self.batch_cadri.append(arcade.shape_list.create_rectangle_filled(self.scaler.x(960), self.scaler.y(1), self.scaler.size(1920), self.scaler.size(1), color=(35, 33, 38)))

        for x in range(0, 1921, 60):
            self.batch_cadri.append(arcade.shape_list.create_rectangle_filled(self.scaler.x(x), self.scaler.y(540), self.scaler.size(1), self.scaler.size(1080), color=(35, 33, 38)))

        for y in range(0, 1081, 60):
            self.batch_cadri.append(arcade.shape_list.create_rectangle_filled(self.scaler.x(960), self.scaler.y(y), self.scaler.size(1920), self.scaler.size(1), color=(35, 33, 38)))

        self.batch2.append(arcade.shape_list.create_rectangle_filled(self.scaler.x(960), self.scaler.y(90), self.scaler.size(841), self.scaler.size(180), (22, 18, 32))) # Fond deck
        # Sprites des cartes F1 à F6 dans les emplacements du deck
        self.cartes_deck = arcade.SpriteList()
        for i, centre_x in enumerate([610, 750, 890, 1030, 1170, 1310]):
            carte = arcade.Sprite(f"sprites/F{i + 1}.png", self.scaler.scale * 1)
            carte.center_x = self.scaler.x(centre_x)
            carte.center_y = self.scaler.y(90)
            self.cartes_deck.append(carte)

        # On définit aussi l'interpréteur
        self.interpreteur = Interpreteur(self)

        #On met un délai pour voir que le joueur fait des actions
        self.delai_action = 0.3
        self.timer_action = 0.0

        # File d'animation des mobs
        self.file_mob = []
        self.timer_mob = 0.0
        self.delai_mob = 0.18  # délai entre chaque pas d'un mob
        # BIG mobs tués pendant le tour du joueur, en attente de division
        self._divisions_en_attente = []

        self.positions_slots = [610, 750, 890, 1030, 1170, 1310]

        # Sprite grimoire pour accéder à la DeckView        
        self.btn_grimoire = arcade.Sprite("sprites/deck_menu.png", self.scaler.scale * 0.15)
        self.btn_grimoire.center_x = self.scaler.x(1860)
        self.btn_grimoire.center_y = self.scaler.y(1000)
        self.btn_grimoire_list = arcade.SpriteList()
        self.btn_grimoire_list.append(self.btn_grimoire)

        # Texte de l'étage affiché en haut à droite sous le grimoire
        self.texte_etage_hud = arcade.Text("Etage -1", self.scaler.x(1860), self.scaler.y(945), (200, 185, 145), self.scaler.size(16), anchor_x="center", anchor_y="center", bold=True)

        self.pieges(50)
        self.mob(10)

        # On charge la sauvegarde json
        if charger_sauvegarde:
            self.charger()

    def on_show_view(self):

        self.window.background_color = arcade.color.ARSENIC

        # Musique : combat normal ou boss selon l'étage
        if not hasattr(self.window, 'music_manager'):
            self.window.music_manager = MusicManager()
        mgr = self.window.music_manager
        vol = self.window.volume_musique if hasattr(self.window, 'volume_musique') else 1.0
        boss_etages = {9, 19, 29}
        if self.etage in boss_etages:
            mgr.jouer('boss', volume=vol)
        else:
            mgr.jouer('combat', volume=vol)

        # On revient d'un choix de carte : on régénère l'étage et on reverrouille l'édition
        if self.vient_de_choix_carte:
            self.vient_de_choix_carte = False
            self.fonctions_modifiables = False
            self.vague = 0
            # Repositionner le joueur au spawn
            self.player_sprite.center_x = self.scaler.x(990)
            self.player_sprite.center_y = self.scaler.y(210)
            self.batch.clear()
            self.batch_pieges.clear()

            # etage 10 : boss BIG_goblin avec une salle vide
            if self.etage == 9:
                self.pieges(0)
                boss = BIG_Goblin(scale=1 * self.scaler.scale)
                boss.center_x = self.scaler.x(990)
                boss.center_y = self.scaler.y(690)
                boss.regarder_vers(self.player_sprite.center_x, self.player_sprite.center_y)
                self.mob_list = arcade.SpriteList()
                self.mob_list.append(boss)
                # Pas de vague affichée

            # etage 30 : salle du boss vide aussi
            elif self.etage == 29:
                self.pieges(0)
                boss = BIG_BIG_Slime(scale=0.4 * self.scaler.scale)
                boss.current_game = self  # indispensable pour la division si tué pendant le tour joueur
                case = self.scaler.size(60)
                boss.center_x = round(self.scaler.x(960) / case) * case
                boss.center_y = round(self.scaler.y(700) / case) * case
                self.mob_list = arcade.SpriteList()
                self.mob_list.append(boss)
                # Pas de vague affichée

            # etage 20 : GolemBoss salle vide aussi
            elif self.etage == 19:
                self.pieges(0)
                boss = GolemBoss(scale=1 * self.scaler.scale)
                boss.center_x = self.scaler.x(960)
                boss.center_y = self.scaler.y(990)
                self.mob_list = arcade.SpriteList()
                self.mob_list.append(boss)
                boss.creer_poings(self)
                # Pas de vague affichée
            else:
                self.pieges(50)
                # On annonce la vague 1 avant de la générer
                self.afficher_vague = True
                self.vague_timer = 1.5
                self.Text_vague = arcade.Text("Vague : 1", self.scaler.x(960), self.scaler.y(650), font_size=self.scaler.size(55), anchor_x="center", anchor_y="center", color=arcade.color.AIR_FORCE_BLUE)

    def on_resize(self, width, height):
        super().on_resize(width, height)
        self.scaler.update(width, height)

    def pieges(self, pourcentage):

        self.batch_pieges.clear()
        self.pieges_list = arcade.SpriteList()  # reset des sprites de pièges
        self.cases_vides.clear()
        self.cases_avec_obstacles.clear()
        self.cases_avec_pieges.clear()
        self.pieges_inactifs.clear()
        self.batch_pieges_inactifs.clear()
        self.obstacles = arcade.SpriteList()  # reset des sprites visuels d'obstacles

        if pourcentage==0:
            # Pas de pièges ni obstacles, mais on rempli cases_vides pour les boss
            for x in range(0, 1921, 60):
                for y in range(0, 1081, 60):
                    cx = self.scaler.x(x - 30)
                    cy = self.scaler.y(y - 30)
                    if cx >= 0 and cy >= 0:
                        self.cases_vides.append((cx, cy))
            return
        else:

            for x in range(0, 1921, 60):
                for y in range(0, 1081, 60):
                    cx = self.scaler.x(x - 30)
                    cy = self.scaler.y(y - 30)
                    # On ne garde que les cases qui ont des coordonnées positives
                    if cx >= 0 and cy >= 0:
                        self.cases_vides.append((cx, cy))

            for x in range(0, 1921, 60):
                for y in range(0, 1081, 60):

                    case_x = self.scaler.x(x-30)
                    case_y = self.scaler.y(y-30)

                    # On ignore les cases en dehors de l'écran
                    if case_x < 0 or case_y < 0:
                        continue

                    if random.randint(0,1500)<=pourcentage :

                        zone_deck = (self.scaler.x(540) < case_x < self.scaler.x(1380) and self.scaler.y(0) < case_y < self.scaler.y(180))

                        zone_secu_joueur = (abs(case_x - self.player_sprite.center_x) <= self.scaler.size(60) and abs(case_y - self.player_sprite.center_y) <= self.scaler.size(60))

                        if not zone_deck and not zone_secu_joueur:

                            nb_aleatoire=random.randint(1,8)

                            if nb_aleatoire<=4:
                                sprite_pieges = arcade.Sprite("sprites/pics_not_deployed.png", self.scaler.scale * 1)
                                sprite_pieges.center_x = case_x
                                sprite_pieges.center_y = case_y
                                self.pieges_list.append(sprite_pieges)
                                self.cases_avec_pieges.append((case_x,case_y))

                            else : 
                                self.cases_avec_obstacles.append((case_x,case_y))
                                if random.randint(0, 50) >=15 :
                                    sprite = arcade.Sprite("sprites/pilier.png", self.scaler.scale * 0.12)
                                    sprite.center_x = case_x
                                    sprite.center_y = case_y+self.scaler.y(20)
                                    self.obstacles.append(sprite)

                                else :

                                    sprite = arcade.Sprite("sprites/tonneau.png", self.scaler.scale * 0.13)
                                    sprite.center_x = case_x
                                    sprite.center_y = case_y
                                    self.obstacles.append(sprite)

            tempo_cases_vides = []

            for c in self.cases_vides:
                if c not in self.cases_avec_obstacles and c not in self.cases_avec_pieges:
                    tempo_cases_vides.append(c)

            self.cases_vides = tempo_cases_vides

    def choisir_mob(self):

        etage = self.etage
        if etage < 5:
            type_mob = "zombie"

        elif etage < 10:
            pourcentage = random.randint(1, 10)
            if pourcentage <= 6 :
                type_mob = "zombie" 
            else :
                type_mob ="gobelin"

        elif etage < 15:
            pourcentage = random.randint(1, 10)
            if pourcentage <= 3:
                type_mob = "zombie"
            elif pourcentage <= 7:
                type_mob = "gobelin"
            else:
                type_mob = "squelette"

        elif etage < 20:
            pourcentage = random.randint(1, 20)
            if pourcentage <= 5:
                type_mob = "gobelin"
            elif pourcentage <= 11:
                type_mob = "squelette"
            elif pourcentage <= 16:
                type_mob = "orc"
            else:
                type_mob = "golem"

        else:
            pourcentage = random.randint(1, 5)
            if pourcentage == 1:
                type_mob="zombie"
            elif pourcentage == 2:
                type_mob="gobelin"
            elif pourcentage == 3:
                type_mob="squelette"
            elif pourcentage == 4:
                type_mob="orc"
            else:
                type_mob="golem"

        if type_mob == "gobelin":
            return Gobelin(scale=1 * self.scaler.scale)
        elif type_mob == "zombie":
            return Zombie(scale=1 * self.scaler.scale)
        elif type_mob == "squelette":
            return Squelette(scale=1 * self.scaler.scale)
        elif type_mob == "orc":
            return Orc(scale=1 * self.scaler.scale)
        else:
            return Golem(scale=1 * self.scaler.scale)

    def mob(self, pourcentage):
        self.mob_list = arcade.SpriteList()
        
        for cases in self.cases_vides:

            zone_secu_joueur = (abs(cases[0] - self.player_sprite.center_x) <= self.scaler.size(60) and abs(cases[1] - self.player_sprite.center_y) <= self.scaler.size(60))

            if not(self.scaler.x(540)<cases[0]<self.scaler.x(1380) and self.scaler.y(0)<cases[1]<self.scaler.y(180)) and not zone_secu_joueur:

                if random.randint(1, 1200) < pourcentage:
                    if cases[0]>=1 and cases[1]>=1:
                        mob = self.choisir_mob()
                        mob.center_x = cases[0]
                        mob.center_y = cases[1]
                        self.mob_list.append(mob)

        if len(self.mob_list)==0:

            mob = self.choisir_mob()
            case = random.choice(self.cases_vides)

            zone_secu_joueur = (abs(case[0] - self.player_sprite.center_x) <= self.scaler.size(60) and abs(case[1] - self.player_sprite.center_y) <= self.scaler.size(60))

            while (case[0]<1 or case[1]<1) or (self.scaler.x(540)<case[0]<self.scaler.x(1380) and self.scaler.y(0)<case[1]<self.scaler.y(180)) or zone_secu_joueur:
                case = random.choice(self.cases_vides)
                zone_secu_joueur = (abs(case[0] - self.player_sprite.center_x) <= self.scaler.size(60) and abs(case[1] - self.player_sprite.center_y) <= self.scaler.size(60))

            mob.center_x = case[0]
            mob.center_y = case[1]
            self.mob_list.append(mob)

    def mob_vague(self, pourcentage):
        # Spawn des mobs sur les 2 cases de bord en haut, gauche et droite
        self.mob_list = arcade.SpriteList()
        marge_secu = self.scaler.size(90)

        cases_bord = []
        for cases in self.cases_vides:
            x = cases[0]
            y = cases[1]

            est_bord_gauche = x <= self.scaler.x(120)
            est_bord_droit = x >= self.scaler.x(1800)
            est_bord_haut = y >= self.scaler.y(960)

            if not (est_bord_gauche or est_bord_droit or est_bord_haut):
                continue

            if self.scaler.x(540) < x < self.scaler.x(1380) and y < self.scaler.y(180):
                continue

            zone_secu = (abs(x - self.player_sprite.center_x) <= marge_secu and abs(y - self.player_sprite.center_y) <= marge_secu)
            if zone_secu:
                continue

            cases_bord.append(cases)

        for cases in cases_bord:
            if random.randint(1, 1200) < pourcentage:
                mob = self.choisir_mob()
                mob.center_x = cases[0]
                mob.center_y = cases[1]
                self.mob_list.append(mob)

        if len(self.mob_list) == 0 and cases_bord:
            case_choisie = random.choice(cases_bord)
            mob = self.choisir_mob()
            mob.center_x = case_choisie[0]
            mob.center_y = case_choisie[1]
            self.mob_list.append(mob)

    def on_draw(self):

        self.clear()
        self.batch.draw()
        self.floor.draw()
        self.batch_cadri.draw()
        self.obstacles.draw()
        self.pieges_list.draw()
        self.batch.draw()
        self.batch2.draw()
        self.cartes_deck.draw()
        self.player_list.draw()
        self.mob_list.draw()
        self.btn_grimoire_list.draw()
        self.texte_etage_hud.text = f"Etage -{self.etage + 1}"
        self.texte_etage_hud.draw()

        # Effet slash
        if self.effet_slash:
            cx = self.player_sprite.center_x
            cy = self.player_sprite.center_y

            zone_interdite = self.scaler.x(540) < cx < self.scaler.x(1380) and cy < self.scaler.y(180)

            if not zone_interdite:
                angle_c = self.effet_slash["angle_centre"]
                duree = self.effet_slash["duree"]
                timer = self.effet_slash["timer"]

                progress = 1.0 - timer / duree

                # Calcul de l'ouverture et de la transparence
                if progress < 0.4:
                    ouverture = (progress / 0.4) * 120
                    t_alpha = progress / 0.4
                else:
                    ouverture = 120
                    t_alpha = (1.0 - progress) / 0.6

                # Limiter alpha entre 0 et 1
                if t_alpha < 0:
                    t_alpha = 0
                if t_alpha > 1:
                    t_alpha = 1

                if t_alpha > 0.05 and ouverture > 1:

                    # Couleur
                    r = int(200 + 55 * t_alpha)
                    g = int(220 + 35 * t_alpha)
                    b = 255

                    nb_seg = 14

                    # On fait 2 arcs séparément (plus simple à lire)
                    rayons = [self.scaler.size(36), self.scaler.size(48)]
                    epaisseurs = [self.scaler.size(7), self.scaler.size(4)]

                    for j in range(2):
                        rayon = rayons[j]
                        ep = epaisseurs[j]

                        for i in range(nb_seg):
                            angle1 = angle_c - ouverture / 2 + i * (ouverture / nb_seg)
                            angle2 = angle_c - ouverture / 2 + (i + 1) * (ouverture / nb_seg)

                            a1 = math.radians(angle1)
                            a2 = math.radians(angle2)

                            x1 = int(cx + math.cos(a1) * rayon)
                            y1 = int(cy + math.sin(a1) * rayon)

                            x2 = int(cx + math.cos(a2) * rayon)
                            y2 = int(cy + math.sin(a2) * rayon)

                            arcade.draw_line(x1, y1, x2, y2, (r, g, b), ep)

        # Effet push
        if self.effet_push:
            ex = self.effet_push["x"]
            ey = self.effet_push["y"]

            zone_interdite = self.scaler.x(540) < ex < self.scaler.x(1380) and ey < self.scaler.y(180)

            if not zone_interdite:
                duree = self.effet_push["duree"]
                timer = self.effet_push["timer"]

                prog = 1.0 - timer / duree

                rayon_max = self.scaler.size(55)
                rayon = int(prog * rayon_max)

                batch_push = arcade.shape_list.ShapeElementList()

                # Anneau 1
                r1 = rayon
                if r1 > 0:
                    c = int(255 * (1.0 - prog * 0.6))
                    couleur = (c, int(c * 0.4), 0)
                    ep = self.scaler.size(5)
                    forme = arcade.shape_list.create_ellipse_outline(ex, ey, r1, r1, couleur, ep)
                    batch_push.append(forme)

                # Anneau 2
                r2 = rayon - self.scaler.size(8)
                if r2 > 0:
                    c = int(255 * 0.6 * (1.0 - prog * 0.6))
                    couleur = (c, int(c * 0.4), 0)
                    ep = self.scaler.size(3)
                    forme = arcade.shape_list.create_ellipse_outline(ex, ey, r2, r2, couleur, ep)
                    batch_push.append(forme)

                # Anneau 3
                r3 = rayon - self.scaler.size(15)
                if r3 > 0:
                    c = int(255 * 0.3 * (1.0 - prog * 0.6))
                    couleur = (c, int(c * 0.4), 0)
                    ep = self.scaler.size(2)
                    forme = arcade.shape_list.create_ellipse_outline(ex, ey, r3, r3, couleur, ep)
                    batch_push.append(forme)

                batch_push.draw()

        # Projectiles
        if self.projectiles:
            batch_proj = arcade.shape_list.ShapeElementList()

            for proj in self.projectiles:
                px = int(proj["x"])
                py = int(proj["y"])

                zone_interdite = self.scaler.x(540) < px < self.scaler.x(1380) and py < self.scaler.y(180)

                if not zone_interdite:
                    forme1 = arcade.shape_list.create_ellipse_filled(px,py,self.scaler.size(9),self.scaler.size(9),(200, 210, 225))
                    forme2 = arcade.shape_list.create_ellipse_outline(px,py,self.scaler.size(12),self.scaler.size(12),(255, 255, 255),self.scaler.size(2))

                    batch_proj.append(forme1)
                    batch_proj.append(forme2)

            batch_proj.draw()

        # Barre de vie
        barre_largeur = self.scaler.size(50)
        barre_hauteur = self.scaler.size(7)

        barre_x = self.player_sprite.center_x - barre_largeur // 2
        barre_y = self.player_sprite.center_y + self.scaler.size(33)

        ratio = self.player_sprite.hp / self.player_sprite.max_hp

        if ratio < 0:
            ratio = 0
        if ratio > 1:
            ratio = 1

        # Couleur
        if ratio > 0.6:
            couleur_vie = (60, 180, 60)
        elif ratio > 0.3:
            couleur_vie = (220, 140, 0)
        else:
            couleur_vie = (200, 40, 40)

        batch_barre = arcade.shape_list.ShapeElementList()

        # Fond
        fond = arcade.shape_list.create_rectangle_filled(barre_x + barre_largeur // 2, barre_y + barre_hauteur // 2, barre_largeur, barre_hauteur, (50, 50, 50))
        batch_barre.append(fond)

        # Vie restante
        if ratio > 0:
            pleine = int(barre_largeur * ratio)
            vie = arcade.shape_list.create_rectangle_filled(barre_x + pleine // 2, barre_y + barre_hauteur // 2, pleine, barre_hauteur, couleur_vie)
            batch_barre.append(vie)

        batch_barre.draw()

        # Textes
        if self.Text_vague:
            self.Text_vague.draw()

        if self.Text_etage:
            self.Text_etage.draw()

    def on_key_press(self, symbol, modifiers):
        from menu import PauseView

        if symbol == arcade.key.ESCAPE:

            pause_view = PauseView(self)
            self.window.show_view(pause_view)

        touches_fonctions = {arcade.key.KEY_1: "f1.txt",arcade.key.KEY_2: "f2.txt",arcade.key.KEY_3: "f3.txt",arcade.key.KEY_4: "f4.txt",arcade.key.KEY_5: "f5.txt",arcade.key.KEY_6: "f6.txt"}

        if symbol in touches_fonctions and not self.interpreteur.script_en_cours:
            self.interpreteur.execute_script(touches_fonctions[symbol])
            return

        # Mapping flèche → nom du flag
        fleche_vers_flag = {
            arcade.key.UP:    "up_key",
            arcade.key.DOWN:  "down_key",
            arcade.key.LEFT:  "left_key",
            arcade.key.RIGHT: "right_key",
        }

        if symbol in fleche_vers_flag:
            flag = fleche_vers_flag[symbol]
            # Si un if_bloc est en tête de file et attend une touche, on le résout
            if (self.interpreteur.script_en_cours
                    and self.interpreteur.file_attente
                    and type(self.interpreteur.file_attente[0]) == tuple
                    and self.interpreteur.file_attente[0][0] == "if_bloc_attente"):
                _, liste_blocs, lignes = self.interpreteur.file_attente.pop(0)
                # Cherche la branche dont la condition correspond à la touche pressée
                branche_executee = False
                for type_bloc, cond, debut_bloc, fin_bloc in liste_blocs:
                    if type_bloc == "else":
                        if not branche_executee:
                            self.interpreteur.executer_bloc(lignes, debut_bloc, fin_bloc)
                        break
                    if cond is not None and cond.strip() == flag:
                        self.interpreteur.executer_bloc(lignes, debut_bloc, fin_bloc)
                        branche_executee = True
                        break
            # Les flèches ne font rien d'autre (pas d'orientation, pas de déplacement)
            return

    def on_key_release(self, symbol, modifiers):
        pass  # Les flèches ne font rien — déplacement uniquement via F1-F6

    def on_update(self, delta_time):

        # Vérification de mort du joueur à chaque frame
        if not self.player_sprite.alive:
            from menu import GameOver
            self.window.show_view(GameOver())
            return
        
        #On change la texture du sprite du joueur en fonction de son orientation
        if self.perso_haut == True:
            self.player_sprite.texture = arcade.load_texture("sprites/main_character_back.png")
            self.zone.clear()
            if self.player_sprite.center_y+self.scaler.y(60)>self.scaler.y(1050):
                for case in self.cases_avec_obstacles :
                    if case[1] == self.player_sprite.center_y+self.scaler.y(60) and case[0] == self.player_sprite.center_x:
                        return
            self.range=(self.player_sprite.center_x, self.player_sprite.center_y+self.scaler.y(60))            

        elif self.perso_bas == True:
            self.player_sprite.texture = arcade.load_texture("sprites/main_character_front.png")
            self.zone.clear()
            if self.player_sprite.center_y-self.scaler.y(60)<self.scaler.y(30):
                for case in self.cases_avec_obstacles :
                    if case[1] == self.player_sprite.center_y-self.scaler.y(60):
                        return
            self.range=(self.player_sprite.center_x, self.player_sprite.center_y-self.scaler.y(60))    

        elif self.perso_droite == True:
            self.player_sprite.texture = arcade.load_texture("sprites/profil_droit.png")
            self.zone.clear()
            if self.player_sprite.center_y+self.scaler.x(60)>self.scaler.x(1890):
                for case in self.cases_avec_obstacles :
                    if case[0] == self.player_sprite.center_x+self.scaler.x(60):
                        return
            self.range=(self.player_sprite.center_x+self.scaler.x(61), self.player_sprite.center_y)  

        elif self.perso_gauche == True:
            self.player_sprite.texture = arcade.load_texture("sprites/profil_gauche.png")
            self.zone.clear()
            if self.player_sprite.center_y-self.scaler.x(60) < self.scaler.x(30) :
                for case in self.cases_avec_obstacles :
                    if case[0] == self.player_sprite.center_x-self.scaler.x(60):
                        return
            self.range=(self.player_sprite.center_x-self.scaler.x(61), self.player_sprite.center_y)  

        # Gère le temps de pause avant d'afficher un nouvel étage
        if self.afficher_vague:
            self.vague_timer -= delta_time
            if self.vague_timer <= 0:
                self.afficher_vague = False
                self.Text_vague = None
                # Vague 1 d'un étage : spawn partout. Vagues 2 et 3 : spawn sur les bords
                if self.vague == 0:
                    self.mob(10)
                else:
                    self.mob_vague(40)

        if self.afficher_etage:
            self.etage_timer -= delta_time
            if self.etage_timer <= 0:
                self.afficher_etage = False
                self.Text_etage = None
                from menu import ChoixCarteView
                self.vient_de_choix_carte = True
                self.sauvegarder()
                self.window.show_view(ChoixCarteView(self))
        
        # Effets visuels
        if self.effet_slash:
            self.effet_slash["timer"] -= delta_time
            if self.effet_slash["timer"] <= 0:
                self.effet_slash = None

        if self.effet_push:
            self.effet_push["timer"] -= delta_time
            if self.effet_push["timer"] <= 0:
                self.effet_push = None

        # Animation des mobs
        if self.file_mob:
            self.timer_mob -= delta_time
            if self.timer_mob <= 0:
                self.timer_mob = self.delai_mob
                round_actuel = self.file_mob.pop(0)
                for mob in round_actuel:
                    if mob.alive:
                        mob.jouer_un_pas(self)
                        # Spawner les enfants si le mob vient de mourir (BIG_Slime / BIG_BIG_Slime)
                        self.spawner_enfants_si_mort(mob)
                if not self.file_mob:
                    self.fin_tour_mobs()

        elif self.interpreteur.script_en_cours:

            if not self.interpreteur.file_attente:
                # File vide : script terminé, on lance le tour des mobs
                self.interpreteur.script_en_cours = False
                self.demarrer_tour_mobs()

            else:
                premier = self.interpreteur.file_attente[0]

                # if_bloc : on évalue les conditions maintenant (au moment de l'exécution)
                if type(premier) == tuple and premier[0] == "if_bloc":
                    self.interpreteur.file_attente.pop(0)
                    _, liste_blocs, lignes = premier
                    branche_executee = False
                    for type_bloc, cond, debut_bloc, fin_bloc in liste_blocs:
                        if type_bloc == "else":
                            if not branche_executee:
                                self.interpreteur.executer_bloc(lignes, debut_bloc, fin_bloc)
                            break
                        resultat = self.interpreteur.evaluer_condition(cond)
                        if resultat == "attendre_touche":
                            # Au moins une branche attend une touche :
                            # on remet le bloc en file sous forme d'attente
                            self.interpreteur.file_attente.insert(0, ("if_bloc_attente", liste_blocs, lignes))
                            branche_executee = True
                            break
                        if resultat:
                            self.interpreteur.executer_bloc(lignes, debut_bloc, fin_bloc)
                            branche_executee = True
                            break

                # if_bloc_attente : en attente d'une touche directionnelle — on ne fait rien,
                # c'est on_key_press qui résoudra le bloc quand la touche sera pressée
                elif type(premier) == tuple and premier[0] == "if_bloc_attente":
                    pass

                # (ancien attendre_touche conservé pour compatibilité)
                elif type(premier) == tuple and premier[0] == "attendre_touche":
                    pass

                elif type(premier) == tuple and premier[0] == "while_check":
                    self.interpreteur.file_attente.pop(0)
                    _, condition, lignes, debut, fin = premier

                    if self.interpreteur.compteur_actions > self.interpreteur.max_actions:
                        print("Limite atteinte, arrêt du script")
                        self.interpreteur.script_en_cours = False
                        self.interpreteur.file_attente.clear()
                        self.demarrer_tour_mobs()
                    else:
                        condition_valide = self.interpreteur.evaluer_condition(condition)
                        if condition_valide:
                            actions_temp = []
                            self.interpreteur.executer_bloc(lignes, debut, fin, actions_temp)
                            actions_temp.append(("while_check", condition, lignes, debut, fin))
                            for action in reversed(actions_temp):
                                self.interpreteur.file_attente.insert(0, action)
                        # Si condition fausse : while terminé, on continue normalement

                elif type(premier) == tuple and premier[0] == "break":
                    self.interpreteur.file_attente.pop(0)
                    # Vide la file jusqu'au while_check inclus pour sortir de la boucle
                    while self.interpreteur.file_attente:
                        action = self.interpreteur.file_attente.pop(0)
                        if type(action) == tuple and action[0] == "while_check":
                            break  # while_check consommé, boucle quittée

                else:
                    # Action normale : on respecte le délai entre chaque action
                    self.timer_action -= delta_time
                    if self.timer_action <= 0:
                        self.timer_action = self.delai_action
                        action = self.interpreteur.file_attente.pop(0)
                        action()

        # Déplacement de tous les projectiles de manière indépendante
        projectiles_suivants = []
        for proj in self.projectiles:
            proj["timer"] -= delta_time
            if proj["timer"] > 0:
                projectiles_suivants.append(proj)
                continue
            proj["timer"] = 0.15
            new_x = proj["x"] + proj["dx"]
            new_y = proj["y"] + proj["dy"]

            if not (0 < new_x < self.scaler.x(1920) and 0 < new_y < self.scaler.y(1080)):
                continue
            touche_obstacle = False
            for c in self.cases_avec_obstacles:
                if abs(c[0] - new_x) < self.scaler.size(30) and abs(c[1] - new_y) < self.scaler.size(30):
                    touche_obstacle = True
                    break
            if touche_obstacle:
                continue
            elif self.scaler.x(540) < new_x < self.scaler.x(1380) and new_y < self.scaler.y(180):
                continue  
            else:
                marge = self.scaler.size(30)

                if proj.get("source") == "mob":
                    # Projectile ennemi : on vérifie si le joueur est touché
                    sur_new = abs(self.player_sprite.center_x - new_x) < marge and abs(self.player_sprite.center_y - new_y) < marge
                    sur_old = abs(self.player_sprite.center_x - proj["x"]) < marge and abs(self.player_sprite.center_y - proj["y"]) < marge
                    if sur_new or sur_old:
                        self.player_sprite.take_damage(proj.get("damage", 0))
                        if not self.player_sprite.alive:
                            from menu import GameOver
                            self.window.show_view(GameOver())
                        # projectile détruit au contact, on ne l'ajoute pas à projectiles_suivants
                    else:
                        proj["x"] = new_x
                        proj["y"] = new_y
                        projectiles_suivants.append(proj)

                else:
                    # Vérifier la collision sur la nouvelle position ET l'ancienne, ça permet de toucher un mob qui s'est déplacé vers la balle pendant une frame
                    mob_touche = None
                    for mob in self.mob_list:
                        # Demi-hitbox adaptée à la taille du mob
                        # GolemBoss/GolemFist : collision sur l'axe Y uniquement (plein écran en largeur)
                        if type(mob).__name__ in ("GolemBoss", "GolemFist"):
                            demi_h = self.scaler.size(getattr(mob, 'DEMI_HAUTEUR', 90))
                            sur_nouvelle = abs(mob.center_y - new_y) < demi_h
                            sur_ancienne = abs(mob.center_y - proj["y"]) < demi_h
                        else:
                            demi = self.scaler.size(60 * getattr(mob, 'taille_cases', 1) // 2)
                            sur_nouvelle = abs(mob.center_x - new_x) < demi and abs(mob.center_y - new_y) < demi
                            sur_ancienne = abs(mob.center_x - proj["x"]) < demi and abs(mob.center_y - proj["y"]) < demi
                        if sur_nouvelle or sur_ancienne:
                            mob_touche = mob
                            break
                    if mob_touche:
                        # Pour le shoot, l'attaque vient de la direction opposée au déplacement du projectile
                        attaque_x = mob_touche.center_x - proj["dx"]
                        attaque_y = mob_touche.center_y - proj["dy"]
                        if mob_touche.peut_subir_degats(attaque_x, attaque_y):
                            mob_touche.take_damage(proj.get("damage", self.player_sprite.damage))
                        # Les BIG mobs sont gérés par traiter_divisions_en_attente
                        if not mob_touche.alive and not hasattr(mob_touche, 'mort_position'):
                            mob_touche.remove_from_sprite_lists()
                        # projectile détruit au contact
                    else:
                        proj["x"] = new_x
                        proj["y"] = new_y
                        projectiles_suivants.append(proj)
        self.projectiles = projectiles_suivants
        self.traiter_divisions_en_attente()

        self.tour()

    def traiter_divisions_en_attente(self):
        for mob in list(self.mob_list):
            if not mob.alive and hasattr(mob, 'mort_position'):
                self.spawner_enfants_si_mort(mob)
                mob.remove_from_sprite_lists()

    def sont_adjacent(self, a, b):
        #V"rifie si un ennemi et le joueur sont adjacent pour infliger des dégâts aux ennemis
        step = self.scaler.size(60)
        dx = abs(a.center_x - b.center_x)
        dy = abs(a.center_y - b.center_y)
        return dx + dy == step

    def move_player(self, x, y):

        from menu import GameOver
        new_x = self.player_sprite.center_x + x
        new_y = self.player_sprite.center_y + y
        obstacle=False

        #On vérifie si la case sur laquelle veut aller le joueur est libre avant de le déplacer
        for cases in self.cases_avec_obstacles :
            if cases[0]-self.scaler.x(30) < new_x < cases[0]+self.scaler.x(30) and cases[1]-self.scaler.y(30) < new_y < cases[1]+self.scaler.y(30):
                obstacle=True

        if not (0 < new_x < self.scaler.x(1920) and 0 < new_y < self.scaler.y(1080)):
            obstacle=True
        
        elif self.scaler.x(540) < new_x < self.scaler.x(1380) and 0 < new_y < self.scaler.y(180):
            obstacle=True

        if obstacle==True:
            return
        
        # On vérifie maintenant la collision avec les mobs de la liste de mobs
        for mob in self.mob_list:
            if type(mob).__name__ == "GolemBoss":
                demi_h = self.scaler.size(mob.DEMI_HAUTEUR)
                if abs(new_y - mob.center_y) < demi_h:
                    self.player_sprite.hp    = 0
                    self.player_sprite.alive = False
                    from menu import GameOver
                    self.window.show_view(GameOver())
                    return
                continue  # pas de blocage de déplacement latéral contre le corps du golem
            taille = mob.taille_cases if hasattr(mob, 'taille_cases') else 1
            rayon = self.scaler.size(60 * taille // 2)
            if rayon == 0:
                rayon = self.scaler.size(30)  
            if abs(new_x - mob.center_x) < rayon and abs(new_y - mob.center_y) < rayon:
                return
        
        #On vérifie si la case sur laquelle il va n'est pas un piège. Si s'en est un, le joueur orend des dégâts et il ne peux plus passer sur cette case
        for cases in self.cases_avec_pieges :
            if cases[0]-self.scaler.x(30) < new_x < cases[0]+self.scaler.x(30) and cases[1]-self.scaler.y(30) < new_y < cases[1]+self.scaler.y(30):
                self.player_sprite.take_damage(10)
                self.cases_avec_pieges.remove(cases)
                self.pieges_inactifs.append(cases)
                # Changer la texture du sprite piège pour montrer qu'il deploye
                for sp in self.pieges_list:
                    if abs(sp.center_x - cases[0]) < self.scaler.size(5) and abs(sp.center_y - cases[1]) < self.scaler.size(5):
                        sp.texture = arcade.load_texture("sprites/pics_deployed.png")
                        break
                self.cases_avec_obstacles.append(cases)

        if not self.player_sprite.alive:
            game_over_view = GameOver()
            self.window.show_view(game_over_view)
            return

        # Déplacement du joueur
        self.player_sprite.center_x = new_x
        self.player_sprite.center_y = new_y

        for mob in self.mob_list:
            mob.move_counter += 1

    def go_up(self): #Fait monter le personnage d'une case

        self.move_player(0,self.scaler.y(60))

    def go_down(self):#Fait descendre le personnage d'une case

        self.move_player(0,-self.scaler.y(60))

    def go_right(self):#Décale le personnage à droite

        self.move_player(self.scaler.x(60),0)

    def go_left(self):#Décale le personnage à gauche

        self.move_player(-self.scaler.x(60),0)

    def turn_left(self):#Change l'orientation du personnage d'un cran à gauche

        if self.perso_bas == True :
            self.perso_bas = False
            self.perso_droite = True
        
        elif self.perso_droite == True :
            self.perso_droite = False
            self.perso_haut = True

        elif self.perso_haut == True :
            self.perso_haut = False
            self.perso_gauche = True

        else :
            self.perso_gauche = False
            self.perso_bas = True

    def turn_right(self): #Change l'orientation du personnage d'un cran à droite
        
        if self.perso_bas == True :
            self.perso_bas = False
            self.perso_gauche = True
        
        elif self.perso_droite == True :
            self.perso_droite = False
            self.perso_bas = True

        elif self.perso_haut == True :
            self.perso_haut = False
            self.perso_droite = True

        else :
            self.perso_gauche = False
            self.perso_haut = True

    def slash(self): #L'attaque de base du joueur qui inflige des dégâts dans la range
        if self.perso_haut:
            angle_c = 90
        elif self.perso_bas:
            angle_c = 270
        elif self.perso_droite:
            angle_c = 0
        else:
            angle_c = 180
        self.effet_slash = {"timer": 0.40, "duree": 0.40, "angle_centre": angle_c}

        for mob in self.mob_list:
            # GolemBoss/GolemFist : hitbox plein écran en largeur, DEMI_HAUTEUR en hauteur
            if type(mob).__name__ in ("GolemBoss", "GolemFist"):
                demi_h = self.scaler.size(getattr(mob, 'DEMI_HAUTEUR', 90))
                if abs(self.range[1] - mob.center_y) < demi_h:
                    if mob.peut_subir_degats(self.player_sprite.center_x, self.player_sprite.center_y):
                        mob.take_damage(self.player_sprite.damage)
                    if not mob.alive and not hasattr(mob, 'mort_position'):
                        mob.remove_from_sprite_lists()
                    break
                continue
            taille = mob.taille_cases if hasattr(mob, 'taille_cases') else 1
            demi_hitbox = self.scaler.size(60 * taille // 2 + 30)
            if abs(self.range[0] - mob.center_x) < demi_hitbox and abs(self.range[1] - mob.center_y) < demi_hitbox:
                if mob.peut_subir_degats(self.player_sprite.center_x, self.player_sprite.center_y):
                    mob.take_damage(self.player_sprite.damage)
                if not mob.alive and not hasattr(mob, 'mort_position'):
                    mob.remove_from_sprite_lists()
                break
    
    def push(self): #Attaque push qui repousse l'ennemi d'une case en arrière

        rx= self.range[0]
        ry = self.range[1]
        marge = self.scaler.size(30)
        step = self.scaler.size(60)

        for mob in list(self.mob_list):
            # GolemBoss/GolemFist : hitbox basée sur DEMI_HAUTEUR
            if type(mob).__name__ in ("GolemBoss", "GolemFist"):
                demi_h = self.scaler.size(getattr(mob, 'DEMI_HAUTEUR', 90))
                if abs(mob.center_y - ry) < demi_h:
                    if mob.peut_subir_degats(self.player_sprite.center_x, self.player_sprite.center_y):
                        mob.take_damage(self.player_sprite.damage)
                    if not mob.alive and not hasattr(mob, 'mort_position'):
                        mob.remove_from_sprite_lists()
                    break
                continue
            taille = mob.taille_cases if hasattr(mob, 'taille_cases') else 1
            demi_hitbox = self.scaler.size(60 * taille // 2 + 30)
            if abs(mob.center_x - rx) < demi_hitbox and abs(mob.center_y - ry) < demi_hitbox:

                if mob.peut_subir_degats(self.player_sprite.center_x, self.player_sprite.center_y):
                    mob.take_damage(self.player_sprite.damage)
                # Effet visuel d'impact sur la case
                # Direction du push
                pdx = mob.center_x - self.player_sprite.center_x
                pdy = mob.center_y - self.player_sprite.center_y
                self.effet_push = {"timer": 0.35, "duree": 0.35, "x": rx, "y": ry, "dx": pdx, "dy": pdy}

                if mob.alive:
                    dx = mob.center_x - self.player_sprite.center_x
                    dy = mob.center_y - self.player_sprite.center_y

                    if dx != 0:
                        nx = mob.center_x + (step if dx > 0 else -step)
                        ny = mob.center_y
                    else:
                        nx = mob.center_x
                        ny = mob.center_y + (step if dy > 0 else -step)

                    if self.position_valide(nx, ny):
                        case_libre = True
                        for m in self.mob_list:
                            if m is not mob and abs(m.center_x - nx) < marge and abs(m.center_y - ny) < marge:
                                case_libre = False
                                break
                        if case_libre:
                            mob.center_x = nx
                            mob.center_y = ny
                break

    def shoot(self):  # Tire un projectile

        distance_case = self.scaler.size(60)

        # Déterminer la direction du tir
        if self.perso_haut:
            deplacement_x = 0
            deplacement_y = distance_case
        elif self.perso_bas:
            deplacement_x = 0
            deplacement_y = -distance_case
        elif self.perso_droite:
            deplacement_x = distance_case
            deplacement_y = 0
        else:
            deplacement_x = -distance_case
            deplacement_y = 0

        # Position de départ du projectile
        position_x = self.player_sprite.center_x + deplacement_x
        position_y = self.player_sprite.center_y + deplacement_y

        # Vérifier si la première case est bloquée
        case_bloquee = False

        for obstacle in self.cases_avec_obstacles:
            distance_x = abs(obstacle[0] - position_x)
            distance_y = abs(obstacle[1] - position_y)

            if distance_x < self.scaler.size(30) and distance_y < self.scaler.size(30):
                case_bloquee = True

        # Vérifier si on est dans une zone interdite
        dans_zone_interdite = False

        if self.scaler.x(540) < position_x < self.scaler.x(1380):
            if position_y < self.scaler.y(180):
                dans_zone_interdite = True

        # Si impossible de tirer
        if case_bloquee or dans_zone_interdite:
            return

        # Création du projectile
        nouveau_projectile = {"x": float(position_x), "y": float(position_y), "dx": deplacement_x, "dy": deplacement_y, "timer": 0.15}

        self.projectiles.append(nouveau_projectile)

    def on_mouse_press(self, _x, _y, _button, _modifiers):#Permet d'ouvrir la DeckView ou de lancer des fonctions
        from menu import DeckView

        if self.scaler.x(1835) < _x < self.scaler.x(1885) and self.scaler.y(975) < _y < self.scaler.y(1025):

            deck_view = DeckView(self, modifiable=self.fonctions_modifiables)
            self.window.show_view(deck_view)
            return

        if not self.interpreteur.script_en_cours:
            for index, centre_x in enumerate(self.positions_slots):
                if self.scaler.x(centre_x - 60) < _x < self.scaler.x(centre_x + 60) and self.scaler.y(10) < _y < self.scaler.y(170):
                    self.interpreteur.execute_script(f"f{index + 1}.txt")
                    self.timer_action = 0.0
                    return

    def position_valide(self, x, y): # On vérifie si les coordonnées x et y ne sont pas incluses dans des zones interdites, ou dans les obstacles de la map

        if not (0 < x < self.scaler.x(1920) and 0 < y < self.scaler.y(1080)):
            return False
        
        elif self.scaler.x(540) < x < self.scaler.x(1380) and 0 < y < self.scaler.y(180):
            return False

        for cases in self.cases_avec_obstacles:
            if cases[0] - self.scaler.x(30) < x < cases[0] + self.scaler.x(30) and cases[1] - self.scaler.y(30) < y < cases[1] + self.scaler.y(30):
                return False

        return True

    def spawner_enfants_si_mort(self, mob):
        # Vérifie si le mob a une position de mort
        if not hasattr(mob, "mort_position"):
            return

        position_x, position_y = mob.mort_position
        taille_case = self.scaler.size(60)

        # Positions autour du centre
        positions_autour = [(-taille_case, -taille_case), (taille_case, -taille_case), (-taille_case, taille_case), (taille_case, taille_case)]

        # Déterminer le type d'enfant à créer
        type_enfant = None
        echelle = None

        if type(mob).__name__ == "BIG_BIG_Slime":
            type_enfant = BIG_Slime
            echelle = 2 * self.scaler.scale

        elif type(mob).__name__ == "BIG_Slime":
            type_enfant = Slime
            echelle = 1 * self.scaler.scale

        # Sinon on ne fait rien
        if type_enfant is None:
            return

        # Création des enfants
        for dx, dy in positions_autour:
            enfant = type_enfant(scale=echelle)
            enfant.center_x = position_x + dx
            enfant.center_y = position_y + dy
            if hasattr(enfant, 'current_game'):
                enfant.current_game = self
            self.mob_list.append(enfant)

    def demarrer_tour_mobs(self):
        
        mobs_vivants = []
        for mob in self.mob_list:
            if mob.alive:
                mobs_vivants.append(mob)
        if not mobs_vivants:
            return

        max_pas = 1
        for mob in mobs_vivants:
            nb = mob.nb_pas_animation if hasattr(mob, 'nb_pas_animation') else 1
            if nb > max_pas:
                max_pas = nb

        self.file_mob = []
        for round_num in range(max_pas):
            groupe = []
            for mob in mobs_vivants:
                if mob.nb_pas_animation if hasattr(mob, 'nb_pas_animation') else 1 > round_num:
                    groupe.append(mob)
            if groupe:
                self.file_mob.append(groupe)

        self.timer_mob = 0.0

    def fin_tour_mobs(self):
        
        self.verifier_pieges_mobs()
        marge = self.scaler.size(30)
        projectiles_apres_mobs = []
        for proj in self.projectiles:
            mob_marche_dessus = None
            for mob in self.mob_list:
                if abs(mob.center_x - proj["x"]) < marge and abs(mob.center_y - proj["y"]) < marge:
                    mob_marche_dessus = mob
                    break
            if mob_marche_dessus:
                mob_marche_dessus.take_damage(proj.get("damage", self.player_sprite.damage))
                if not mob_marche_dessus.alive and not hasattr(mob_marche_dessus, 'mort_position'):
                    mob_marche_dessus.remove_from_sprite_lists()
            else:
                projectiles_apres_mobs.append(proj)
        self.projectiles = projectiles_apres_mobs

    def verifier_pieges_mobs(self):
        
        marge = self.scaler.size(30)
        for mob in list(self.mob_list):
            # Le GolemBoss et ses poings sont immunisés aux pièges
            if type(mob).__name__ == "GolemBoss" or type(mob).__name__ == "GolemFist":
                continue
            for cases in list(self.cases_avec_pieges):
                if (cases[0] - marge < mob.center_x < cases[0] + marge and cases[1] - marge < mob.center_y < cases[1] + marge):
                    mob.take_damage(10)
                    # Le piège se déclenche : il devient un obstacle
                    self.cases_avec_pieges.remove(cases)
                    self.pieges_inactifs.append(cases)
                    self.cases_avec_obstacles.append(cases)
                    # On met à jour le sprite du piège pour montrer qu'il est déployé
                    for sp in self.pieges_list:
                        if abs(sp.center_x - cases[0]) < self.scaler.size(5) and abs(sp.center_y - cases[1]) < self.scaler.size(5):
                            sp.texture = arcade.load_texture("sprites/pics_deployed.png")
                            break
                    if not mob.alive and not hasattr(mob, 'mort_position'):
                        mob.remove_from_sprite_lists()
                    break  # Un seul piège par mob par tour

    def tour(self): # Fonctionnement d'un tour de jeu pour les ennemis et le joueur

        if self.tour_joueur>2 and not self.file_mob:
            self.demarrer_tour_mobs()
            self.tour_joueur = True

        if len(self.mob_list) == 0 and not self.afficher_vague and not self.afficher_etage and not self.file_mob:

            # etage 30 (self.etage == 29) si le boss tué = victoire
            if self.etage == 29:
                from menu import VictoireView
                self.window.show_view(VictoireView())
                return

            # etage 20 (self.etage == 19)
            if self.etage == 19:
                self.afficher_etage = True
                gain_hp = 30
                self.player_sprite.max_hp = min(1000, self.player_sprite.max_hp + gain_hp)
                self.player_sprite.hp = self.player_sprite.max_hp
                self.vague = 0
                self.etage += 1
                self.etage_timer = 0.5
                self.Text_etage = None
                return

            # etage 10 (self.etage == 9)
            if self.etage == 9:
                self.afficher_etage = True
                gain_hp = 30
                self.player_sprite.max_hp = min(1000, self.player_sprite.max_hp + gain_hp)
                self.player_sprite.hp = self.player_sprite.max_hp
                self.vague = 0
                self.etage += 1
                self.etage_timer = 0.5  # délai très court avant ChoixCarte
                self.Text_etage = None  # pas de texte d'étage affiché
                return

            if self.vague<2:
                self.afficher_vague = True
                self.vague += 1
                self.vague_timer = 3
                self.Text_vague=arcade.Text("Vague : "+str(self.vague+1), self.scaler.x(960), self.scaler.y(650), font_size=self.scaler.size(55), anchor_x="center", anchor_y="center", color=arcade.color.AIR_FORCE_BLUE)
            else : 
                self.afficher_etage = True
                # +30 hp par étage
                gain_hp = 30
                self.player_sprite.max_hp = min(1000, self.player_sprite.max_hp + gain_hp)
                self.player_sprite.hp = self.player_sprite.max_hp
                self.vague = 0
                self.etage += 1
                self.etage_timer = 3
                self.Text_etage=arcade.Text("Etage -"+str(self.etage+1), self.scaler.x(960), self.scaler.y(650), font_size=self.scaler.size(55), anchor_x="center", anchor_y="center", color=arcade.color.AIR_FORCE_BLUE)

    def sauvegarder(self):
        import json
        # On sauvegarde etage+1 pour que le fichier soit lisible :
        # etage:1 dans le json = Étage -1, etage:28 = Étage -28, etage:30 = boss
        data = {"etage": self.etage + 1,"vague": self.vague,"hp": self.player_sprite.hp,"max_hp": self.player_sprite.max_hp,"damage": self.player_sprite.damage,"cartes_debloquees": self.cartes_debloquees}
        try:
            with open("sauvegarde.json", "w", encoding="utf-8") as f:
                json.dump(data, f)
            print("Partie sauvegardée.")
        except Exception as erreur:
            print(f"Erreur de sauvegarde : {erreur}")

    def charger(self):
        import json
        try:
            with open("sauvegarde.json", "r", encoding="utf-8") as f:
                data = json.load(f)
            # etage dans le json = numéro lisible, on retire 1 pour l'index interne
            etage_json = data.get("etage", 1)
            self.etage = max(0, etage_json - 1)
            self.vague = data.get("vague", 0)
            self.player_sprite.hp = data.get("hp", 100)
            self.player_sprite.max_hp = data.get("max_hp", 100)
            self.player_sprite.damage = data.get("damage", 5)
            self.cartes_debloquees = data.get("cartes_debloquees", {})
            # Si on charge directement sur un étage boss, on force
            if self.etage == 9 or self.etage == 19 or self.etage == 29:
                self.vient_de_choix_carte = True
            print("Partie chargée.")
        except FileNotFoundError:
            print("Aucune sauvegarde trouvée.")
        except Exception as erreur:
            print(f"Erreur de chargement : {erreur}")

    def on_close(self):
        arcade.close_window()