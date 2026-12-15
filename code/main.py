import pygame, sys
from settings import *
from start_screen import StartScreen  # Assuming you name this file menu.py
from game_over import GameOverScreen
from settings import *  # Make sure your constants are available

screen = pygame.display.set_mode((WIDTH, HEIGHT))


def show_loading_screen(screen, message="Loading..."):
    screen.fill((0, 0, 0))  # Black background
    font = pygame.font.Font(UI_FONT, 50)
    loading_text = font.render(message, True, TEXT_COLOR)
    text_rect = loading_text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    screen.blit(loading_text, text_rect)
    pygame.display.flip()

def show_transition_screen(screen):
    transition_surface = pygame.Surface((WIDTH, HEIGHT))
    transition_surface.fill((0, 0, 0))
    font = pygame.font.Font(UI_FONT, 40)
    text = font.render("Entering the world...", True, TEXT_COLOR)
    text_rect = text.get_rect(center=(WIDTH // 2, HEIGHT // 2))
    alpha = 0
    for _ in range(30):  # Smooth fade-in animation
        transition_surface.set_alpha(alpha)
        screen.fill((0, 0, 0))
        screen.blit(transition_surface, (0, 0))
        screen.blit(text, text_rect)
        pygame.display.flip()
        alpha += 8
        pygame.time.delay(30)

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Fractured-Heart")
    icon = pygame.image.load("../graphics/monsters/bamboo/idle/0.png")
    pygame.display.set_icon(icon)
    clock = pygame.time.Clock()

    show_loading_screen(screen)

    # Sound setup
    main_sound = pygame.mixer.Sound('../audio/main.ogg')
    main_sound.set_volume(0.5)
    main_sound.play(loops=-1)

    # Main menu setup
    menu = StartScreen(screen)
    in_menu = True
    game_mode = None  # Set to "endless" once chosen

    while in_menu:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            result = menu.handle_input(event)
            if result == "endless":
                game_mode = result
                in_menu = False
            elif result == "quit":
                pygame.quit()
                sys.exit()

        menu.display()
        pygame.display.flip()
        clock.tick(FPS)

    if game_mode:
        show_transition_screen(screen)

        from level import Level as LevelClassic
        level = LevelClassic()


        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_u:
                        level.toggle_menu()

            screen.fill(WATER_COLOR)
            level.run()
            pygame.display.update()
            clock.tick(FPS)

            # Game over check
            if level.player.health <= 0:
                game_over = GameOverScreen(screen, level)
                in_game_over = True
                while in_game_over:
                    for event in pygame.event.get():
                        if event.type == pygame.QUIT:
                            pygame.quit()
                            sys.exit()
                        result = game_over.handle_input(event)
                        if result == "restart":
                            show_transition_screen(screen)
                            from level import Level as LevelClassic
                            level = LevelClassic()
                            in_game_over = False
                        elif result == "quit":
                            pygame.quit()
                            sys.exit()
                    game_over.display()
                    pygame.display.flip()
                    clock.tick(FPS)

if __name__ == "__main__":
    main()
