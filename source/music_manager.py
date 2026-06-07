import arcade

PISTES = {"menu" : "music/menu.mp3", "combat" : "music/combat.mp3", "boss" : "music/boss.mp3", "game_over" : "music/game_over.mp3"}

class MusicManager:

    def __init__(self):
        self.sons = {}
        self.player = None
        self.piste = None

    def charger(self, nom):
        if nom not in self.sons:
            chemin = PISTES.get(nom)
            if not chemin:
                print(f"[MusicManager] Piste inconnue : '{nom}'")
                self.sons[nom] = None
                return None
            try:
                self.sons[nom] = arcade.load_sound(chemin)
            except Exception as e:
                print(f"[MusicManager] Impossible de charger '{chemin}' : {e}")
                self.sons[nom] = None
        return self.sons[nom]

    def jouer(self, nom, volume=2.0):
        if self.piste == nom and self.player is not None:
            self.set_volume(volume)
            return

        self.arreter()
        son = self.charger(nom)
        if son is None:
            return
        try:
            self.player = arcade.play_sound(son, volume=volume)  # Bug corrigé : self._player → self.player
            if self.player is not None and hasattr(self.player, 'loop'):
                self.player.loop = True
            self.piste = nom
        except Exception as e:
            print(f"[MusicManager] Erreur lecture '{nom}' : {e}")

    def arreter(self):
        if self.player is not None:
            try:
                arcade.stop_sound(self.player)
            except Exception:
                pass
            self.player = None
            self.piste = None

    def set_volume(self, volume):
        if self.player is not None:
            try:
                self.player.volume = max(0.0, min(2.0, volume))
            except Exception:
                pass