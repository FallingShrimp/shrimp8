import asyncio

import pygame

from drivers.simulator import RGB565, Simulator
from shrimp8 import MatrixTexture, Node, SceneTree, Screen, Shrimp8, Sprite

pygame.init()
screen = pygame.display.set_mode((128, 160))
pygame.display.set_caption("test")
sim = Simulator(128, 160, RGB565, screen)
world = Node()
player = Sprite(
    texture=MatrixTexture(
        matrix=[
            [1, 0, 0, 0, 0],
            [1, 1, 1, 0, 0],
            [1, 1, 1, 1, 1],
            [1, 1, 1, 0, 0],
            [1, 0, 0, 0, 0],
        ],
    ),
)
world.addChild(player)
shrimp = Shrimp8(
    screen=Screen(driver=sim),
    scene=SceneTree(world),
)


async def main():
    await shrimp.loop()
    pygame.quit()


asyncio.run(main())
