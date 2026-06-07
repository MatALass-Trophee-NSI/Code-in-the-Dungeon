from music_manager import MusicManager
import arcade
from game_view import GameView
from scaling import ScreenScaler
from fonctions import Fonctions

class Start_menuView(arcade.View):

    def __init__(self):
        super().__init__()

        # Mise en place du responsive
        if not hasattr(self.window, "scaler"):
            self.window.scaler = ScreenScaler(1920, 1080)
            self.window.scaler.update(self.window.width, self.window.height)

        self.scaler = self.window.scaler

        # Échelle des boutons sprites adaptée à la résolution
        scale_btn = self.scaler.scale * 0.38

        # Sprites des boutons — les fichiers PNG sont dans le dossier sprites/
        self.btn_new_game = arcade.Sprite("sprites/NewGame_button.png",scale_btn)
        self.btn_play = arcade.Sprite("sprites/Play_button.png",scale_btn)
        self.btn_options = arcade.Sprite("sprites/Option_button.png",scale_btn)
        self.btn_exit = arcade.Sprite("sprites/Exit_button.png",scale_btn)

        # Positions des boutons
        self.btn_new_game.center_x = self.scaler.x(960)
        self.btn_new_game.center_y = self.scaler.y(620)
        self.btn_play.center_x = self.scaler.x(960)
        self.btn_play.center_y = self.scaler.y(490)
        self.btn_options.center_x = self.scaler.x(960)
        self.btn_options.center_y = self.scaler.y(360)
        self.btn_exit.center_x = self.scaler.x(960)
        self.btn_exit.center_y = self.scaler.y(230)

        #Liste de sprites comprenant les boutons
        self.boutons = arcade.SpriteList()
        self.boutons.extend([self.btn_new_game, self.btn_play, self.btn_options, self.btn_exit])

        # Blocs sur les côtés
        self.fond = arcade.shape_list.ShapeElementList()
        couleur_pierre = (38, 32, 52)
        couleur_pierre_bord = (55, 46, 72)

        # Colonne gauche
        for k in range(18):
            y = k * self.scaler.size(60)
            if k % 2 == 0 :
                nuance = couleur_pierre
            else :
                nuance = couleur_pierre_bord

            self.fond.append(arcade.shape_list.create_rectangle_filled(self.scaler.x(45), y + self.scaler.size(30),self.scaler.size(90), self.scaler.size(58), nuance))
        
        # Colonne droite
        for k in range(18):
            y = k * self.scaler.size(60)
            if k % 2 == 0 :
                nuance = couleur_pierre
            else : 
                nuance = couleur_pierre_bord

            self.fond.append(arcade.shape_list.create_rectangle_filled(self.scaler.x(1875), y + self.scaler.size(30), self.scaler.size(90), self.scaler.size(58), nuance))
        # Haut
        self.fond.append(arcade.shape_list.create_rectangle_filled(self.scaler.x(960), self.scaler.y(1065), self.scaler.x(1920), self.scaler.size(30), couleur_pierre_bord))
        # Bas
        self.fond.append(arcade.shape_list.create_rectangle_filled(self.scaler.x(960), self.scaler.size(15), self.scaler.x(1920), self.scaler.size(30), couleur_pierre_bord))
        # Titre du jeu
        self.texteP = arcade.Text("CODE IN THE DUNGEON",self.scaler.x(960), self.scaler.y(830),(220, 195, 130), self.scaler.size(68),bold=True, anchor_x="center", anchor_y="center")
        # Sous-titre
        self.texte_sous_titre = arcade.Text("Jusqu'où pourras-tu descendre ?", self.scaler.x(960), self.scaler.y(760), (140, 115, 80), self.scaler.size(20), italic=True, anchor_x="center", anchor_y="center")

    def on_show_view(self):
        # Initialise le gestionnaire de musique si besoin, puis lance la musique de menu
        if not hasattr(self.window, 'music_manager'):
            self.window.music_manager = MusicManager()
        self.window.music_manager.jouer('menu', volume=getattr(self.window, 'volume_musique', 1.0))
        # Couleur du fond de la fenêtre
        self.window.background_color = (22, 18, 32)

    def on_resize(self, width, height): #Sert tjs à rien tant qu'on a pas mis la fenêtre en resizable
        super().on_resize(width, height)
        self.scaler.update(width, height)

    def on_draw(self):
        self.clear()
        self.fond.draw()
        self.boutons.draw()
        self.texteP.draw()
        self.texte_sous_titre.draw()

    def on_mouse_press(self, _x, _y, _button, _modifiers):

        # nouvelle partie : on lance le tutoriel d'abord
        if abs(_x - self.btn_new_game.center_x) < self.scaler.size(220) and abs(_y - self.btn_new_game.center_y) < self.scaler.size(50):
            from tutorial import TutorialView
            tuto = TutorialView()
            self.window.show_view(tuto)

        # relance le jeu depuis la dernière sauvegarde sur sauvegarde.json
        elif abs(_x - self.btn_play.center_x) < self.scaler.size(160) and abs(_y - self.btn_play.center_y) < self.scaler.size(50):
            game_view = GameView(charger_sauvegarde=True)
            self.window.show_view(game_view)

        # Options, il faut faire les différents paramètres et réglages et que ça ait un impact sur le jeu
        elif abs(_x - self.btn_options.center_x) < self.scaler.size(185) and abs(_y - self.btn_options.center_y) < self.scaler.size(50):
            option = OptionView(vue_precedente=None)
            self.window.show_view(option)

        # exit, nous fait quitter le jeu
        elif abs(_x - self.btn_exit.center_x) < self.scaler.size(130) and abs(_y - self.btn_exit.center_y) < self.scaler.size(50):
            arcade.close_window()

    def on_close(self):
        arcade.close_window()

class OptionView(arcade.View):

    def __init__(self, vue_precedente=None):
        super().__init__()

        if not hasattr(self.window, "scaler"):
            self.window.scaler = ScreenScaler(1920, 1080)
            self.window.scaler.update(self.window.width, self.window.height)

        self.scaler = self.window.scaler

        # La vue vers laquelle revenir quand on ferme les options
        self.vue_precedente = vue_precedente

        if not hasattr(self.window, "volume_musique"):
            self.window.volume_musique = 1.0
        if not hasattr(self.window, "fullscreen_actif"):
            self.window.fullscreen_actif = True

        self.val_musique = self.window.volume_musique
        self.slider_actif = None

        self.resolutions = [(1280, 720), (1600, 900), (1920, 1080)]

        self.texte_titre = arcade.Text("OPTIONS", 0, 0, (220, 195, 130), 1, bold=True, anchor_x="center", anchor_y="center")
        self.texte_vol_musique = arcade.Text("Volume musique", 0, 0, (180, 155, 100), 1, anchor_x="left", anchor_y="center")
        self.texte_resolution = arcade.Text("Résolution", 0, 0, (180, 155, 100), 1, anchor_x="left", anchor_y="center")
        self.texte_fullscreen = arcade.Text("Plein écran", 0, 0, (180, 155, 100), 1, anchor_x="left", anchor_y="center")

        # Sprite Exit à la place du texte retour
        self.btn_exit = arcade.Sprite("sprites/Exit_button.png", self.scaler.scale * 0.38)
        self.btn_exit_list = arcade.SpriteList()
        self.btn_exit_list.append(self.btn_exit)

        # Décor et positions
        self.decor = arcade.shape_list.ShapeElementList()
        self.recalculer()

    def recalculer(self):
        # Recalcule toutes les positions depuis self.scaler
        s = self.scaler

        # Décor colonnes de pierre
        self.decor = arcade.shape_list.ShapeElementList()
        couleur_pierre = (38, 32, 52)
        couleur_pierre_bord = (55, 46, 72)
        for row in range(18):
            y = row * s.size(60)
            nuance = couleur_pierre if row % 2 == 0 else couleur_pierre_bord
            self.decor.append(arcade.shape_list.create_rectangle_filled(s.x(45),   y + s.size(30), s.size(90), s.size(58), nuance))
            self.decor.append(arcade.shape_list.create_rectangle_filled(s.x(1875), y + s.size(30), s.size(90), s.size(58), nuance))

        self.sl_x = s.x(760)
        self.sl_mus_y = s.y(580)
        self.sl_larg = s.size(400)
        self.sl_haut = s.size(10)
        self.sl_rayon = s.size(14)

        self.texte_titre.x = s.x(960); self.texte_titre.y       = s.y(900); self.texte_titre.font_size       = s.size(65)
        self.texte_vol_musique.x = s.x(760); self.texte_vol_musique.y = s.y(620); self.texte_vol_musique.font_size = s.size(20)
        self.texte_resolution.x = s.x(760); self.texte_resolution.y  = s.y(460); self.texte_resolution.font_size  = s.size(20)
        self.texte_fullscreen.x = s.x(760); self.texte_fullscreen.y  = s.y(330); self.texte_fullscreen.font_size  = s.size(20)

        # Repositionnement du sprite Exit
        self.btn_exit.center_x = s.x(960)
        self.btn_exit.center_y = s.y(112)
        self.btn_exit.scale = s.scale * 0.38

    def curseur_x(self, valeur):
        return self.sl_x + int(valeur * self.sl_larg)

    def on_show_view(self):
        mgr = getattr(self.window, 'music_manager', None)
        if mgr:
            mgr.jouer('menu', volume=getattr(self.window, 'volume_musique', 1.0))
        self.window.background_color = (22, 18, 32)

    def on_resize(self, width, height):
        super().on_resize(width, height)
        self.scaler.update(width, height)
        self.recalculer()

    def on_draw(self):
        s = self.scaler
        self.clear()
        self.decor.draw()

        self.texte_titre.draw()
        self.texte_vol_musique.draw()
        self.texte_resolution.draw()
        self.texte_fullscreen.draw()

        self.dessiner_slider(self.sl_mus_y, self.val_musique)

        # Boutons résolution 
        for index, (larg, haut) in enumerate(self.resolutions):
            bx = s.x(760 + index * 220); by = s.y(340); bw = s.size(180); bh = s.size(50)
            est = (larg, haut) == (self.window.width, self.window.height)
            grise = self.window.fullscreen_actif or self.vue_precedente is not None
            couleur_fond = (35, 30, 20) if grise else ((100, 75, 35) if est else (50, 40, 25))
            couleur_bord = (60, 50, 30) if grise else (100, 75, 35)
            couleur_texte = (80, 65, 45) if grise else ((220, 195, 130) if est else (160, 135, 90))
            arcade.draw_lbwh_rectangle_filled(bx, by, bw, bh, couleur_fond)
            arcade.draw_lbwh_rectangle_outline(bx, by, bw, bh, couleur_bord, s.size(2))
            arcade.draw_text(f"{larg}×{haut}", bx + bw // 2, by + bh // 2, couleur_texte, s.size(14), anchor_x="center", anchor_y="center", bold=(est and not grise))

        # Bouton fullscreen
        bx = s.x(760); by = s.y(210); bw = s.size(220); bh = s.size(50)
        grise_fs = self.vue_precedente is not None
        couleur_fs = (35, 30, 20) if grise_fs else ((100, 75, 35) if self.window.fullscreen_actif else (50, 40, 25))
        arcade.draw_lbwh_rectangle_filled(bx, by, bw, bh, couleur_fs)
        arcade.draw_lbwh_rectangle_outline(bx, by, bw, bh, (60, 50, 30) if grise_fs else (100, 75, 35), s.size(2))
        arcade.draw_text("Non disponible en jeu" if grise_fs else ("Activé" if self.window.fullscreen_actif else "Désactivé"), bx + bw // 2, by + bh // 2, (80, 65, 45) if grise_fs else (220, 195, 130), s.size(13) if grise_fs else s.size(15), anchor_x="center", anchor_y="center")

        # Bouton retour
        self.btn_exit_list.draw()

    def dessiner_slider(self, sy, valeur):
        s = self.scaler
        cx = self.curseur_x(valeur)
        arcade.draw_lbwh_rectangle_filled(self.sl_x, sy - self.sl_haut // 2, self.sl_larg, self.sl_haut, (60, 50, 35))
        arcade.draw_lbwh_rectangle_filled(self.sl_x, sy - self.sl_haut // 2, int(valeur * self.sl_larg), self.sl_haut, (160, 120, 40))
        arcade.draw_circle_filled(cx, sy, self.sl_rayon, (220, 195, 130))
        arcade.draw_circle_outline(cx, sy, self.sl_rayon, (100, 75, 35), s.size(2))
        arcade.draw_text(f"{int(valeur * 100)} %", self.sl_x + self.sl_larg + s.size(20), sy, (180, 155, 100), s.size(16), anchor_x="left", anchor_y="center")

    def sur_slider(self, x, y, sy, valeur):
        cx = self.curseur_x(valeur)
        r  = self.sl_rayon + self.scaler.size(5)
        return abs(x - cx) < r and abs(y - sy) < r

    def on_mouse_press(self, x, y, button, modifiers):
        s = self.scaler

        if self.sur_slider(x, y, self.sl_mus_y, self.val_musique) or (self.sl_x <= x <= self.sl_x + self.sl_larg and abs(y - self.sl_mus_y) < s.size(12)):
            self.slider_actif = "musique"
            return

        # Boutons résolution
        for index, (larg, haut) in enumerate(self.resolutions):
            bx = s.x(760 + index * 220); by = s.y(340); bw = s.size(180); bh = s.size(50)
            if bx <= x <= bx + bw and by <= y <= by + bh:
                if not self.window.fullscreen_actif and self.vue_precedente is None:
                    self.window.set_size(larg, haut)
                    self.scaler.update(larg, haut)
                    self.recalculer()
                return

        # Bouton fullscreen
        bx = s.x(760); by = s.y(210); bw = s.size(220); bh = s.size(50)
        if bx <= x <= bx + bw and by <= y <= by + bh:
            if self.vue_precedente is None:
                self.window.fullscreen_actif = not self.window.fullscreen_actif
                self.window.set_fullscreen(self.window.fullscreen_actif)
                if not self.window.fullscreen_actif:
                    self.window.set_size(1280, 720)
                    self.scaler.update(1280, 720)
                else:
                    self.scaler.update(self.window.width, self.window.height)
                self.recalculer()
            return

        # Bouton retour
        if abs(x - self.btn_exit.center_x) < s.size(130) and abs(y - self.btn_exit.center_y) < s.size(50):
            if self.vue_precedente:
                self.window.show_view(self.vue_precedente)
            else:
                self.window.show_view(Start_menuView())

    def on_mouse_drag(self, x, y, dx, dy, buttons, modifiers):
        if self.slider_actif == "musique":
            self.val_musique = max(0.0, min(1.0, (x - self.sl_x) / self.sl_larg))
            self.window.volume_musique = self.val_musique
            mgr = getattr(self.window, 'music_manager', None)
            if mgr:
                mgr.set_volume(self.window.volume_musique)

    def on_mouse_release(self, x, y, button, modifiers):
        self.slider_actif = None

    def on_key_press(self, key, modifiers):
        if key == arcade.key.ESCAPE:
            if self.vue_precedente:
                self.window.show_view(self.vue_precedente)
            else:
                self.window.show_view(Start_menuView())

    def on_close(self):
        arcade.close_window()

class PauseView(arcade.View):

    def __init__(self, game_view):
        super().__init__()

        if not hasattr(self.window, "scaler"):
            self.window.scaler = ScreenScaler(1920, 1080)
            self.window.scaler.update(self.window.width, self.window.height)

        self.scaler = self.window.scaler
        self.game_view = game_view

        scale_btn = self.scaler.scale * 0.38

        # Trois boutons : reprendre, options, menu principal
        self.btn_play = arcade.Sprite("sprites/Play_button.png",   scale_btn)
        self.btn_options = arcade.Sprite("sprites/Option_button.png", scale_btn)
        self.btn_exit = arcade.Sprite("sprites/Exit_button.png",   scale_btn)

        self.boutons = arcade.SpriteList()
        self.boutons.extend([self.btn_play, self.btn_options, self.btn_exit])

        self.panneau = arcade.shape_list.ShapeElementList()
        self.texteP = arcade.Text("PAUSE", 0, 0, (220, 195, 130), 1, bold=True, anchor_x="center", anchor_y="center")

        self.repositionner()

    def repositionner(self):
        s = self.scaler

        self.btn_play.center_x = s.x(960); self.btn_play.center_y    = s.y(620); self.btn_play.scale    = s.scale * 0.38
        self.btn_options.center_x = s.x(960); self.btn_options.center_y = s.y(490); self.btn_options.scale = s.scale * 0.38
        self.btn_exit.center_x = s.x(960); self.btn_exit.center_y    = s.y(360); self.btn_exit.scale    = s.scale * 0.38

        self.panneau = arcade.shape_list.ShapeElementList()
        self.panneau.append(arcade.shape_list.create_rectangle_filled(s.x(960), s.y(520), s.size(700), s.size(820), (18, 14, 28, 210)))
        self.panneau.append(arcade.shape_list.create_rectangle_outline(s.x(960), s.y(520), s.size(700), s.size(820), (100, 80, 50), s.size(3)))

        self.texteP.x = s.x(960)
        self.texteP.y = s.y(870)
        self.texteP.font_size = s.size(70)

    def on_show_view(self):
        mgr = getattr(self.window, 'music_manager', None)
        if mgr:
            mgr.jouer('menu', volume=getattr(self.window, 'volume_musique', 1.0))
        # Fond sombre par-dessus le jeu
        self.window.background_color = (12, 10, 20)

    def on_resize(self, width, height): #Tjs inutile et encore pour la même raison ;)
        super().on_resize(width, height)
        self.scaler.update(width, height)
        self._repositionner()

    def on_draw(self):
        self.clear()
        self.panneau.draw()
        self.boutons.draw()
        self.texteP.draw()

    def on_mouse_press(self, _x, _y, _button, _modifiers):

        # Reprendre le jeu
        if abs(_x - self.btn_play.center_x) < self.scaler.size(160) and abs(_y - self.btn_play.center_y) < self.scaler.size(50):
            self.window.show_view(self.game_view)

        # Ouvrir les options
        elif abs(_x - self.btn_options.center_x) < self.scaler.size(185) and abs(_y - self.btn_options.center_y) < self.scaler.size(50):
            self.window.show_view(OptionView(vue_precedente=self))

        # Retour au menu principal
        elif abs(_x - self.btn_exit.center_x) < self.scaler.size(130) and abs(_y - self.btn_exit.center_y) < self.scaler.size(50):
            self.window.show_view(Start_menuView())

    def on_key_press(self, symbol, modifiers):
        #On ferme la view si on appuie sur échap
        if symbol == arcade.key.ESCAPE :
            self.window.show_view(self.game_view)
    
    def on_close(self):
        arcade.close_window()

class DeckView(arcade.View):

    def __init__(self, game_view, modifiable=True):
        super().__init__()

        self.scaler = game_view.scaler
        self.game_view = game_view
        self.modifiable = modifiable

        width, height = self.window.get_size()

        # Les 6 fonctions du joueur, chacune est une liste de lignes
        self.fonctions = []
        for _ in range(6):
            self.fonctions.append([""])
        self.slot_actif = 0

        # On charge les fichiers existants si disponibles
        for i in range(6):
            nom_fichier = f"f{i + 1}.txt"
            try:
                with open(nom_fichier, "r", encoding="utf-8") as fichier:
                    contenu = fichier.read().splitlines()
                    self.fonctions[i] = contenu if contenu else [""]
            except FileNotFoundError:
                self.fonctions[i] = [""]

        self.edit_w = width * 0.6
        self.edit_h = height * 0.8
        self.edit_x = width * 0.05
        self.edit_y = height * 0.1

        self.font_size = 12
        self.ligne_hauteur = 25
        self.marge = 15

        self.texte_depart_y = self.edit_y + self.edit_h - self.marge
        self.texte_depart_x = self.edit_x + self.marge

        self.max_lignes = int((self.edit_h - (self.marge * 2)) / self.ligne_hauteur)

        mesure_caract = arcade.Text("M", 0, 0, font_size=self.font_size, font_name="monospace")
        self.caract_width = mesure_caract.content_width
        if self.caract_width == 0:
            self.caract_width = self.font_size * 0.6

        self.max_caracteres_par_ligne = int((self.edit_w - (self.marge * 2)) / self.caract_width)
        self.curseur_ligne = 0
        self.curseur_caract = 0

        # Texte de retour d'erreurou de succès
        self.message_retour = ""
        self.message_couleur = arcade.color.WHITE

        # Positions des boutons F1-F6
        positions_f = [120, 215, 310, 405, 500, 595]

        # Objets Text fixes pour éviter les problèmes de performance
        self.texte_slot_actif = arcade.Text(f"Fonction {self.slot_actif + 1}", self.edit_x, self.edit_y + self.edit_h + self.scaler.size(10), arcade.color.BLACK, self.scaler.size(18), bold=True)
        self.texte_sauvegarder = arcade.Text("Sauvegarder", self.scaler.x(955), self.scaler.y(60), arcade.color.WHITE, self.scaler.size(11), anchor_x="center", anchor_y="center", bold=True)
        self.textes_boutons_f = []
        for i in range(6):
            texte = arcade.Text(f"F{i + 1}", self.scaler.x(positions_f[i]), self.scaler.y(60), arcade.color.WHITE, self.scaler.size(14), anchor_x="center", anchor_y="center", bold=True)
            self.textes_boutons_f.append(texte)
        self.texte_message = arcade.Text("", self.scaler.x(960), self.scaler.y(960), arcade.color.WHITE, self.scaler.size(16), anchor_x="center", anchor_y="center")
        self.texte_wiki = arcade.Text("Wiki", self.scaler.x(1080), self.scaler.y(60), arcade.color.WHITE, self.scaler.size(11), anchor_x="center", anchor_y="center", bold=True)
        # Texte d'aide discret comme dans WikiView
        self.texte_echap = arcade.Text("Échap pour fermer", self.scaler.x(1860), self.scaler.y(30), (100, 65, 20), self.scaler.size(13), anchor_x="right", anchor_y="center", italic=True)

        # Panneau dictionnaire à droite de l'éditeur
        self.dico_x = self.edit_x + self.edit_w + width * 0.02
        self.dico_y = self.edit_y
        self.dico_w = width * 0.28
        self.dico_h = self.edit_h

        # On charge les limites depuis autorisations.csv en appliquant les bonus des cartes
        limites = {}
        try:
            with open("autorisations.csv", "r", encoding="utf-8") as f:
                for ligne in f:
                    parties = ligne.split('|')
                    if len(parties) >= 2 and parties[0]:
                        try:
                            limites[parties[0]] = int(parties[1].strip())
                        except ValueError:
                            pass
        except FileNotFoundError:
            pass
        # On applique les bonus des cartes débloquées
        for token, bonus in game_view.cartes_debloquees.items():
            if token in limites:
                limites[token] += bonus

        def lim(token):
            n = limites.get(token)
            if n is None:
                return ""
            return f" x{n}"

        # Contenu du dictionnaire
        self.lignes_dico = [
            ("RÉFÉRENCE", True),
            ("", False),
            ("Déplacements :", True),
            (f"  go_up(){lim('go_up')}  go_down(){lim('go_down')}", False),
            (f"  go_left(){lim('go_left')}  go_right(){lim('go_right')}", False),
            ("", False),
            ("Combat :", True),
            (f"  slash(){lim('slash')}  shoot(){lim('shoot')}", False),
            (f"  push(){lim('push')}", False),
            ("", False),
            ("Orientation :", True),
            (f"  turn_left(){lim('turn_left')}  turn_right(){lim('turn_right')}", False),
            ("", False),
            ("Boucles :", True),
            (f"  for _ in range(n): {lim('for')}", False),
            (f"  while <cond>: {lim('while')}", False),
            (f"  break{lim('break')}", False),
            ("", False),
            ("Conditions :", True),
            (f"  if <cond>: {lim('if')}", False),
            (f"  elif <cond>: {lim('elif')}", False),
            (f"  else:{lim('else')}", False),
            ("", False),
            ("Contexte :", True),
            (f"  ennemi{lim('ennemi')}  piege{lim('piege')}", False),
            (f"  obstacle{lim('obstacle')}", False),
            ("", False),
            ("Touches :", True),
            (f"  right_key{lim('right_key')}  left_key{lim('left_key')}", False),
            (f"  up_key{lim('up_key')}  down_key{lim('down_key')}", False),
            ("", False),
            ("Entiers :", True),
            (f"  1{lim('1')} 2{lim('2')} 3{lim('3')} 4{lim('4')} 5{lim('5')}", False),
            (f"  6{lim('6')} 7{lim('7')} 8{lim('8')} 9{lim('9')}", False),
            ("", False),
            ("Opérateurs :", True),
            (f"  +{lim('+')} -{lim('-')} *{lim('*')} **{lim('**')} %{lim('%')} //{lim('//')}", False),
            (f"  =={lim('==')} !={lim('!=')} >{lim('>')} <{lim('<')} >={lim('>=')} <={lim('<=')}", False),
            (f"  ={lim('=')} (variable)", False),
        ]

    def lignes_actives(self):
        return self.fonctions[self.slot_actif]

    def on_show_view(self):
        mgr = getattr(self.window, 'music_manager', None)
        if mgr:
            mgr.jouer('menu', volume=getattr(self.window, 'volume_musique', 1.0))
        # Fond parchemin clair genre grimoire de films d'heroe fantasy
        self.window.background_color = (235, 218, 175)

    def on_resize(self, width, height): # Tjs inutile pour l'instant
        super().on_resize(width, height)
        self.scaler.update(width, height)

    def on_draw(self):
        self.clear()
        # Fond de l'éditeur aussi type grimoire
        arcade.draw_lbwh_rectangle_filled(self.edit_x, self.edit_y, self.edit_w, self.edit_h, (245, 230, 190))
        arcade.draw_lbwh_rectangle_outline(self.edit_x, self.edit_y, self.edit_w, self.edit_h, (100, 65, 20), self.scaler.size(2))
        # Affichage du code du joueur
        for i, texte in enumerate(self.fonctions[self.slot_actif]):
            y_pos = self.texte_depart_y - (i * self.ligne_hauteur)
            if y_pos < self.edit_y + self.marge:
                break

            arcade.draw_text(str(i + 1), self.texte_depart_x - self.scaler.size(12), y_pos, (180, 140, 80), self.font_size - 2, font_name="Courier New", anchor_x="right", anchor_y="top")
            arcade.draw_text(texte, self.texte_depart_x, y_pos, (40, 25, 10), self.font_size, font_name="Courier New", anchor_x="left", anchor_y="top")
            if i == self.curseur_ligne and self.modifiable:
                self.draw_cursor(y_pos)

        # Message si lecture seule + editeur grisé
        if not self.modifiable:
            arcade.draw_lbwh_rectangle_filled(self.edit_x, self.edit_y, self.edit_w, self.edit_h, (0, 0, 0, 80))
            arcade.draw_text("Edition disponible à la fin de l'étage", self.edit_x + self.edit_w / 2, self.edit_y + self.edit_h / 2,(80, 50, 20), self.scaler.size(14), anchor_x="center", anchor_y="center", italic=True)

        # Panneau dictionnaire à droite
        arcade.draw_lbwh_rectangle_filled(self.dico_x, self.dico_y, self.dico_w, self.dico_h, (238, 222, 178))
        arcade.draw_lbwh_rectangle_outline(self.dico_x, self.dico_y, self.dico_w, self.dico_h, (100, 65, 20), self.scaler.size(2))

        dico_texte_x = self.dico_x + self.marge
        dico_texte_y = self.dico_y + self.dico_h - self.marge

        for texte_ligne, est_titre in self.lignes_dico:
            if dico_texte_y < self.dico_y + self.marge:
                break
            if est_titre:
                couleur = (100, 55, 10)
                taille = self.scaler.size(11)
            else:
                couleur = (60, 40, 15)
                taille = self.scaler.size(10)
            arcade.draw_text(texte_ligne, dico_texte_x, dico_texte_y, couleur, taille, font_name="Courier New", anchor_x="left", anchor_y="top")
            dico_texte_y -= 18

        # Boutons F1 à F6
        positions_boutons_f = [120, 215, 310, 405, 500, 595]

        for index, pos_x in enumerate(positions_boutons_f):
            if index == self.slot_actif:
                couleur_bouton = (160, 110, 30)   # or actif
            else:
                couleur_bouton = (120, 80, 35)     # marron inactif

            arcade.draw_lbwh_rectangle_filled(self.scaler.x(pos_x - 45), self.scaler.y(40), self.scaler.x(90), self.scaler.y(40), couleur_bouton)
            arcade.draw_lbwh_rectangle_outline(self.scaler.x(pos_x - 45), self.scaler.y(40), self.scaler.x(90), self.scaler.y(40), (70, 40, 10), self.scaler.size(1))
            self.textes_boutons_f[index].draw()

        # Bouton Save
        couleur_save = (50, 100, 50) if self.modifiable else (100, 85, 70)
        arcade.draw_lbwh_rectangle_filled(self.scaler.x(910), self.scaler.y(40), self.scaler.x(90), self.scaler.y(40), couleur_save)
        arcade.draw_lbwh_rectangle_outline(self.scaler.x(910), self.scaler.y(40), self.scaler.x(90), self.scaler.y(40), (70, 40, 10), self.scaler.size(1))
        self.texte_sauvegarder.draw()

        # Bouton Wiki
        arcade.draw_lbwh_rectangle_filled(self.scaler.x(1035), self.scaler.y(40), self.scaler.x(90), self.scaler.y(40), (70, 50, 110))
        arcade.draw_lbwh_rectangle_outline(self.scaler.x(1035), self.scaler.y(40), self.scaler.x(90), self.scaler.y(40), (70, 40, 10), self.scaler.size(1))
        self.texte_wiki.draw()

        # Texte d'aide Échap en bas à droite
        self.texte_echap.draw()

        # Nom du slot actif au dessus de l'éditeur
        self.texte_slot_actif.value = f"Fonction {self.slot_actif + 1}"
        self.texte_slot_actif.color = (60, 40, 15)
        self.texte_slot_actif.draw()

        # Message de retour
        if self.message_retour:
            self.texte_message.text = self.message_retour
            self.texte_message.color = self.message_couleur
            self.texte_message.draw()

    def draw_cursor(self, y_position):

        text_avant = self.fonctions[self.slot_actif][self.curseur_ligne][:self.curseur_caract]
        mesure = arcade.Text(text_avant, 0, 0, font_size=self.font_size, font_name="Courier New")
        x_position = self.texte_depart_x + mesure.content_width
        arcade.draw_line(x_position, y_position, x_position, y_position - self.ligne_hauteur, arcade.color.WHITE, 2)

    def verifier_largeur(self, texte_test):

        mesure = arcade.Text(texte_test, 0, 0, font_size=self.font_size, font_name="Courier New")
        return mesure.content_width < (self.edit_w - (self.marge * 2))

    def changer_slot(self, index):
        # Sauvegarde la position du curseur avant de changer de slot
        self.slot_actif = index
        self.curseur_ligne = min(self.curseur_ligne, len(self.fonctions[self.slot_actif]) - 1)
        self.curseur_caract = min(self.curseur_caract, len(self.fonctions[self.slot_actif][self.curseur_ligne]))
        self.message_retour = ""

    def on_key_press(self, symbol, modifiers):

        if symbol == arcade.key.ESCAPE:
            self.window.show_view(self.game_view)
            return

        # Navigation curseur toujours autorisée même en lecture seule
        if symbol == arcade.key.UP:
            self.curseur_ligne = max(0, self.curseur_ligne - 1)
            self.curseur_caract = min(self.curseur_caract, len(self.fonctions[self.slot_actif][self.curseur_ligne]))

        elif symbol == arcade.key.DOWN:
            self.curseur_ligne = min(len(self.fonctions[self.slot_actif]) - 1, self.curseur_ligne + 1)
            self.curseur_caract = min(self.curseur_caract, len(self.fonctions[self.slot_actif][self.curseur_ligne]))

        elif symbol == arcade.key.LEFT:
            self.curseur_caract = max(0, self.curseur_caract - 1)

        elif symbol == arcade.key.RIGHT:
            self.curseur_caract = min(len(self.fonctions[self.slot_actif][self.curseur_ligne]), self.curseur_caract + 1)

        # Les touches d'édition sont bloquées si le deck n'est pas modifiable
        if not self.modifiable:
            return

        if symbol == arcade.key.ENTER:
            if len(self.fonctions[self.slot_actif]) >= self.max_lignes:
                return

            line_complete = self.fonctions[self.slot_actif][self.curseur_ligne]
            debut_ligne = line_complete[:self.curseur_caract]
            fin_ligne = line_complete[self.curseur_caract:]

            indentation_actuelle = len(debut_ligne) - len(debut_ligne.lstrip(' '))

            if debut_ligne.rstrip(' ').endswith(':'):
                nouvelle_indentation = min(indentation_actuelle + 4, self.max_caracteres_par_ligne - 1)
            else:
                nouvelle_indentation = indentation_actuelle

            self.fonctions[self.slot_actif][self.curseur_ligne] = debut_ligne
            espaces = " " * nouvelle_indentation
            self.fonctions[self.slot_actif].insert(self.curseur_ligne + 1, espaces + fin_ligne)
            self.curseur_ligne += 1
            self.curseur_caract = nouvelle_indentation

        elif symbol == arcade.key.BACKSPACE:
            if self.curseur_caract > 0:
                line = self.fonctions[self.slot_actif][self.curseur_ligne]
                self.fonctions[self.slot_actif][self.curseur_ligne] = line[:self.curseur_caract - 1] + line[self.curseur_caract:]
                self.curseur_caract -= 1
            elif self.curseur_ligne > 0:
                self.curseur_caract = len(self.fonctions[self.slot_actif][self.curseur_ligne - 1])
                self.fonctions[self.slot_actif][self.curseur_ligne - 1] += self.fonctions[self.slot_actif].pop(self.curseur_ligne)
                self.curseur_ligne -= 1

        elif symbol == arcade.key.TAB:
            line = self.fonctions[self.slot_actif][self.curseur_ligne]
            if len(line) + 4 <= self.max_caracteres_par_ligne:
                self.fonctions[self.slot_actif][self.curseur_ligne] = line[:self.curseur_caract] + "    " + line[self.curseur_caract:]
                self.curseur_caract += 4

    def on_text(self, text):

        if not self.modifiable:
            return

        if text in ('\r', '\n', '\t') or not text.isprintable():
            return

        line = self.fonctions[self.slot_actif][self.curseur_ligne]
        nouveau_texte = line[:self.curseur_caract] + text + line[self.curseur_caract:]

        if self.verifier_largeur(nouveau_texte):
            self.fonctions[self.slot_actif][self.curseur_ligne] = nouveau_texte
            self.curseur_caract += len(text)

    def on_mouse_press(self, x, y, button, modifiers):

        # Boutons F1 à F6
        positions_boutons_f = [120, 215, 310, 405, 500, 595]

        for index, pos_x in enumerate(positions_boutons_f):
            if self.scaler.x(pos_x - 45) < x < self.scaler.x(pos_x + 45) and self.scaler.y(40) < y < self.scaler.y(80):
                self.changer_slot(index)
                return

        # Bouton Save (bloqué si pas modifiable) donc en gris
        if self.scaler.x(910) < x < self.scaler.x(1000) and self.scaler.y(40) < y < self.scaler.y(80):
            if self.modifiable:
                self.verif_et_sauvegarder()

        # Bouton Wiki
        if self.scaler.x(1035) < x < self.scaler.x(1125) and self.scaler.y(40) < y < self.scaler.y(80):
            wiki = WikiView(self)
            self.window.show_view(wiki)

    def verif_et_sauvegarder(self):

        verificateur = Fonctions(self.fonctions[self.slot_actif], bonus=self.game_view.cartes_debloquees)
        code_est_bon = verificateur.verif()

        if code_est_bon:
            nom_fichier = f"f{self.slot_actif + 1}.txt"
            self.sauvegarder_code_dans_txt(nom_fichier)
            self.message_retour = f"Fonction {self.slot_actif + 1} sauvegardée !"
            self.message_couleur = arcade.color.GREEN
        else:
            self.message_retour = "Erreurs dans le code : " + " | ".join(verificateur.erreurs[:2])
            self.message_couleur = arcade.color.RED

    def sauvegarder_code_dans_txt(self, nom_fichier):

        try:
            contenu = "\n".join(self.fonctions[self.slot_actif])
            with open(nom_fichier, "w", encoding="utf-8") as fichier:
                fichier.write(contenu)
            print(f"Code enregistré dans {nom_fichier}")
        except Exception as erreur:
            print(f"Erreur lors de la sauvegarde : {erreur}")

class WikiView(arcade.View):

    def __init__(self, deck_view):
        super().__init__()

        self.scaler = deck_view.scaler
        self.deck_view = deck_view

        # Toutes les entrées du wiki : titre, texte_description, exemple
        self.articles = [
            {"titre": "go_up() / go_down() / go_left() / go_right()", "categorie": "Déplacement",
            "desc": ["Déplace le personnage d'une case dans la direction indiquée.", "Le personnage ne peut pas traverser les murs (obstacles noirs)", "ni marcher sur les ennemis. Les pièges colorés infligent 10 dégâts."],
            "exemple": ["go_up()   # monte d'une case", "go_right()", "go_right()"]},
            
            {"titre": "turn_left() / turn_right()", "categorie": "Orientation",
            "desc": ["Pivote le personnage d'un quart de tour sans le déplacer.", "La direction détermine quelle case est dans la 'range' (case devant soi),", "ce qui affecte slash(), shoot() et les conditions ennemi/piege/obstacle."],
            "exemple": ["turn_right()  # pivote à droite","slash()       # frappe dans la nouvelle direction"]},
            
            {"titre": "slash()", "categorie": "Combat",
            "desc": ["Frappe l'ennemi qui se trouve dans la case juste devant le personnage.", "Ne touche que la case directement en face (la range).", "Inflige les dégâts du personnage à la cible."],
            "exemple": ["go_up()   # approche l'ennemi", "slash()   # frappe l'ennemi devant soi"]},
            
            {"titre": "shoot()", "categorie": "Combat",
            "desc": ["Tire en ligne droite dans la direction du personnage.", "Touche le premier ennemi sur la trajectoire.", "Bloqué par les murs (obstacles) situés avant la cible."],
            "exemple": ["shoot()  # tire vers la droite si on regarde à droite"]},
            
            {"titre": "push()", "categorie": "Combat",
            "desc": ["Frappe l'ennemi dans la range ET le repousse d'une case en arrière.", "Si la case derrière l'ennemi est bloquée, il ne recule pas mais subit quand même les dégâts."],
            "exemple": ["push()  # frappe et repousse l'ennemi devant soi"]},
            
            {"titre": "for k in range(n):", "categorie": "Boucle",
            "desc": ["Répète le bloc de code indenté n fois.", "k est une variable qui prend les valeurs 0, 1, 2... jusqu'à n-1.", "On peut utiliser k dans les calculs à l'intérieur de la boucle.", "IMPORTANT : indenter le bloc avec 4 espaces ou Tab."],
            "exemple": ["for k in range(3):","    go_right()  # répété 3 fois"]},

            {"titre": "while <condition>:", "categorie": "Boucle",
            "desc": ["Répète le bloc TANT QUE la condition est vraie.", "La condition est réévaluée à chaque itération, en temps réel.", "Utiliser break pour sortir de la boucle avant la fin.", "ATTENTION : une boucle infinie (while True:) est stoppée", "automatiquement après la limite d'actions (30 par défaut).", "IMPORTANT : indenter le bloc avec 4 espaces ou Tab."],
            "exemple": ["while ennemi:", "    slash()", "while obstacle:", "    go_up()"]},
            
            {"titre": "if / elif / else", "categorie": "Condition",
            "desc": ["Exécute un bloc seulement si la condition est vraie.", "elif = sinon si (autre condition).", "else = sinon (toujours exécuté si rien d'autre n'a marché).", "IMPORTANT : indenter le bloc avec 4 espaces ou Tab."],
            "exemple": ["if ennemi:", "    slash()", "elif piege:", "    go_up()", "else:", "    go_right()"]},
            
            {"titre": "ennemi / piege / obstacle", "categorie": "Condition contextuelle",
            "desc": ["Conditions qui détectent ce qu'il y a dans la range du personnage.", "ennemi : vrai s'il y a un ennemi juste devant", "piege : vrai s'il y a un piège juste devant", "obstacle : vrai s'il y a un mur juste devant", "Utiliser uniquement dans un if / elif."],
            "exemple": ["if ennemi:", "    slash()"]},
            
            {"titre": "right_key / left_key / up_key / down_key", "categorie": "Interaction joueur",
            "desc": ["Attend que le joueur appuie sur une touche directionnelle.", "Le script se met en pause jusqu'à ce que la touche soit pressée.", "Si la bonne touche est appuyée, le bloc s'exécute.", "Attention : bloque l'exécution du script jusqu'à une action."],
            "exemple": ["if right_key:","    go_right()", "elif left_key:", "    go_left()"]},
            
            {"titre": "Variables a-z et opérateurs", "categorie": "Calcul",
            "desc": ["On peut utiliser les lettres a à z comme variables.","Affecter avec = :   a = 3", "Opérateurs : +  -  *  **  //  /  %", "  **  = puissance (2**3 = 8)", "  //  = division entière (7//2 = 3)", "  %   = modulo/reste (7%3 = 1)", "Comparaisons : == != > < >= <="],
            "exemple": ["a = 2", "for k in range(a):", "    go_right()", "if a == 2:", "    slash()"]}]

        self.article_actif = 0
        self.scroll_offset = 0

        # Zones de l'interface
        width, height = self.window.get_size()
        self.menu_x = width * 0.02
        self.menu_y = height * 0.08
        self.menu_w = width * 0.25
        self.menu_h = height * 0.85

        self.contenu_x = self.menu_x + self.menu_w + width * 0.02
        self.contenu_y = height * 0.08
        self.contenu_w = width * 0.68
        self.contenu_h = height * 0.85

        self.ligne_menu_h = 40
        self.font_size_menu = 11
        self.font_size_contenu = 12
        self.font_size_titre = 16
        self.marge = 15

        self.texte_titre_wiki = arcade.Text("Wiki : Référence des commandes", width / 2, height * 0.97, (60, 35, 10), self.scaler.size(22), anchor_x="center", anchor_y="center", bold=True)
        self.texte_retour = arcade.Text("Retour (Échap)", self.scaler.x(60), self.scaler.y(30), (100, 65, 20), self.scaler.size(13), anchor_x="left", anchor_y="center")

    def on_show_view(self):
        mgr = getattr(self.window, 'music_manager', None)
        if mgr:
            mgr.jouer('menu', volume=getattr(self.window, 'volume_musique', 1.0))
        # Même couleur clair que DeckView
        self.window.background_color = (235, 218, 175)

    def on_resize(self, width, height): #Tjs autant inutile
        super().on_resize(width, height)
        self.scaler.update(width, height)

    def on_draw(self):
        self.clear()

        self.texte_titre_wiki.draw()
        self.texte_retour.draw()

        # Panneau gauche avec une couleur plus foncée
        arcade.draw_lbwh_rectangle_filled(self.menu_x, self.menu_y, self.menu_w, self.menu_h, (230, 212, 165))
        arcade.draw_lbwh_rectangle_outline(self.menu_x, self.menu_y, self.menu_w, self.menu_h, (100, 65, 20), self.scaler.size(2))

        for i, article in enumerate(self.articles):
            y_item = self.menu_y + self.menu_h - self.marge - i * self.ligne_menu_h
            if y_item < self.menu_y:
                break

            # Surbrillance de l'article actif
            if i == self.article_actif:
                arcade.draw_lbwh_rectangle_filled(self.menu_x, y_item - self.ligne_menu_h + 8, self.menu_w, self.ligne_menu_h, (200, 175, 110))

            # Pastille de couleur par catégorie. Combat en rouge par exemple
            couleur_cat = self.couleur_categorie(article["categorie"])
            arcade.draw_lbwh_rectangle_filled(self.menu_x + 6, y_item - self.ligne_menu_h + 12, 6, self.ligne_menu_h - 8, couleur_cat)

            arcade.draw_text(article["categorie"], self.menu_x + 20, y_item - 2, (120, 80, 30), self.font_size_menu - 1, anchor_x="left", anchor_y="top", italic=True)
            arcade.draw_text(article["titre"][:40] + ("…" if len(article["titre"]) > 40 else ""), self.menu_x + 20, y_item - 14, (40, 25, 10), self.font_size_menu, anchor_x="left", anchor_y="top", font_name="Courier New")

        # Panneau droit avec une couleur clair
        arcade.draw_lbwh_rectangle_filled(self.contenu_x, self.contenu_y, self.contenu_w, self.contenu_h, (245, 230, 190))
        arcade.draw_lbwh_rectangle_outline(self.contenu_x, self.contenu_y, self.contenu_w, self.contenu_h, (100, 65, 20), self.scaler.size(2))

        article = self.articles[self.article_actif]
        y_texte = self.contenu_y + self.contenu_h - self.marge - self.scroll_offset

        # Catégorie
        arcade.draw_text(article["categorie"].upper(), self.contenu_x + self.marge, y_texte, self.couleur_categorie(article["categorie"]), self.scaler.size(11), anchor_x="left", anchor_y="top", bold=True)
        y_texte -= 20

        # Titre
        arcade.draw_text(article["titre"], self.contenu_x + self.marge, y_texte, (60, 35, 10), self.scaler.size(self.font_size_titre), anchor_x="left", anchor_y="top", bold=True, font_name="Courier New")
        y_texte -= 35

        # Séparateur marron
        arcade.draw_line(self.contenu_x + self.marge, y_texte, self.contenu_x + self.contenu_w - self.marge, y_texte, (130, 90, 35), 1)
        y_texte -= 20

        # Description
        for ligne_desc in article["desc"]:
            if y_texte < self.contenu_y:
                break
            arcade.draw_text(ligne_desc, self.contenu_x + self.marge, y_texte, (55, 35, 12), self.scaler.size(self.font_size_contenu), anchor_x="left", anchor_y="top")
            y_texte -= 22

        y_texte -= 15

        # Titre exemple
        arcade.draw_text("Exemple :", self.contenu_x + self.marge, y_texte, (100, 65, 15), self.scaler.size(12), anchor_x="left", anchor_y="top", bold=True)
        y_texte -= 22

        # Bloc de code  avec un fond légèrement plus sombre
        nb_lignes_ex = len(article["exemple"])
        arcade.draw_lbwh_rectangle_filled(self.contenu_x + self.marge, y_texte - nb_lignes_ex * 22, self.contenu_w - self.marge * 2, nb_lignes_ex * 22 + 10, (215, 198, 155))
        arcade.draw_lbwh_rectangle_outline(self.contenu_x + self.marge, y_texte - nb_lignes_ex * 22, self.contenu_w - self.marge * 2, nb_lignes_ex * 22 + 10, (130, 90, 35), self.scaler.size(1))
        for ligne_code in article["exemple"]:
            if y_texte < self.contenu_y:
                break
            arcade.draw_text(ligne_code, self.contenu_x + self.marge + 10, y_texte, (20, 80, 40), self.scaler.size(self.font_size_contenu), anchor_x="left", anchor_y="top", font_name="Courier New")
            y_texte -= 22

    def couleur_categorie(self, categorie): #Permet de donner la couleur en fonction de la catégorie du code présenté dans le wiki
        couleurs = {"Déplacement":(100, 180, 100), "Orientation":(180, 140, 60), "Combat":(200, 80, 80), "Boucle":(80, 130, 200), "Condition":(160, 80, 200), "Condition contextuelle":(200, 120, 200), "Interaction joueur":(80, 200, 200), "Calcul":(200, 160, 60)}
        return couleurs.get(categorie, arcade.color.WHITE)

    def on_key_press(self, key, modifiers): #Permet de retourner à la vue du deck
        if key == arcade.key.ESCAPE:
            self.window.show_view(self.deck_view)

        elif key == arcade.key.UP:
            self.scroll_offset = max(0, self.scroll_offset - 20)

        elif key == arcade.key.DOWN:
            self.scroll_offset += 20

    def on_mouse_press(self, x, y, button, modifiers):
        # Clic sur une des fonctions et méthodes dans le menu gauche
        for i in range(len(self.articles)):
            y_item = self.menu_y + self.menu_h - self.marge - i * self.ligne_menu_h
            if self.menu_x < x < self.menu_x + self.menu_w and y_item - self.ligne_menu_h < y < y_item:
                self.article_actif = i
                self.scroll_offset = 0
                return

    def on_close(self):
        arcade.close_window()

class ChoixCarteView(arcade.View):

    def __init__(self, game_view):
        super().__init__()

        import random

        self.scaler = game_view.scaler
        self.game_view = game_view

        # Liste de toutes les cartes disponibles dans le jeu avec leur rareté
        toutes_les_cartes = [
            ("go_up", "Haut +", "go_up() supplémentaire", 0),
            ("go_down", "Bas +", "go_down() supplémentaire", 0),
            ("go_left", "Gauche +","go_left() supplémentaire", 0),
            ("go_right", "Droite +", "go_right() supplémentaire", 0),
            ("slash", "Slash +", "slash() supplémentaire", 1),
            ("shoot", "Shoot +", "shoot() supplémentaire", 1),
            ("push", "Push +", "push() supplémentaire", 2),
            ("for", "Boucle +", "for...range() en plus", 1),
            ("while", "Boucle while", "while débloqué", 2),
            ("break", "Interruption", "break débloqué", 2),
            ("if", "+2 Conditions", "deux if/elif de plus", 1),
            ("elif", "+2 Sinon si", "deux elif de plus", 1),
            ("else", "+2 Sinon", "deux else de plus", 1),
            ("+", "Addition +", "deux + de plus", 0),
            ("-", "Soustraction +", "un - de plus", 0),
            ("*", "Multi +", "un * de plus", 1),
            ("**", "Puissance", "un ** débloqué", 3),
            ("%", "Modulo +", "un % de plus", 1),
            ("ennemi", "Détection ennemi","trois ennemi de plus", 2),
            ("piege", "Sens piège", "trois piege de plus", 2),
            ("obstacle", "Sens obstacle", "trois obstacle de plus", 1),
            ("right_key", "Réflexe droite", "right_key débloqué", 2),
            ("left_key", "Réflexe gauche", "left_key débloqué", 2),
            ("up_key", "Réflexe haut", "up_key débloqué", 2),
            ("=", "Variable +", "deux = de plus", 0),
            ("turn_left", "Pivot gauche +", "turn_left() de plus", 0),
            ("turn_right", "Pivot droite +", "turn_right() de plus", 0),
            ("1", "+1 supplémentaire", "un 1 de plus", 0),
            ("2", "+2 supplémentaire", "un 2 de plus", 0),
            ("3", "+3 supplémentaire", "un 3 de plus", 0),
            ("4", "+4 supplémentaire", "un 4 de plus", 0),
            ("5", "+5 supplémentaire", "un 5 de plus", 0),
            ("6", "+6 supplémentaire", "un 6 de plus", 1),
            ("7", "+7 supplémentaire", "un 7 de plus", 1),
            ("8", "+8 supplémentaire", "un 8 de plus", 1),
            ("9", "+9 supplémentaire", "un 9 de plus", 1)]

        # Bonus appliqué par chaque carte selon la rareté
        self.bonus_par_rarete = {0: 1, 1: 2, 2: 3, 3: 5}

        # Couleurs de fond par rareté
        self.couleurs_rarete = {0: (80, 80, 80), 1: (20, 100, 40), 2: (30, 50, 140), 3: (130, 100, 10)}

        self.noms_rarete = {0: "Normal", 1: "Peu commun", 2: "Épique", 3: "Légendaire"}
        # On tire 3 cartes aléatoires en tenant compte de la rareté et de l'étage actuel. Plus l'étage est élevé, plus les cartes rares ont de chances d'apparaître
        etage = game_view.etage

        # Probabilités de chaque rareté selon l'étage
        proba_normal = max(45, 80 - etage * 1.17)
        proba_peu_commun = min(35, 18 + etage * 0.57)
        proba_epic = min(15, 2 + etage * 0.43)
        proba_legendaire = min(5, 0 + etage * 0.17)

        # On sépare les cartes par rareté
        cartes_par_rarete = {0: [], 1: [], 2: [], 3: []}
        for carte in toutes_les_cartes:
            cartes_par_rarete[carte[3]].append(carte)

        # Tirage de 3 cartes 
        poids = {0: proba_normal, 1: proba_peu_commun, 2: proba_epic, 3: proba_legendaire}
        cartes_restantes = toutes_les_cartes[:]
        self.cartes_proposees = []

        for k in range(3):
            if not cartes_restantes:
                break

            # On construit la liste avec les cartes encore disponibles
            liste_ponderee = []
            for carte in cartes_restantes:
                liste_ponderee.append((carte, poids[carte[3]]))

            # Tirage : on cumule les poids puis on tire un nombre au hasard
            total_poids = sum(p for k, p in liste_ponderee)
            seuil = random.uniform(0, total_poids)
            cumul = 0
            carte_tiree = liste_ponderee[-1][0]
            for carte, p in liste_ponderee:
                cumul += p
                if cumul >= seuil:
                    carte_tiree = carte
                    break

            self.cartes_proposees.append(carte_tiree)
            cartes_restantes.remove(carte_tiree)

        # Positions des 3 cartes
        self.positions_cartes_x = [420, 960, 1500]
        self.carte_centre_y = 500
        self.carte_w = 360
        self.carte_h = 420

        #Texte présent sur le menu de choix de carte
        self.texte_titre = arcade.Text("Choisissez une carte", self.scaler.x(960), self.scaler.y(890), (220, 195, 130), self.scaler.size(45), anchor_x="center", anchor_y="center", bold=True)
        self.texte_etage = arcade.Text(f"Étage {game_view.etage} terminé !", self.scaler.x(960), self.scaler.y(810), (200, 160, 50), self.scaler.size(28), anchor_x="center", anchor_y="center")
        self.texte_passer = arcade.Text("Passer", self.scaler.x(960), self.scaler.y(195), (170, 148, 100), self.scaler.size(22), anchor_x="center", anchor_y="center")

    def on_show_view(self):
        mgr = getattr(self.window, 'music_manager', None)
        if mgr:
            mgr.jouer('menu', volume=getattr(self.window, 'volume_musique', 1.0))
        # Même univers de couleurs que DeckView et WikiView mais en plus sombre
        self.window.background_color = (20, 13, 6)

    def on_resize(self, width, height): # ...
        super().on_resize(width, height)
        self.scaler.update(width, height)

    def on_draw(self):
        self.clear()
        self.texte_titre.draw()
        self.texte_etage.draw()

        # Couleurs de rareté
        couleurs_cartes = {0: (38, 28, 18), 1: (20, 38, 20), 2: (18, 25, 50), 3: (45, 32, 5)}
        # Couleur de la bordure selon la rareté
        bordures_cartes = {0: (100, 80, 50), 1: (60, 130, 60), 2: (60, 90, 180), 3: (200, 155, 30)}

        # On dessine les 3 cartes
        for index, (token, nom, description, rarete) in enumerate(self.cartes_proposees):

            cx = self.scaler.x(self.positions_cartes_x[index])
            cy = self.scaler.y(self.carte_centre_y)
            cw = self.scaler.size(self.carte_w)
            ch = self.scaler.size(self.carte_h)

            # Fond de la carte
            arcade.draw_lbwh_rectangle_filled(cx - cw // 2, cy - ch // 2, cw, ch, couleurs_cartes[rarete])
            # Double bordure
            arcade.draw_lbwh_rectangle_outline(cx - cw // 2, cy - ch // 2, cw, ch, bordures_cartes[rarete], self.scaler.size(3))
            arcade.draw_lbwh_rectangle_outline(cx - cw // 2 + self.scaler.size(5), cy - ch // 2 + self.scaler.size(5), cw - self.scaler.size(10), ch - self.scaler.size(10), bordures_cartes[rarete], self.scaler.size(1))

            # Rareté en haut de la carte
            arcade.draw_text(self.noms_rarete[rarete], cx, cy + ch // 2 - self.scaler.size(25), bordures_cartes[rarete], self.scaler.size(13), anchor_x="center", anchor_y="center", italic=True)
            # Nom de la carte
            arcade.draw_text(nom, cx, cy + self.scaler.size(30), (220, 195, 130), self.scaler.size(20), anchor_x="center", anchor_y="center", bold=True)

            arcade.draw_text(f"[ {token} ]", cx, cy, (140, 200, 160), self.scaler.size(15), anchor_x="center", anchor_y="center", font_name="Courier New")
            # Description
            arcade.draw_text(description, cx, cy - self.scaler.size(40), (170, 148, 100), self.scaler.size(11), anchor_x="center", anchor_y="center")
            # Bonus affiché
            bonus_val = self.bonus_par_rarete[rarete]
            arcade.draw_text(f"+{bonus_val} utilisation{'s' if bonus_val > 1 else ''}", cx, cy - self.scaler.size(80), (200, 160, 40), self.scaler.size(12), anchor_x="center", anchor_y="center")

        # Bouton passer
        arcade.draw_lbwh_rectangle_filled(self.scaler.x(860), self.scaler.y(170), self.scaler.size(200), self.scaler.size(50), (38, 28, 18))
        arcade.draw_lbwh_rectangle_outline(self.scaler.x(860), self.scaler.y(170), self.scaler.size(200), self.scaler.size(50), (100, 75, 35), self.scaler.size(2))
        self.texte_passer.draw()

    def choisir_carte(self, index):
        # On applique le bonus de la carte choisie
        token, nom, description, rarete = self.cartes_proposees[index]
        bonus_val = self.bonus_par_rarete[rarete]

        if token in self.game_view.cartes_debloquees:
            self.game_view.cartes_debloquees[token] += bonus_val
        else:
            self.game_view.cartes_debloquees[token] = bonus_val

        print(f"Carte choisie : {nom} (+{bonus_val} {token})")

        # Après le choix, on ouvre le DeckView en mode modifiable
        self.game_view.fonctions_modifiables = True
        deck_view = DeckView(self.game_view, modifiable=True)
        self.window.show_view(deck_view)

    def on_mouse_press(self, x, y, button, modifiers):

        # Clic sur une des 3 cartes
        for index in range(3):
            cx = self.scaler.x(self.positions_cartes_x[index])
            cy = self.scaler.y(self.carte_centre_y)
            cw = self.scaler.size(self.carte_w)
            ch = self.scaler.size(self.carte_h)

            if cx - cw // 2 < x < cx + cw // 2 and cy - ch // 2 < y < cy + ch // 2:
                self.choisir_carte(index)
                return

        # Bouton passer : aller directement au DeckView sans carte. Juste pour les gens qui veulent essayer de se la péter en réussissant le jeu sans bonus
        if self.scaler.x(860) < x < self.scaler.x(1060) and self.scaler.y(170) < y < self.scaler.y(220):
            self.game_view.fonctions_modifiables = True
            deck_view = DeckView(self.game_view, modifiable=True)
            self.window.show_view(deck_view)

    def on_close(self):
        arcade.close_window()

class GameOver(arcade.View):
    def __init__(self):
        super().__init__()

        if not hasattr(self.window, "scaler"):
            self.window.scaler = ScreenScaler(1920, 1080)
            self.window.scaler.update(self.window.width, self.window.height)

        self.scaler = self.window.scaler

        scale_btn = self.scaler.scale * 0.38

        # Boutons : Exit pour quitter, Play pour retourner au menu
        self.btn_exit = arcade.Sprite("sprites/Exit_button.png", scale_btn)
        self.btn_play = arcade.Sprite("sprites/Play_button.png", scale_btn)
        self.btn_exit.center_x = self.scaler.x(960)
        self.btn_exit.center_y = self.scaler.y(380)
        self.btn_play.center_x = self.scaler.x(960)
        self.btn_play.center_y = self.scaler.y(530)
        self.boutons = arcade.SpriteList()
        self.boutons.extend([self.btn_exit, self.btn_play])

        # Fond rouge sombre
        self.fond = arcade.shape_list.ShapeElementList()
        # Lueur rouge centrale
        self.fond.append(arcade.shape_list.create_ellipse_filled(self.scaler.x(960), self.scaler.y(540), self.scaler.size(700), self.scaler.size(400), (60, 5, 5, 180)))
        # Ligne horizontale
        self.fond.append(arcade.shape_list.create_rectangle_filled(self.scaler.x(960), self.scaler.y(700),self.scaler.x(1920), self.scaler.size(3), (120, 10, 10)))
        self.fond.append(arcade.shape_list.create_rectangle_filled(self.scaler.x(960), self.scaler.y(698), self.scaler.x(1920), self.scaler.size(1), (80, 5, 5)))

        # Texte GAME OVER
        self.texteP = arcade.Text("GAME OVER", self.scaler.x(960), self.scaler.y(800), (200, 20, 20), self.scaler.size(80), bold=True, anchor_x="center", anchor_y="center")
        self.texte_sous = arcade.Text("Tu as péri dans les profondeurs...",self.scaler.x(960), self.scaler.y(718), (130, 40, 40), self.scaler.size(18), italic=True, anchor_x="center", anchor_y="center")

    def on_show_view(self):
        mgr = getattr(self.window, 'music_manager', None)
        if mgr:
            mgr.jouer('game_over', volume=getattr(self.window, 'volume_musique', 1.0))
        # Fond très sombre
        self.window.background_color = (12, 3, 3)

    def on_resize(self, width, height): #J'en peux plus de commenter cette partie car elle est temporairement tjs autant inutile qu'avant, voir définitivement. Ce n'est pas encore décidé
        super().on_resize(width, height)
        self.scaler.update(width, height)

    def on_draw(self):
        self.clear()
        self.fond.draw()
        self.boutons.draw()
        self.texteP.draw()
        self.texte_sous.draw()

    def on_mouse_press(self, _x, _y, _button, _modifiers):

        # Retour au menu principal
        if abs(_x - self.btn_play.center_x) < self.scaler.size(160) and abs(_y - self.btn_play.center_y) < self.scaler.size(50):
            self.reset_partie()
            menu_view = Start_menuView()
            self.window.show_view(menu_view)
        # Quitter
        elif abs(_x - self.btn_exit.center_x) < self.scaler.size(130) and abs(_y - self.btn_exit.center_y) < self.scaler.size(50):
            arcade.close_window()

    def reset_partie(self):
        # Supprime la sauvegarde et vide les fonctions f1-f6
        import os
        try:
            os.remove("sauvegarde.json")
        except FileNotFoundError:
            pass
        for i in range(1, 7):
            try:
                with open(f"f{i}.txt", "w", encoding="utf-8") as f:
                    f.write("")
            except Exception:
                pass

    def on_close(self):
        arcade.close_window()

class VictoireView(arcade.View):

    def __init__(self):
        super().__init__()

        if not hasattr(self.window, "scaler"):
            self.window.scaler = ScreenScaler(1920, 1080)
            self.window.scaler.update(self.window.width, self.window.height)

        self.scaler = self.window.scaler

        scale_btn = self.scaler.scale * 0.38

        # Boutons : Exit pour quitter, Play pour retourner au menu
        self.btn_exit = arcade.Sprite("sprites/Exit_button.png", scale_btn)
        self.btn_play = arcade.Sprite("sprites/Play_button.png", scale_btn)
        self.btn_exit.center_x = self.scaler.x(960)
        self.btn_exit.center_y = self.scaler.y(340)
        self.btn_play.center_x = self.scaler.x(960)
        self.btn_play.center_y = self.scaler.y(490)
        self.boutons = arcade.SpriteList()
        self.boutons.extend([self.btn_exit, self.btn_play])

        # Fond doré
        self.fond = arcade.shape_list.ShapeElementList()
        # Lueur dorée centrale
        self.fond.append(arcade.shape_list.create_ellipse_filled(self.scaler.x(960), self.scaler.y(540), self.scaler.size(700), self.scaler.size(400), (80, 65, 5, 180)))
        # Ligne horizontale dorée
        self.fond.append(arcade.shape_list.create_rectangle_filled(self.scaler.x(960), self.scaler.y(700), self.scaler.x(1920), self.scaler.size(3), (180, 150, 20)))
        self.fond.append(arcade.shape_list.create_rectangle_filled(self.scaler.x(960), self.scaler.y(698), self.scaler.x(1920), self.scaler.size(1), (120, 100, 10)))

        self.texteP = arcade.Text("VICTOIRE", self.scaler.x(960), self.scaler.y(820), (220, 185, 30), self.scaler.size(80), bold=True, anchor_x="center", anchor_y="center")
        self.texte_sous = arcade.Text("Tu as atteint le fond du donjon !", self.scaler.x(960), self.scaler.y(735), (180, 150, 40), self.scaler.size(20), italic=True, anchor_x="center", anchor_y="center")

    def on_show_view(self):
        mgr = getattr(self.window, 'music_manager', None)
        if mgr:
            mgr.jouer('menu', volume=getattr(self.window, 'volume_musique', 1.0))
        self.window.background_color = (8, 7, 2)

    def on_resize(self, width, height):
        super().on_resize(width, height)
        self.scaler.update(width, height)

    def on_draw(self):
        self.clear()
        self.fond.draw()
        self.boutons.draw()
        self.texteP.draw()
        self.texte_sous.draw()

    def on_mouse_press(self, _x, _y, _button, _modifiers):
        # Retour au menu principal
        if abs(_x - self.btn_play.center_x) < self.scaler.size(160) and abs(_y - self.btn_play.center_y) < self.scaler.size(50):
            self.reset_partie()
            self.window.show_view(Start_menuView())
        # Quitter
        elif abs(_x - self.btn_exit.center_x) < self.scaler.size(130) and abs(_y - self.btn_exit.center_y) < self.scaler.size(50):
            arcade.close_window()

    def reset_partie(self):
        import os
        try:
            os.remove("sauvegarde.json")
        except FileNotFoundError:
            pass
        for i in range(1, 7):
            try:
                with open(f"f{i}.txt", "w", encoding="utf-8") as f:
                    f.write("")
            except Exception:
                pass

    def on_close(self):
        arcade.close_window()

class DeckViewTuto(DeckView):
    """
    DeckView spécial post-tutoriel : affiche des pop-ups d'explication
    une à une (ESPACE pour avancer). Une fois toutes passées, le joueur
    édite librement puis Échap lance le jeu.
    """

    POPUP_STEPS = [
        (
            "NAVIGATION DANS LE CODE",
            "Utilise les flèches  ↑  et  ↓\n"
            "pour te déplacer entre les lignes.\n\n"
            "Les flèches  ←  →  bougent le curseur\n"
            "sur la ligne courante.\n\n"
            "Tape directement pour écrire du code."
        ),
        (
            "CHANGER DE FONCTION",
            "Clique sur les boutons  F1 à F6\n"
            "en bas de l'écran pour naviguer\n"
            "entre tes fonctions.\n\n"
            "Chaque fonction correspond à\n"
            "une touche du jeu (1 à 6)."
        ),
        (
            "SAUVEGARDER",
            "Après avoir écrit ton code,\n"
            "clique sur  [Sauvegarder]  pour\n"
            "l'enregistrer dans la fonction active.\n\n"
            "Sans sauvegarde, les modifications\n"
            "ne sont pas prises en compte !"
        ),
        (
            "C'EST À TOI !",
            "Écris tes fonctions, sauvegarde-les,\n"
            "puis appuie sur  [Échap]  pour\n"
            "commencer l'aventure !\n\n"
            "Tu pourras toujours revenir éditer\n"
            "ton code entre les étages."
        ),
    ]

    def __init__(self, game_view):
        super().__init__(game_view, modifiable=True)
        self.pop_etape = 0
        self.pop_termine = False

    def on_draw(self):
        super().on_draw()
        if not self.pop_termine:
            self._dessiner_popup()

    def _dessiner_popup(self):
        s = self.scaler
        w, h = self.window.get_size()

        # Voile sombre
        arcade.draw_lbwh_rectangle_filled(0, 0, w, h, (0, 0, 0, 150))

        bw = s.size(540)
        bh = s.size(400)
        bx = (w - bw) // 2
        by = (h - bh) // 2

        # Fond parchemin + bordure
        arcade.draw_lbwh_rectangle_filled(bx, by, bw, bh, (235, 218, 175))
        arcade.draw_lbwh_rectangle_outline(bx, by, bw, bh, (100, 65, 20), s.size(3))

        titre, corps = self.POPUP_STEPS[self.pop_etape]
        total = len(self.POPUP_STEPS)

        # Numéro d'étape
        arcade.draw_text(
            f"{self.pop_etape + 1} / {total}",
            bx + bw - s.size(18), by + bh - s.size(18),
            (160, 120, 60), s.size(13),
            anchor_x="right", anchor_y="top"
        )

        # Titre en gras
        arcade.draw_text(
            titre,
            bx + bw // 2, by + bh - s.size(45),
            (80, 45, 10), s.size(20),
            anchor_x="center", anchor_y="top", bold=True
        )

        # Séparateur
        arcade.draw_line(
            bx + s.size(25), by + bh - s.size(72),
            bx + bw - s.size(25), by + bh - s.size(72),
            (160, 115, 55), s.size(2)
        )

        # Corps
        arcade.draw_text(
            corps,
            bx + s.size(30), by + bh - s.size(85),
            (55, 30, 10), s.size(16),
            anchor_x="left", anchor_y="top",
            multiline=True, width=bw - s.size(60)
        )

        # Instruction ESPACE
        label = "[ESPACE] pour continuer" if self.pop_etape < total - 1 else "[ESPACE] pour fermer"
        arcade.draw_text(
            label,
            bx + bw // 2, by + s.size(28),
            (120, 80, 30), s.size(14),
            anchor_x="center", anchor_y="center", italic=True
        )

    def on_key_press(self, symbol, modifiers):
        if not self.pop_termine:
            if symbol == arcade.key.SPACE:
                self.pop_etape += 1
                if self.pop_etape >= len(self.POPUP_STEPS):
                    self.pop_termine = True
            return  # tout autre input bloqué pendant les pop-ups
        super().on_key_press(symbol, modifiers)

    def on_mouse_press(self, x, y, button, modifiers):
        if not self.pop_termine:
            return
        super().on_mouse_press(x, y, button, modifiers)

    def on_text(self, text):
        if not self.pop_termine:
            return
        super().on_text(text)