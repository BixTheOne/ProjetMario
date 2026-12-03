import pygame
from controller.game_controller import GameController


def main():
    """Point d'entrée du jeu. Initialise pygame, crée le contrôleur de jeu et lance la boucle principale."""
    pygame.init()
    pygame.display.set_caption("Projet Python - Jeu de course 2D")

    controller = GameController()
    controller.run()

    pygame.quit()


if __name__ == "__main__":
    main()
