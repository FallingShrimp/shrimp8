import pygame

from drivers.simulator import RGB565, Simulator

pygame.init()
screen = pygame.display.set_mode((128, 160))
pygame.display.set_caption("test")
sim = Simulator(128, 160, RGB565, screen)

pygame.quit()
