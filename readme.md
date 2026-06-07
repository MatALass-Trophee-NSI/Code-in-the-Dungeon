Code in the Dungeon
=================

Auteurs : Jean Pommeret et Clément Bernède

Un jeu de donjon au tour par tour où vous programmez les actions de votre personnage
à l'aide de fonctions en Python.


PRÉREQUIS

- Python 3.12 ou 3.13
- pip à jour


INSTALLATION

1. Placez-vous dans le dossier du projet.

2. Installez la dépendance :
   pip install arcade ou pip install requirements.txt

3. Lancez le jeu :
   python main.py


STRUCTURE DU PROJET

main.py               Point d'entrée du jeu, création de la fenêtre.
menu.py               Menus, options, choix de cartes, écrans de victoire et défaite.
game_view.py          Vue principale : boucle de jeu, combat, étages et sauvegarde.
tutorial.py           Tutoriel en 8 étapes guidant le joueur sur les mécaniques de base.
characters.py         Définition du joueur, des ennemis et des boss.
InterpreteurCode.py   Interpréteur des scripts écrits dans les slots F1 à F6.
fonctions.py          Validateur de code.
music_manager.py      Chargement et lecture de la musique.
scaling.py            Adaptation de toutes les coordonnées à la résolution de l'écran.

autorisations.csv     Liste des instructions autorisées et leurs limites d'utilisation.
sauvegarde.json       Fichier de sauvegarde généré automatiquement en cours de partie.
f1.txt … f6.txt       Scripts des six fonctions du deck, éditables par le joueur.

sprites/              Textures du jeu (personnage, ennemis, interface, sol).
music/                Pistes audio (menu, combat, boss, game over).