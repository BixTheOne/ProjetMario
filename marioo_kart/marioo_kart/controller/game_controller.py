import pygame
import sys
from constants import (
    WINDOW_WIDTH, WINDOW_HEIGHT, FPS,
    GameState
)
from model.game_model import GameModel
from view.game_view import GameView
from controller.input_handler import InputHandler
from model.bloc_special import Banane,Bombe,Etoile,CarapaceBleue


class GameController:
    

    
    """Gère la boucle de jeu, les événements clavier et le passage d'un état à l'autre.

    À chaque frame, le contrôleur lit les événements pygame, met à jour le
    modèle, puis demande à la vue de dessiner l'écran. Les touches sont
    traitées selon l'état courant du jeu : MENU, RULES, CAR_SELECT,
    TRACK_SELECT, RACING ou PAUSE.

    Pendant la course :
        - Joueur 1 : Entrée pour utiliser son objet.
        - Joueur 2 : Espace pour utiliser son objet.
        - Échap : met le jeu en pause.

    Attributes:
        screen (pygame.Surface): La fenêtre d'affichage.
        clock (pygame.time.Clock): L'horloge qui limite le jeu à FPS images par seconde.
        model (GameModel): L'état du jeu (voitures, circuit, menus, objets).
        view (GameView): Le rendu graphique du modèle.
        input_handler (InputHandler): Lit les commandes de conduite des deux joueurs.
        running (bool): Reste à True tant que la boucle principale tourne.
    """

    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        self.clock = pygame.time.Clock()
        self.model = GameModel()
        self.view = GameView(self.screen)
        self.input_handler = InputHandler()
        self.running = True

    def run(self) -> None:
        """Boucle principale du jeu : gestion des événements, mise à jour et rendu."""
        while self.running:
            self.handle_events()
            self.update()
            self.render()
            self.clock.tick(FPS)

    def handle_events(self) -> None:
        """Lit les événements pygame et les traite selon l'état du jeu."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.quit()

            elif event.type == pygame.KEYDOWN:
                self.handle_keydown(event.key)

    def handle_keydown(self, key: int) -> None:
        """
        Traite une touche pressée selon l'état du jeu.
            Args:
                key (int): La touche pressée.
        """
        state = self.model.state

        if state == GameState.MENU:
            self.handle_menu_key(key)
        elif state == GameState.CAR_SELECT:
            self.handle_car_select_key(key)
        elif state == GameState.TRACK_SELECT:
            self.handle_track_select_key(key)
        elif state == GameState.RULES:
            if key == pygame.K_ESCAPE:
                self.model.state = GameState.MENU
        elif state == GameState.PAUSE:
            self.handle_pause_key(key)
        elif state == GameState.RACING:
            if self.model.compte_rebours_actif():
                return  # Ignore les touches pendant le compte à rebours
            
            #on test d'abord si le jeu est en état de pause, si oui on gère le menu pause, sinon on gère les touches de course
            if key == pygame.K_ESCAPE:
                self.model.mettre_en_pause()
                return
            if key == pygame.K_RETURN:
                voiture = self.model.car
            elif key == pygame.K_SPACE:
                voiture = self.model.car2
            else:
                return

            objet = self.model.objets_voitures[voiture]

            if objet is not None:
                if isinstance(objet,(Banane,Bombe,Etoile,CarapaceBleue)):
                    objet.utiliser(voiture,self.model)
                else:
                    objet.utiliser(voiture)#cas cadeau Champignon

                print(f"Utilisation du cadeau : {objet.nom}")
                self.model.objets_voitures[voiture] = None
            else:
                print("Cette voiture ne possède pas de cadeau")

    def handle_menu_key(self, key: int) -> None:
        """
        Gère les touches du menu principal : navigation, validation et sortie.
        Args:
            key (int): La touche pressée.
        """
        nb_options = len(self.model.menu_options)

        if key == pygame.K_UP:
            self.model.menu_selection = (self.model.menu_selection - 1) % nb_options
        elif key == pygame.K_DOWN:
            self.model.menu_selection = (self.model.menu_selection + 1) % nb_options
        elif key == pygame.K_RETURN:
            choix = self.model.menu_options[self.model.menu_selection]
            if choix == "JOUER":
                self.model.reset_selection()
                self.model.state = GameState.CAR_SELECT
            elif choix == "RÈGLES":
                self.model.state = GameState.RULES
            elif choix == "QUITTER":
                self.quit()
        elif key == pygame.K_ESCAPE:
            self.quit()

    def handle_pause_key(self, key: int) -> None:
        """Gère les touches du menu de pause : navigation, validation et reprise.

        Args:
            key (int): La touche pressée.
        """
        m = self.model
        nb_options = len(m.pause_options)

        if key == pygame.K_UP:
            m.pause_selection = (m.pause_selection - 1) % nb_options
        elif key == pygame.K_DOWN:
            m.pause_selection = (m.pause_selection + 1) % nb_options
        elif key == pygame.K_ESCAPE:
            m.reprendre_jeu()   # Échap une deuxième fois : on reprend directement
        elif key == pygame.K_RETURN:
            choix = m.pause_options[m.pause_selection]
            if choix == "REPRENDRE":
                m.reprendre_jeu()
                
            elif choix == "RECOMMENCER":
                m.load_circuit()
                m.state = GameState.RACING
            elif choix == "MENU PRINCIPAL":
                m.menu_selection = 0
                m.state = GameState.MENU
            elif choix == "QUITTER":
                self.quit()
    def update(self) -> None:
        """Met à jour le modèle du jeu selon les entrées des joueurs.
        Bloque les déplacements pendant le compte à rebours de départ.
        """
        if self.model.state != GameState.RACING:
            return
        if self.model.compte_rebours_actif(): #compte à rebours encore actif
            return
        self.apply_input(self.model.car, self.input_handler.get_inputs(1))
        self.apply_input(self.model.car2, self.input_handler.get_inputs(2))
        self.model.update()

    def apply_input(self, car, player_input) -> None:
        """Applique les commandes d'un joueur à sa voiture.
        Args:
            car: La voiture à laquelle appliquer les commandes.
            player_input (dict): Les commandes du joueur.
        """
        if player_input['accelerate']:
            car.accelerate()
        if player_input['brake']:
            car.brake()
        if player_input['turn_left']:
            car.turn_left()
        if player_input['turn_right']:
            car.turn_right()

    def render(self) -> None:
        """Demande à la vue de dessiner l'état actuel du modèle."""
        self.view.draw(self.model)

    def quit(self) -> None:
        """Quitte le jeu proprement en arrêtant la boucle principale et en fermant pygame."""
        self.running = False
        pygame.quit()
        sys.exit()

    def handle_car_select_key(self, key: int) -> None:
        """Gère les touches de sélection des voitures pour les deux joueurs.
        Args:
            key (int): La touche pressée.
        """
        m = self.model
        # Joueur 1 : flèches gauche/droite pour choisir, Entrée pour valider
        if key == pygame.K_LEFT:
            m.changer_voiture(1, -1)
        elif key == pygame.K_RIGHT:
            m.changer_voiture(1, 1)
        elif key == pygame.K_RETURN:
            m.valider_voiture(1)
        # Joueur 2 : Q/D pour choisir, Espace pour valider
        elif key == pygame.K_q:
            m.changer_voiture(2, -1)
        elif key == pygame.K_d:
            m.changer_voiture(2, 1)
        elif key == pygame.K_SPACE:
            m.valider_voiture(2)
        # Retour au menu
        elif key == pygame.K_ESCAPE:
            m.state = GameState.MENU
            return

        if m.tous_prets():
            m.state = GameState.TRACK_SELECT


    def handle_track_select_key(self, key: int) -> None:
        """Gère les touches de sélection du circuit pour les deux joueurs.
            Args:
            key (int): La touche pressée.
        """
        m = self.model
        if key in (pygame.K_LEFT, pygame.K_q):
            m.changer_circuit(-1)
        elif key in (pygame.K_RIGHT, pygame.K_d):
            m.changer_circuit(1)
        elif key == pygame.K_RETURN:
            m.load_circuit()
            m.state = GameState.RACING
        elif key == pygame.K_ESCAPE:
            m.reset_selection()
            m.state = GameState.CAR_SELECT