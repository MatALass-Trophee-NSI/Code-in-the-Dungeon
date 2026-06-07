import arcade
import random

DIRECTIONS = {"haut" : ( 0,  1), "bas" : ( 0, -1), "gauche" : (-1,  0), "droite" : ( 1,  0)}

class LivingSprite(arcade.Sprite):

    def __init__(self, image_path, scale, hp, damage):
        super().__init__(image_path, scale)

        self.max_hp = hp
        self.hp     = hp
        self.damage = damage
        self.alive  = True

    def take_damage(self, amount):
        self.hp -= amount
        print(f"{self.__class__.__name__} subit {amount} dégâts ! "
              f"(HP : {self.hp}/{self.max_hp})")
        if self.hp <= 0:
            self.hp = 0
            print(f"{self.__class__.__name__} est mort !")
            self.die()

    def attack(self, target):
        if target.alive:
            target.take_damage(self.damage)

    def die(self):
        if self.alive:
            self.alive = False
            self.remove_from_sprite_lists()

    def peut_subir_degats(self, attaque_depuis_x, attaque_depuis_y):
        # Par défaut tout mob peut subir des dégâts
        return True

class Player(LivingSprite):

    def __init__(self, image_path, scale):
        super().__init__(image_path=image_path, scale=scale, hp=100, damage=5)

class Mob_Oriente(LivingSprite):

    SUFFIXES_SPRITE = {"haut"   : "_haut", "bas"    : "_bas", "gauche" : "_gauche", "droite" : "_droite"}

    def __init__(self, base_image, scale, hp, damage, vitesse=1):
        super().__init__(base_image, scale, hp, damage)
        self.base_image = base_image
        self.vitesse = vitesse
        self.direction = "bas"
        self.move_counter = 0
        # Nombre de pas affichés séparément dans l'animation
        self.nb_pas_animation = vitesse

    def changer_direction(self, dx, dy):

        if dx == 0 and dy == 0:
            return

        # L'axe dominant détermine la direction
        if abs(dx) >= abs(dy):
            nouvelle = "droite" if dx > 0 else "gauche"
        else:
            nouvelle = "haut" if dy > 0 else "bas"

        if nouvelle != self.direction:
            self.direction = nouvelle
            self.charger_sprite_directionnel()

    def charger_sprite_directionnel(self):

        suffixe = self.SUFFIXES_SPRITE[self.direction]
        chemin  = self.base_image.replace(".png", f"{suffixe}.png")
        try:
            self.texture = arcade.load_texture(chemin)
        except Exception:
            pass

    def regarder_vers(self, cible_x, cible_y):

        self.changer_direction(cible_x - self.center_x, cible_y - self.center_y)

    def meilleur_pas_vers(self, game, cible_x, cible_y):

        case  = game.scaler.size(60)
        marge = case // 2

        dx = cible_x - self.center_x
        dy = cible_y - self.center_y

        if abs(dx) == case and abs(dy) == case:
            
            if abs(dx) >= abs(dy):
                candidats = [(case if dx > 0 else -case, 0), (0,  case if dy > 0 else -case)]
            else:
                candidats = [(0,  case if dy > 0 else -case), (case if dx > 0 else -case, 0)]
        else:
            candidats = [(case if dx > 0 else -case, case if dy > 0 else -case), (case if dx > 0 else -case, 0), (0,  case if dy > 0 else -case)]

        meilleure_case = (self.center_x, self.center_y)
        meilleure_dist = float("inf")

        for mx, my in candidats:
            nx = self.center_x + mx
            ny = self.center_y + my

            if not game.position_valide(nx, ny):
                continue
            if nx == cible_x and ny == cible_y:
                continue  # Ne jamais se superposer au joueur

            case_occupee = False
            for autre in game.mob_list:
                if autre is not self and abs(autre.center_x - nx) < marge and abs(autre.center_y - ny) < marge:
                    case_occupee = True
                    break
            if case_occupee:
                continue

            dist = abs(nx - cible_x) + abs(ny - cible_y)
            if (nx, ny) in game.cases_avec_pieges:
                dist += case * 10

            if dist < meilleure_dist:
                meilleure_dist = dist
                meilleure_case = (nx, ny)

        return meilleure_case

    def deplacer_vers(self, game, cible_x, cible_y):

        nx, ny = self.meilleur_pas_vers(game, cible_x, cible_y)

        if nx == self.center_x and ny == self.center_y:
            return False  # Bloqué

        self.changer_direction(nx - self.center_x, ny - self.center_y)
        self.center_x = nx
        self.center_y = ny
        return True

    def jouer_un_pas(self, game):
        # Fait UN seul déplacement d'une case vers le joueur
        # Retourne False si le mob a attaqué ou est bloqué (arrête ses prochains pas)
        # Retourne True si le mob peut encore bouger
        player = game.player_sprite

        if game.sont_adjacent(self, player):
            self.regarder_vers(player.center_x, player.center_y)
            player.take_damage(self.damage)
            return False  # A attaqué

        if not self.deplacer_vers(game, player.center_x, player.center_y):
            self.regarder_vers(player.center_x, player.center_y)
            return False  # Bloqué

        self.regarder_vers(player.center_x, player.center_y)

        if game.sont_adjacent(self, player):
            player.take_damage(self.damage)
            return False  # Vient de s'approcher et attaque immédiatement

        return True  # Peut encore bouger

    def play_turn(self, game):
        player = game.player_sprite

        for k in range(self.vitesse):
            if game.sont_adjacent(self, player):
                self.regarder_vers(player.center_x, player.center_y)
                player.take_damage(self.damage)
                return
            if not self.deplacer_vers(game, player.center_x, player.center_y):
                break # Chemin entièrement bloqué

        # À la fin du tour, on regarde toujours vers le joueur quelle que soit la direction du déplacement
        self.regarder_vers(player.center_x, player.center_y)

        # Vérification finale
        if game.sont_adjacent(self, player):
            player.take_damage(self.damage)

class Zombie(Mob_Oriente):

    SPRITES_ZOMBIE = {"haut" : "sprites/zombie_DOS.png", "bas" : "sprites/zombie_FACE.png", "gauche" : "sprites/zombie_GAUCHE.png", "droite" : "sprites/zombie_DROITE.png"}

    def __init__(self, scale):
        super().__init__(base_image = "sprites/zombie_FACE.png", scale = scale, hp = 5, damage = 10, vitesse = 1)

    def charger_sprite_directionnel(self):
        chemin = self.SPRITES_ZOMBIE.get(self.direction, "sprites/zombie_FACE.png")
        try:
            self.texture = arcade.load_texture(chemin)
        except Exception:
            pass

class Orc(Mob_Oriente):

    SPRITES_ORC = {"haut" : "sprites/orc_DOS.png", "bas" : "sprites/orc_FACE.png", "gauche" : "sprites/orc_GAUCHE.png", "droite" : "sprites/orc_DROITE.png"}

    def __init__(self, scale):
        super().__init__(base_image = "sprites/orc_FACE.png", scale = scale, hp = 20, damage = 40, vitesse = 1)

    def charger_sprite_directionnel(self):
        chemin = self.SPRITES_ORC.get(self.direction, "sprites/orc_FACE.png")
        try:
            self.texture = arcade.load_texture(chemin)
        except Exception:
            pass

class Golem(Mob_Oriente):

    SPRITES_GOLEM = {"haut" : "sprites/golem_DOS.png", "bas" : "sprites/golem_FACE.png", "gauche" : "sprites/golem_GAUCHE.png", "droite" : "sprites/golem_DROITE.png"}

    def __init__(self, scale):
        super().__init__(base_image="sprites/golem_FACE.png", scale=scale, hp=40, damage=20, vitesse=1)

    def charger_sprite_directionnel(self):
        chemin = self.SPRITES_GOLEM.get(self.direction, "sprites/golem_FACE.png")
        try:
            self.texture = arcade.load_texture(chemin)
        except Exception:
            pass

class Slime(LivingSprite):

    def __init__(self, scale):
        super().__init__(image_path = "sprites/slime.png", scale = scale, hp = 10, damage = 20)
        self.vitesse = 4
        self.nb_pas_animation = 4
        self.move_counter = 0

    def meilleur_pas_vers(self, game, cible_x, cible_y):

        case  = game.scaler.size(60)
        marge = case // 2
        dx = cible_x - self.center_x
        dy = cible_y - self.center_y

        if abs(dx) == case and abs(dy) == case:
            if abs(dx) >= abs(dy):
                candidats = [(case if dx > 0 else -case, 0), (0,  case if dy > 0 else -case)]
            else:
                candidats = [(0,  case if dy > 0 else -case), (case if dx > 0 else -case, 0)]
        else:
            candidats = [(case if dx > 0 else -case, case if dy > 0 else -case), (case if dx > 0 else -case, 0), (0,  case if dy > 0 else -case)]

        meilleure_case = (self.center_x, self.center_y)
        meilleure_dist = float("inf")

        for mx, my in candidats:
            nx = self.center_x + mx
            ny = self.center_y + my

            if not game.position_valide(nx, ny):
                continue
            if nx == cible_x and ny == cible_y:
                continue

            case_occupee = False
            for autre in game.mob_list:
                if autre is not self and abs(autre.center_x - nx) < marge and abs(autre.center_y - ny) < marge:
                    case_occupee = True
                    break
            if case_occupee:
                continue

            dist = abs(nx - cible_x) + abs(ny - cible_y)
            if (nx, ny) in game.cases_avec_pieges:
                dist += case * 10

            if dist < meilleure_dist:
                meilleure_dist = dist
                meilleure_case = (nx, ny)

        return meilleure_case

    def play_turn(self, game):
        player = game.player_sprite

        for k in range(self.vitesse):
            if game.sont_adjacent(self, player):
                player.take_damage(self.damage)
                return

            nx, ny = self.meilleur_pas_vers(game, player.center_x, player.center_y)
            if nx == self.center_x and ny == self.center_y:
                break   # Bloqué

            self.center_x = nx
            self.center_y = ny

        if game.sont_adjacent(self, player):
            player.take_damage(self.damage)

    def jouer_un_pas(self, game):
        player = game.player_sprite

        if game.sont_adjacent(self, player):
            player.take_damage(self.damage)
            return False

        nx, ny = self.meilleur_pas_vers(game, player.center_x, player.center_y)
        if nx == self.center_x and ny == self.center_y:
            return False  # Bloqué

        self.center_x = nx
        self.center_y = ny

        if game.sont_adjacent(self, player):
            player.take_damage(self.damage)
            return False

        return True

class Gobelin(Mob_Oriente):

    # Mapping direction
    SPRITES_GOBELIN = {"haut" : "sprites/goblin_DOS.png", "bas" : "sprites/goblin_FACE.png", "gauche" : "sprites/goblin_GAUCHE.png", "droite" : "sprites/goblin_DROITE.png"}

    def __init__(self, scale):
        super().__init__(base_image = "sprites/goblin_FACE.png", scale = scale, hp = 10, damage = 20, vitesse = 2)
        self.portee = 5
        self.nb_pas_animation = 1

    def jouer_un_pas(self, game):
        self.play_turn(game)
        return False

    def charger_sprite_directionnel(self):
        chemin = self.SPRITES_GOBELIN.get(self.direction, "sprites/goblin_FACE.png")
        try:
            self.texture = arcade.load_texture(chemin)
        except Exception:
            pass

    def ligne_de_vue_libre(self, game, x1, y1, x2, y2):

        case  = game.scaler.size(60)
        marge = case // 2

        if x1 == x2:
            pas = case if y2 > y1 else -case
            y   = y1 + pas
            while abs(y - y2) > marge:
                obstacle_trouve = False
                for ox, oy in game.cases_avec_obstacles:
                    if abs(ox - x1) < marge and abs(oy - y) < marge:
                        obstacle_trouve = True
                        break
                if obstacle_trouve:
                    return False
                y += pas

        elif y1 == y2:
            pas = case if x2 > x1 else -case
            x = x1 + pas
            while abs(x - x2) > marge:
                obstacle_trouve = False
                for ox, oy in game.cases_avec_obstacles:
                    if abs(ox - x) < marge and abs(oy - y1) < marge:
                        obstacle_trouve = True
                        break
                if obstacle_trouve:
                    return False
                x += pas

        else:
            return False#Si pas de tir possible

        return True

    def est_en_position_de_tir(self, game):

        player = game.player_sprite
        case = game.scaler.size(60)
        marge = case // 4  # Tolérance float

        aligne_vertical   = abs(self.center_x - player.center_x) < marge
        aligne_horizontal = abs(self.center_y - player.center_y) < marge

        if not aligne_vertical and not aligne_horizontal:
            return False

        distance_cases = (abs(self.center_y - player.center_y) if aligne_vertical
                          else abs(self.center_x - player.center_x))

        if abs(distance_cases - case * self.portee) > marge:
            return False

        return self.ligne_de_vue_libre(game, self.center_x, self.center_y, player.center_x, player.center_y)

    def positions_de_tir_ideales(self, game):

        player = game.player_sprite
        case = game.scaler.size(60)
        resultats = []

        for dx, dy in DIRECTIONS.values():
            cible_x = player.center_x + dx * case * self.portee
            cible_y = player.center_y + dy * case * self.portee

            if not game.position_valide(cible_x, cible_y):
                continue

            if not self.ligne_de_vue_libre(game, cible_x, cible_y,player.center_x, player.center_y):
                continue

            dist_au_gobelin = (abs(cible_x - self.center_x) + abs(cible_y - self.center_y))
            resultats.append((dist_au_gobelin, cible_x, cible_y))

        resultats.sort()
        positions_triees = []
        for k, x, y in resultats:
            positions_triees.append((x, y))
        return positions_triees

    def tirer(self, game):

        player = game.player_sprite
        case = game.scaler.size(60)

        # Direction du projectile
        if self.center_x == player.center_x:
            pas_x, pas_y = 0, (case if player.center_y > self.center_y else -case)
        elif self.center_y == player.center_y:
            pas_x, pas_y = (case if player.center_x > self.center_x else -case), 0
        else:
            return #Pour empêcher le programme de planter

        # Le gobelin regarde dans la direction du tir
        self.changer_direction(pas_x, pas_y)

        px_init = self.center_x + pas_x
        py_init = self.center_y + pas_y

        # Si la première case devant le gobelin est bloquée, on ne tire pas
        if not game.position_valide(px_init, py_init):
            return

        # On ajoute le projectile à la liste
        game.projectiles.append({"x" : float(px_init), "y" : float(py_init), "dx" : pas_x, "dy" : pas_y, "timer" : 0.15, "damage" : self.damage, "source" : "mob"})

    def play_turn(self, game):
        # Cas 1 où déjà bien placé
        if self.est_en_position_de_tir(game):
            self.tirer(game)
            return

        positions = self.positions_de_tir_ideales(game)

        if positions:
            # Cas 2 où on cherche à atteindre la position la plus proche
            cible_x, cible_y = positions[0]

            for k in range(self.vitesse):
                if not self.deplacer_vers(game, cible_x, cible_y):
                    break   # Bloqué

                if self.est_en_position_de_tir(game):
                    self.tirer(game)
                    return

        else:
            # Cas 3 avec aucun angle libre, on s'approche 
            player = game.player_sprite
            for k in range(self.vitesse):
                if not self.deplacer_vers(game, player.center_x, player.center_y):
                    break

class Squelette(Mob_Oriente):

    SPRITES_SQUELETTE = {"haut" : "sprites/squelette_DOS.png", "bas" : "sprites/squelette_FACE.png", "gauche" : "sprites/squelette_GAUCHE.png", "droite" : "sprites/squelette_DROITE.png"}

    def __init__(self, scale):
        super().__init__(base_image="sprites/squelette_FACE.png", scale=scale, hp=10, damage=15, vitesse=1)

    def charger_sprite_directionnel(self):
        chemin = self.SPRITES_SQUELETTE.get(self.direction, "sprites/squelette_FACE.png")
        try:
            self.texture = arcade.load_texture(chemin)
        except Exception:
            pass

    def peut_subir_degats(self, attaque_depuis_x, attaque_depuis_y):
        # Invulnérable par sa face
        if self.direction == "bas" and attaque_depuis_y < self.center_y:
            return False
        if self.direction == "haut" and attaque_depuis_y > self.center_y:
            return False
        if self.direction == "droite" and attaque_depuis_x > self.center_x:
            return False
        if self.direction == "gauche" and attaque_depuis_x < self.center_x:
            return False
        return True

class BIG_BIG_Slime(Slime):
    
    SEUIL_CASE = 2.5

    def __init__(self, scale):
        super().__init__(scale=scale)
        self.taille_cases = 4
        self.hp = 40
        self.max_hp = 40
        self.damage = 80
        self.current_game = None
        try:
            self.texture = arcade.load_texture("sprites/BIG_BIG_Slime.png")
        except Exception:
            pass

    def est_adjacent_joueur(self, player, case):
        
        seuil = self.SEUIL_CASE * case  # 150 px
        return (abs(self.center_x - player.center_x) <= seuil and abs(self.center_y - player.center_y) <= seuil)

    def meilleur_pas_vers(self, game, cible_x, cible_y):
        
        case   = game.scaler.size(60)
        player = game.player_sprite
        seuil  = self.SEUIL_CASE * case   # 150 px
        demi_self = self.taille_cases * case // 2  # 120 px

        dx = cible_x - self.center_x
        dy = cible_y - self.center_y

        if abs(dx) == case and abs(dy) == case:
            if abs(dx) >= abs(dy):
                candidats = [(case if dx > 0 else -case, 0), (0, case if dy > 0 else -case)]
            else:
                candidats = [(0, case if dy > 0 else -case), (case if dx > 0 else -case, 0)]
        else:
            candidats = [(case if dx > 0 else -case, case if dy > 0 else -case), (case if dx > 0 else -case, 0), (0, case if dy > 0 else -case)]

        meilleure_case = (self.center_x, self.center_y)
        meilleure_dist = float("inf")

        for mx, my in candidats:
            nx = self.center_x + mx
            ny = self.center_y + my

            if not game.position_valide(nx, ny):
                continue

            # Bloquer si la nouvelle position ferait chevaucher la case du joueur
            if (abs(nx - player.center_x) < seuil and abs(ny - player.center_y) < seuil):
                continue

            # Éviter les autres mobs
            occupe = False
            for autre in game.mob_list:
                if autre is self:
                    continue
                demi_autre = autre.taille_cases if hasattr(autre, 'taille_cases') else 1 * case // 2
                if (abs(autre.center_x - nx) < demi_self + demi_autre and abs(autre.center_y - ny) < demi_self + demi_autre):
                    occupe = True
                    break
            if occupe:
                continue

            dist = abs(nx - cible_x) + abs(ny - cible_y)
            if (nx, ny) in game.cases_avec_pieges:
                dist += case * 10

            if dist < meilleure_dist:
                meilleure_dist = dist
                meilleure_case = (nx, ny)

        return meilleure_case

    def jouer_un_pas(self, game):
        self.current_game = game
        player = game.player_sprite
        case = game.scaler.size(60)

        # Attaque si la hitbox touche la case du joueur (bord à bord)
        if self.est_adjacent_joueur(player, case):
            self.attack(player)
            return False

        nx, ny = self.meilleur_pas_vers(game, player.center_x, player.center_y)
        if nx == self.center_x and ny == self.center_y:
            return False  # Bloqué

        self.center_x = nx
        self.center_y = ny

        # Vérification après déplacement (le mob vient peut-être de coller le joueur)
        if self.est_adjacent_joueur(player, case):
            self.attack(player)
            return False

        return True

    def die(self):
        if self.alive:
            self.alive = False
            if self.current_game:
                case = self.current_game.scaler.size(60)
                offsets = [(-case, case), (case, case), (-case, -case), (case, -case)]
                for dx, dy in offsets:
                    enfant = BIG_Slime(self.scale)
                    enfant.center_x = self.center_x + dx
                    enfant.center_y = self.center_y + dy
                    enfant.current_game = self.current_game  # pour que BIG_Slime puisse aussi se diviser
                    self.current_game.mob_list.append(enfant)
            self.remove_from_sprite_lists()

class BIG_Slime(Slime):
    SEUIL_CASE = 1.5

    def __init__(self, scale):
        super().__init__(scale=scale)
        self.taille_cases = 2
        self.hp = 20
        self.max_hp = 20
        self.damage = 40
        self.current_game = None
        # Sprite BIG_Slime
        try:
            self.texture = arcade.load_texture("sprites/BIG_Slime.png")
        except Exception:
            pass

    def est_adjacent_joueur(self, player, case):
        
        seuil = self.SEUIL_CASE * case  # 90 px
        return (abs(self.center_x - player.center_x) <= seuil and abs(self.center_y - player.center_y) <= seuil)

    def meilleur_pas_vers(self, game, cible_x, cible_y):
       
        case   = game.scaler.size(60)
        player = game.player_sprite
        seuil  = self.SEUIL_CASE * case   # 90 px
        demi_self = self.taille_cases * case // 2  # 60 px

        dx = cible_x - self.center_x
        dy = cible_y - self.center_y

        if abs(dx) == case and abs(dy) == case:
            if abs(dx) >= abs(dy):
                candidats = [(case if dx > 0 else -case, 0), (0, case if dy > 0 else -case)]
            else:
                candidats = [(0, case if dy > 0 else -case), (case if dx > 0 else -case, 0)]
        else:
            candidats = [(case if dx > 0 else -case, case if dy > 0 else -case), (case if dx > 0 else -case, 0), (0, case if dy > 0 else -case)]

        meilleure_case = (self.center_x, self.center_y)
        meilleure_dist = float("inf")

        for mx, my in candidats:
            nx = self.center_x + mx
            ny = self.center_y + my

            if not game.position_valide(nx, ny):
                continue

            # Bloquer si la nouvelle position ferait chevaucher la case du joueur
            if (abs(nx - player.center_x) < seuil and abs(ny - player.center_y) < seuil):
                continue

            # éviter les autres mobs
            occupe = False
            for autre in game.mob_list:
                if autre is self:
                    continue
                demi_autre = autre.taille_cases if hasattr(autre, 'taille_cases') else 1 * case // 2
                if (abs(autre.center_x - nx) < demi_self + demi_autre and abs(autre.center_y - ny) < demi_self + demi_autre):
                    occupe = True
                    break
            if occupe:
                continue

            dist = abs(nx - cible_x) + abs(ny - cible_y)
            if (nx, ny) in game.cases_avec_pieges:
                dist += case * 10

            if dist < meilleure_dist:
                meilleure_dist = dist
                meilleure_case = (nx, ny)

        return meilleure_case

    def jouer_un_pas(self, game):
        self.current_game = game
        player = game.player_sprite
        case = game.scaler.size(60)

        # Attaque si la hitbox touche la case du joueur (bord à bord)
        if self.est_adjacent_joueur(player, case):
            self.attack(player)
            return False

        nx, ny = self.meilleur_pas_vers(game, player.center_x, player.center_y)
        if nx == self.center_x and ny == self.center_y:
            return False  # Bloqué

        self.center_x = nx
        self.center_y = ny

        # Vérification après déplacement
        if self.est_adjacent_joueur(player, case):
            self.attack(player)
            return False

        return True

    def die(self):
        if self.alive:
            self.alive = False
            if self.current_game:
                case = self.current_game.scaler.size(60)
                half = case / 2
                offsets = [(-half, half), (half, half), (-half, -half), (half, -half)]
                for dx, dy in offsets:
                    enfant = Slime(self.scale)
                    enfant.center_x = self.center_x + dx
                    enfant.center_y = self.center_y + dy
                    self.current_game.mob_list.append(enfant)
            self.remove_from_sprite_lists()

class BIG_Goblin(Mob_Oriente):

    SPRITES_BIG_GOBLIN = {"haut" : "sprites/BIG_goblin_DOS.png", "bas" : "sprites/BIG_goblin_FACE.png", "gauche" : "sprites/BIG_goblin_GAUCHE.png", "droite" : "sprites/BIG_goblin_DROITE.png"}

    def __init__(self, scale):
        super().__init__(base_image="sprites/BIG_goblin_FACE.png", scale=scale, hp=100, damage=80, vitesse=4)
        self.nb_pas_animation = 1

    def charger_sprite_directionnel(self):
        chemin = self.SPRITES_BIG_GOBLIN.get(self.direction, "sprites/BIG_goblin_FACE.png")
        try:
            self.texture = arcade.load_texture(chemin)
        except Exception:
            pass

    def poser_pieges(self, game):
        # Pose 4 pieges visibles sur des cases vides aleatoires
        marge = game.scaler.size(30)
        cases_disponibles = []
        for c in game.cases_vides:
            if abs(c[0] - self.center_x) > marge or abs(c[1] - self.center_y) > marge:
                cases_disponibles.append(c)
        random.shuffle(cases_disponibles)
        for case in cases_disponibles[:4]:
            game.cases_avec_pieges.append(case)
            if case in game.cases_vides:
                game.cases_vides.remove(case)
            # Sprite visible immediatement
            sprite = arcade.Sprite("sprites/pics_not_deployed.png", game.scaler.scale * 1)
            sprite.center_x = case[0]
            sprite.center_y = case[1]
            game.pieges_list.append(sprite)

    def jouer_un_pas(self, game):
        player = game.player_sprite
        case = game.scaler.size(60)
        dist_actuelle = abs(self.center_x - player.center_x) + abs(self.center_y - player.center_y)

        candidats = [(case, 0), (-case, 0), (0, case), (0, -case)]
        candidats_valides = []
        for dx, dy in candidats:
            nx = self.center_x + dx
            ny = self.center_y + dy
            if not game.position_valide(nx, ny):
                continue
            if (nx, ny) in game.cases_avec_pieges:
                continue
            dist = abs(nx - player.center_x) + abs(ny - player.center_y)
            candidats_valides.append((nx, ny, dist))

        if not candidats_valides:
            self.poser_pieges(game)
            return True

        cases_eloignement = []
        cases_approche = []
        for nx, ny, d in candidats_valides:
            if d >= dist_actuelle:
                cases_eloignement.append((nx, ny))
            else:
                cases_approche.append((nx, ny))

        if cases_eloignement and random.random() < 0.8:
            choix = random.choice(cases_eloignement)
        elif cases_eloignement:
            choix = random.choice(cases_eloignement)
        else:
            choix = random.choice(cases_approche)

        self.changer_direction(choix[0] - self.center_x, choix[1] - self.center_y)
        self.center_x, self.center_y = choix
        
        self.poser_pieges(game)
        
        return True

    def play_turn(self, game):
        for k in range(self.vitesse):
            self.jouer_un_pas(game)
        self.poser_pieges(game)

class GolemFist(LivingSprite):

    def __init__(self, scale, parent, cote="gauche"):
        sprite_path = f"sprites/golem_p_{cote}.png"
        super().__init__(sprite_path, scale, hp=1, damage=0)

        self.cote = cote
        self.parent = parent
        self.taille_cases = 9
        self.nb_pas_animation = 1
        self.move_counter = 0

    def take_damage(self, amount):
        # Redirige les dégâts vers le boss s'il est vivant.
        if self.parent and self.parent.alive:
            self.parent.take_damage(amount)

    def peut_subir_degats(self, ax, ay):
        return True

    def jouer_un_pas(self, game):
        return False

    def die(self):
        if self.alive:
            self.alive = False
            self.remove_from_sprite_lists()

class GolemBoss(LivingSprite):

    DEMI_LARGEUR = 960
    DEMI_HAUTEUR = 90
    POING_OFFSET = 90 

    def __init__(self, scale):
        super().__init__("sprites/golem.png", scale, hp=300, damage=9999)

        self._scale_val = scale
        self.nb_pas_animation = 1
        self.move_counter = 0

        self.fist_gauche = None
        self.fist_droite = None

    def on_added_to_game(self, game):
        self.creer_poings(game)

    def creer_poings(self, game):
        if self.fist_gauche or self.fist_droite:
            return

        self.fist_gauche = GolemFist(self._scale_val, self, cote="gauche")
        self.fist_droite = GolemFist(self._scale_val, self, cote="droite")

        self.positionner_poings(game)

        game.mob_list.append(self.fist_gauche)
        game.mob_list.append(self.fist_droite)

    def positionner_poings(self, game):
        self.fist_gauche.center_x = game.scaler.x(270)
        self.fist_droite.center_x = game.scaler.x(1650)

        self.deplacer_poings(game)

    def deplacer_poings(self, game):
        offset = game.scaler.size(self.POING_OFFSET)

        if self.fist_gauche and self.fist_gauche.alive:
            self.fist_gauche.center_y = self.center_y - offset

        if self.fist_droite and self.fist_droite.alive:
            self.fist_droite.center_y = self.center_y - offset

    def take_damage(self, amount):
        if not self.alive:
            return

        self.hp -= amount

        if self.hp <= 0:
            self.die()

    def verifier_collision_joueur(self, game):
        player = game.player_sprite
        if not player.alive:
            return

        demi_h = game.scaler.size(self.DEMI_HAUTEUR)

        top = self.center_y + demi_h
        bottom = self.center_y - demi_h

        if bottom <= player.center_y <= top:
            player.hp = 0
            player.alive = False

    def jouer_un_pas(self, game):
        case = game.scaler.size(60)

        self.center_y -= case

        self.deplacer_poings(game)
        self.verifier_collision_joueur(game)

        return False

    def play_turn(self, game):
        self.jouer_un_pas(game)

    def die(self):
        if not self.alive:
            return

        self.alive = False

        for fist in (self.fist_gauche, self.fist_droite):
            if fist and fist.alive:
                fist.alive = False
                fist.remove_from_sprite_lists()

        self.remove_from_sprite_lists()