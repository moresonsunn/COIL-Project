# Everyone is gonna to work in a separate branch, so we don't have to worry about conflicts. Also everyone will have create his own folder in this project.

# How to import ur files / modules
# You can import your files by using the relative path to the file.
# For example, if you have a file called my_module.py in a folder called my_folder you can import it like this:
# from my_folder.my_module import my_function
# So basically this main.py file is gonna to be our entry point for the project. We will import all the modules from the other folders and run them from here.
import sys
import pygame

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60
WINDOW_TITLE = "Rogue-Lite"
BG_COLOR = (30, 30, 30)


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption(WINDOW_TITLE)
    clock = pygame.time.Clock()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False

        screen.fill(BG_COLOR)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()