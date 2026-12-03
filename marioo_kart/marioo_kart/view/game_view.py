import pygame
import time
from constants import (
    COULEURS_JOUEURS, WINDOW_WIDTH, WINDOW_HEIGHT, TILE_SIZE,
    COLOR_BG, COLOR_TEXT, COLOR_ACCENT, COLOR_PANEL, COLOR_PANEL_BORDER, COULEURS_JOUEURS,
    GameState, DEBUG_HITBOXES, ASPIRATION_BONUS
)
from model.game_model import GameModel
from model.car import Car, CARS
from model.circuit_data import CIRCUITS
from model.terrain import Road, Herbe, Terre, Glace, Vide
class GameView:
    """
    Classe responsable de l'affichage du jeu, y compris le menu, la sélection des voitures, la sélection des circuits, les règles et la course elle-même.
    Elle utilise pygame pour dessiner les éléments graphiques sur l'écran.
    Attributes:
        screen (pygame.Surface): La surface d'affichage du jeu.
        font (pygame.font.Font): Police pour le texte standard.
        font_titre (pygame.font.Font): Police pour les titres.
        font_petite (pygame.font.Font): Police pour le texte plus petit.
        font_compte_rebours (pygame.font.Font): Police pour le compte à rebours.
        apercus (dict): Dictionnaire contenant les aperçus agrandis des voitures pour chaque joueur.
        couleurs_plan (dict): Dictionnaire associant chaque lettre du plan à une couleur de terrain.
    """

    def __init__(self, screen: pygame.Surface):
        """Initialise la vue du jeu avec la surface d'affichage et les polices de texte.
        Args:
            screen (pygame.Surface): La surface sur laquelle le jeu sera dessiné.
        """
        self.screen = screen
        self.font = pygame.font.SysFont("Arial", 24)
        self.font_titre = pygame.font.SysFont("Arial", 40, bold=True)
        self.font_petite = pygame.font.SysFont("Arial", 18)
        self.font_compte_rebours = pygame.font.SysFont("Arial", 100, bold=True)

        # Aperçu agrandi de chaque voiture, calculé une seule fois
        self.apercus = {}
        for joueur, couleur in COULEURS_JOUEURS.items():
            for stats in CARS:
                sprite = Car(stats, 0, 0, couleur).sprite 
                taille = (sprite.get_width() * 3, sprite.get_height() * 3)
                self.apercus[(joueur, stats.name)] = pygame.transform.scale(sprite, taille)

        # Couleur de chaque lettre du plan, pour la mini-carte des circuits
        terrains = {"R": Road, "H": Herbe, "T": Terre, "G": Glace, "V": Vide}
        self.couleurs_plan = {lettre: classe().color for lettre, classe in terrains.items()}


    def draw(self, model: GameModel) -> None:
        """Dessine l'état actuel du jeu sur l'écran.
        Args:
            model (GameModel): Le modèle du jeu contenant l'état actuel.
        """
        self.screen.fill(COLOR_BG)
        if model.state == GameState.MENU:
            self._draw_menu(model)
        elif model.state == GameState.CAR_SELECT:
            self.draw_car_select(model)
        elif model.state == GameState.TRACK_SELECT:
            self.draw_track_select(model)
        elif model.state == GameState.RULES:
            self.draw_rules()
        elif model.state == GameState.RACING:
            self._draw_racing(model)
        elif model.state == GameState.PAUSE:
            self._draw_racing(model)
            self._draw_pause(model)
        pygame.display.flip()

    def _draw_menu(self, model: GameModel) -> None:
        """Affiche le menu principal avec les options disponibles.
        Args:
            model (GameModel): Le modèle du jeu contenant l'état actuel.
        """
        cx = WINDOW_WIDTH // 2

        title_surf = self.font.render(
            "Jeu de course 2D", True, COLOR_ACCENT)
        self.screen.blit(title_surf, title_surf.get_rect(center=(cx, 160)))

        for i, label in enumerate(model.menu_options):
            selectionne = (i == model.menu_selection)
            y = 320 + i * 80
            rect = pygame.Rect(cx - 140, y - 25, 280, 50)
            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen,
                             COLOR_ACCENT if selectionne else COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)
            text_surf = self.font.render(
                label, True, COLOR_ACCENT if selectionne else COLOR_TEXT)
            self.screen.blit(text_surf, text_surf.get_rect(center=rect.center))
    
    def _draw_pause(self, model: GameModel) -> None:
        """Affiche le menu de pause par-dessus la course, avec un voile sombre.
        Args:
            model (GameModel): Le modèle du jeu (options et sélection du menu de pause).
        """
        # Voile noir semi-transparent qui assombrit la course en fond
        voile = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        voile.fill((0, 0, 0, 160))
        self.screen.blit(voile, (0, 0))

        cx = WINDOW_WIDTH // 2

        # Titre
        self._texte_centre("PAUSE", self.font_titre, COLOR_ACCENT, cx, 180)

        # Boutons, dans le même style que le menu principal
        for i, label in enumerate(model.pause_options):
            selectionne = (i == model.pause_selection)
            y = 300 + i * 80
            rect = pygame.Rect(cx - 160, y - 25, 320, 50)

            pygame.draw.rect(self.screen, COLOR_PANEL, rect, border_radius=8)
            pygame.draw.rect(self.screen,
                             COLOR_ACCENT if selectionne else COLOR_PANEL_BORDER,
                             rect, 2, border_radius=8)

            texte = self.font.render(label, True, COLOR_ACCENT if selectionne else COLOR_TEXT)
            self.screen.blit(texte, texte.get_rect(center=rect.center))

    
    def _draw_racing(self, model: GameModel) -> None:

        """Affiche le circuit avec les différents objets, les points de passage et les 2 voitures.
        Args:
            model (GameModel): Le modèle du jeu contenant l'état actuel.
        """
        if model.circuit is None:
            return

        #Affichage des cases du circuit
        for row_idx, row in enumerate(model.circuit.grid):
            for col_idx, tile in enumerate(row):
                sprite = tile.get_sprite(TILE_SIZE)
                self.screen.blit(sprite, (col_idx * TILE_SIZE, row_idx * TILE_SIZE))


        #affichage des checkpoints

        texte_checkpoint = self.font.render("C",True,(255, 255, 255))

        for checkpoint in model.circuit.checkpoints:
            for col, row in checkpoint["cases"]:
                x = col * TILE_SIZE + TILE_SIZE // 2
                y = row * TILE_SIZE + TILE_SIZE // 2
                rect = texte_checkpoint.get_rect(center=(x, y))
                self.screen.blit(texte_checkpoint, rect)   

        #affichage des boosts

        texte_boost = self.font.render("B",True,(255, 255, 255))

        for col, row in model.circuit.boosts:
            x = col * TILE_SIZE + TILE_SIZE // 2
            y = row * TILE_SIZE + TILE_SIZE // 2
            rect = texte_boost.get_rect(center=(x, y))
            self.screen.blit(texte_boost, rect)

        #affichage des blocs cadeaux

        for bloc in model.circuit.blocs_objets:
            x = bloc.col * TILE_SIZE + TILE_SIZE // 2
            y = bloc.row * TILE_SIZE + TILE_SIZE // 2
            
            texte = self.font.render("?",True,(255, 255, 255))
            rect = texte.get_rect(center=(x, y))
            self.screen.blit(texte, rect)


        #affichage de la ligne d'arrivée

        texte_arrivee = self.font.render("L",True,(255, 255, 255))

        for col, row in model.circuit.arrivee:
            x = col * TILE_SIZE + TILE_SIZE // 2
            y = row * TILE_SIZE + TILE_SIZE // 2
            rect = texte_arrivee.get_rect(center=(x, y))
            self.screen.blit(texte_arrivee, rect)

        #affichage des positions de départ

        for joueur, (col, row) in model.circuit.departs.items():
            x = col * TILE_SIZE + TILE_SIZE // 2
            y = row * TILE_SIZE + TILE_SIZE // 2

            texte = self.font.render(str(joueur),True,(255, 255, 255))
            rect = texte.get_rect(center=(x, y))
            self.screen.blit(texte, rect)

        #affichage bananes déposées sur le circuit

        for x,y in model.bananes:
            pygame.draw.circle(self.screen,(255,220,0),(int(x),int(y)),8)

        #affichage bombes déposées sur le circuit

        for x,y in model.bombes:
            pygame.draw.circle(self.screen,(220,40,40),(int(x),int(y)),10)
            pygame.draw.circle(self.screen, (0, 0, 0), (int(x), int(y)), 10, 2)

        #première voiture
        surf, rect = model.car.get_rotated_sprite()
        self.screen.blit(surf, rect)

        #deuxième voiture
        surf2, rect2 = model.car2.get_rotated_sprite()
        self.screen.blit(surf2, rect2)

        #affichage debug des zones d'aspiration
        if DEBUG_HITBOXES:
            for voiture in [model.car, model.car2]:
                zone = voiture.zone_aspiration
                occupee = any(
                    autre is not voiture and zone.touche(voiture, autre.hitbox, autre)
                    for autre in [model.car, model.car2]
                )
                couleur = (0, 255, 0) if occupee else (0, 120, 255)
                pygame.draw.polygon(self.screen, couleur, zone.coins(voiture), 1)

        #affichage nb de tours 

        tours_j1 = model.coordinateur.tours[model.car]
        tours_j2 = model.coordinateur.tours[model.car2]

        nb_tours= model.coordinateur.nb_tours

        #affichage cadeaux pour chaque joueur si rien affiche "Aucun"

        objet_j1 = model.objets_voitures[model.car]
        objet_j2 = model.objets_voitures[model.car2]

        if objet_j1 is None:
            cadeau_j1 = "Aucun"
        else:
            cadeau_j1 = objet_j1.nom

        if objet_j2 is None:
            cadeau_j2 = "Aucun"
        else:
            cadeau_j2 = objet_j2.nom

        texte_cadeau_j1 = self.font.render(f"J1 : {tours_j1}/{nb_tours} tours - Cadeau : {cadeau_j1}",True,(255,255,255))
        texte_cadeau_j2 = self.font.render(f"J2 : {tours_j2}/{nb_tours} tours - Cadeau : {cadeau_j2}",True,(255,255,255))
        self.screen.blit(texte_cadeau_j1,(10,10))
        self.screen.blit(texte_cadeau_j2,(10,40))

        #Affichage temps restant utilisation étoile si actif
        self.draw_compte_rebours_etoile(model)


        #affichage sens circulation

        for row in [10,11]:
            texte_sens = self.font.render("->->->", True, (255, 255, 255))
            x = 6 * TILE_SIZE + TILE_SIZE // 2
            y = row * TILE_SIZE + TILE_SIZE // 2
            rect = texte_sens.get_rect(center=(x, y))
            self.screen.blit(texte_sens, rect)


        #affichage du vainqueur

        vainqueur = model.coordinateur.vainqueur

        if vainqueur is not None:
            if vainqueur == model.car:
                texte_vainqueur = "Joueur 1 a gagné !"

            else:
                texte_vainqueur = "Joueur 2 a gagné !"

            message = self.font.render(texte_vainqueur, True, (255, 255, 255))

            #centrer le message sur la fenêtre
            x = (self.screen.get_width() - message.get_width()) // 2
            y = (self.screen.get_height() - message.get_height()) // 2            

            self.screen.blit(message,(x,y))

        self.draw_compte_rebours(model) #Affiche le compte à rebours si actif


    def _texte_centre(self, texte: str, police, couleur, x: int, y: int) -> None:
        """Affiche un texte centré sur la position (x, y).
        Args:
            texte (str): Le texte à afficher.
            police (pygame.font.Font): La police à utiliser.
            couleur (tuple): La couleur du texte.
            x (int): La position x du centre du texte.
            y (int): La position y du centre du texte.
        """
        surface = police.render(texte, True, couleur)
        self.screen.blit(surface, surface.get_rect(center=(x, y)))

    def draw_car_select(self, model: GameModel) -> None:
        
        """Affiche l'écran de choix des voitures, une colonne par joueur.
        Args:
            model (GameModel): Le modèle du jeu contenant l'état actuel.
        """
        cx = WINDOW_WIDTH // 2
        self._texte_centre("Choix des voitures", self.font_titre, COLOR_ACCENT, cx, 60)

        colonnes = {1: WINDOW_WIDTH // 4, 2: 3 * WINDOW_WIDTH // 4}
        touches = {1: "<- ->  puis Entrée", 2: "Q / D  puis Espace"}

        for joueur, x in colonnes.items():
            stats = CARS[model.choix_voiture[joueur]]
            pret = model.joueur_pret[joueur]

            # Panneau du joueur (bordure en couleur d'accent quand il est prêt)
            panneau = pygame.Rect(0, 0, 300, 360)
            panneau.center = (x, WINDOW_HEIGHT // 2 + 20)
            pygame.draw.rect(self.screen, COLOR_PANEL, panneau, border_radius=8)
            pygame.draw.rect(self.screen, COLOR_ACCENT if pret else COLOR_PANEL_BORDER,
                             panneau, 2, border_radius=8)

            y = panneau.top
            self._texte_centre(f"Joueur {joueur}", self.font, COLOR_TEXT, x, y + 30)

            # Aperçu de la voiture
            apercu = self.apercus[(joueur, stats.name)]
            self.screen.blit(apercu, apercu.get_rect(center=(x, y + 100)))

            # Nom et caractéristiques
            self._texte_centre(f"<  {stats.name}  >", self.font, COLOR_ACCENT, x, y + 170)
            self._texte_centre(f"Vitesse max : {stats.max_speed}", self.font_petite, COLOR_TEXT, x, y + 210)
            self._texte_centre(f"Accélération : {stats.acceleration}", self.font_petite, COLOR_TEXT, x, y + 238)
            self._texte_centre(f"Virage : {stats.turn_speed}", self.font_petite, COLOR_TEXT, x, y + 266)

            # Statut
            if pret:
                self._texte_centre("PRÊT !", self.font, (80, 220, 80), x, y + 320)
            else:
                self._texte_centre(touches[joueur], self.font_petite, COLOR_TEXT, x, y + 320)

        self._texte_centre("Échap : retour au menu", self.font_petite, COLOR_PANEL_BORDER,
                           cx, WINDOW_HEIGHT - 25)

    def draw_track_select(self, model: GameModel) -> None:
        """Affiche l'écran de choix du circuit avec une mini-carte du plan.
        Args:
            model (GameModel): Le modèle du jeu contenant l'état actuel."""
        cx = WINDOW_WIDTH // 2
        infos = CIRCUITS[model.choix_circuit]
        self._texte_centre("Choix du circuit", self.font_titre, COLOR_ACCENT, cx, 60)

        # Mini-carte : une petite case colorée par lettre du plan
        taille = 16
        plan = infos["plan"]
        largeur = len(plan[0]) * taille
        hauteur = len(plan) * taille
        x0 = cx - largeur // 2
        y0 = 120

        for row, ligne in enumerate(plan):
            for col, lettre in enumerate(ligne):
                case = (x0 + col * taille, y0 + row * taille, taille, taille)
                pygame.draw.rect(self.screen, self.couleurs_plan[lettre], case)
        pygame.draw.rect(self.screen, COLOR_ACCENT, (x0 - 2, y0 - 2, largeur + 4, hauteur + 4), 2)

        # Nom et position dans la liste
        self._texte_centre(f"<  {infos['nom']}  >", self.font, COLOR_TEXT, cx, y0 + hauteur + 40)
        self._texte_centre(f"{model.choix_circuit + 1} / {len(CIRCUITS)}", self.font_petite,
                           COLOR_PANEL_BORDER, cx, y0 + hauteur + 72)

        self._texte_centre("<- ->  pour choisir,  Entrée pour lancer la course", self.font_petite,
                           COLOR_TEXT, cx, WINDOW_HEIGHT - 55)
        self._texte_centre("Échap : retour au choix des voitures", self.font_petite,
                           COLOR_PANEL_BORDER, cx, WINDOW_HEIGHT - 25)

    def draw_rules(self) -> None:
        """Affiche la page des règles : touches, terrains, cases spéciales, objets et autres."""
        cx = WINDOW_WIDTH // 2
        self._texte_centre("Règles", self.font_titre, COLOR_ACCENT, cx, 40)

        icone = 24
        couleur_route = Road().color

        def titre(texte, x, y) -> int:
            """Affiche un titre en couleur d'accent et retourne la position y pour le texte suivant.
            Args:
                texte (str): Le texte du titre.
                x (int): La position x du titre.
                y (int): La position y du titre.
            Returns:
                int: La position y pour le texte suivant."""
            self.screen.blit(self.font.render(texte, True, COLOR_ACCENT), (x, y))
            return y + 36

        def ligne(texte, x, y) -> int:
            """Affiche une ligne de texte et retourne la position y pour le texte suivant.
            Args:
                texte (str): Le texte à afficher.
                x (int): La position x du texte.
                y (int): La position y du texte.
            Returns:
                int: La position y pour le texte suivant."""
            self.screen.blit(self.font_petite.render(texte, True, COLOR_TEXT), (x, y))

        x = 40
        y = titre("Touches", x, 90)
        for texte in ["Joueur 1 : flèches, Entrée pour utiliser l'objet",
                      "Joueur 2 : Z Q S D, Espace pour utiliser l'objet",
                      "Menus : flèches, Entrée pour valider, Échap"]:
            ligne(texte, x, y)
            y += 26

        y = titre("Terrains", x, y + 20)
        for terrain, texte in [(Road(), "Route : traction et grip élevés"),
                               (Herbe(), "Herbe : plus faibles que la route"),
                               (Terre(), "Terre : plus faibles que l'herbe"),
                               (Glace(), "Glace : traction et grip très faibles"),
                               (Vide(), "Vide : réapparition au dernier checkpoint")]:
            case = pygame.Rect(x, y, icone, icone)
            pygame.draw.rect(self.screen, terrain.color, case)
            pygame.draw.rect(self.screen, COLOR_PANEL_BORDER, case, 1)
            ligne(texte, x + icone + 12, y + 2)
            y += 32

        y = titre("Autres", x, y + 20)
        for texte in [f"Aspiration : suivre l'adversaire, vitesse max x{ASPIRATION_BONUS}",
                      "Collisions : les voitures rebondissent",
                      "Course : 3 tours, checkpoints dans l'ordre",
                      "Un seul objet à la fois par joueur"]:
            ligne(texte, x, y)
            y += 26

        x = WINDOW_WIDTH // 2 + 28
        y = titre("Cases spéciales", x, 90)
        for lettre, texte in [("B", "Boost : vitesse +3"),
                              ("?", "Bloc cadeau : donne un objet au hasard"),
                              ("C", "Checkpoint : à franchir dans l'ordre"),
                              ("L", "Ligne d'arrivée : valide un tour"),
                              ("1", "Départ du joueur 1 (ou 2)")]:
            case = pygame.Rect(x, y, icone, icone)
            pygame.draw.rect(self.screen, couleur_route, case)
            self._texte_centre(lettre, self.font_petite, (255, 255, 255), *case.center)
            ligne(texte, x + icone + 12, y + 2)
            y += 32

        y = titre("Objets", x, y + 20)
        for nom, texte in [("Champignon", "Champignon : vitesse max augmenté pendant 1.4s "),
                           ("Banane", "Banane : posée derrière, fait déraper"),
                           ("Bombe", "Bombe : explose après 3 s ou au contact"),
                           ("Etoile", "Étoile : invincible pendant 10 s"),
                           ("Carapace", "Carapace bleue : vise l'adversaire")]:
            centre = (x + icone // 2, y + icone // 2)
            if nom == "Banane":
                pygame.draw.circle(self.screen, (255, 220, 0), centre, 8)
            elif nom == "Bombe":
                pygame.draw.circle(self.screen, (220, 40, 40), centre, 10)
                pygame.draw.circle(self.screen, (0, 0, 0), centre, 10, 2)
            ligne(texte, x + icone + 12, y + 2)
            y += 32

        self._texte_centre("Échap : retour au menu", self.font_petite, COLOR_PANEL_BORDER,
                           cx, WINDOW_HEIGHT - 25)

    def draw_compte_rebours(self, model) -> None:
        """Affiche le compte à rebours au centre de l'écran.
        
        Args:
            model (GameModel): Le modèle du jeu contenant l'instant du départ du compte à rebours.
        """

        if model.debut_compte_a_rebours is None:
            return  #
        
        temps_ecoule = time.monotonic() - model.debut_compte_a_rebours

        if temps_ecoule < 3:
            texte = str(3 - int(temps_ecoule))  #affiche 3 2 ou 1
            couleur = (255, 220, 0)

        elif temps_ecoule < 4:
            texte = "GO !"
            couleur = (0, 255, 0)

        else:
            return #départ lancé

        x = self.screen.get_width() // 2
        y = self.screen.get_height() // 2
        self._texte_centre(texte,self.font_compte_rebours,couleur,x,y)

    def draw_compte_rebours_etoile(self,model):
        """Affiche le temps de l'invicibilite restant de l'étoile pour le joueur qui l'utilise.
            Args:
                model (GameModel): Le modèle du jeu contenant les étoiles actives et leurs instants d'expiration.
        """
        for voiture,y in [(model.car, 10), (model.car2, 40)]:
            if voiture in model.temps_etoiles:
                temps_restant = model.temps_etoiles[voiture] - time.monotonic()
                if temps_restant > 0:
                    texte = self.font.render(f"Étoile : {temps_restant:.1f}s", True, (255, 220, 0))
                    self.screen.blit(texte, (300, y))