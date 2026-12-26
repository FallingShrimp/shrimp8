import asyncio

import pygame

from drivers.input.pygame import TYPE_STATE, SimulatorInput, trigger
from drivers.renderer.simulator import MONO_HLSB, SimulatorRenderer
from shrimp8 import (
    BaseComponent,
    CameraComponent,
    Input,
    MatrixTexture,
    Node,
    SceneTree,
    Screen,
    Shrimp8,
    SpriteComponent,
)

pygame.init()
screen = pygame.display.set_mode((128, 64))
pygame.display.set_caption("test")


class MoveComponent(BaseComponent):
    def prepare(self):
        print("hello world")

    def tick(self, delta: float):
        direct = shrimp.input.getVector("mu", "md", "ml", "mr")
        self.node.position += direct * delta * 100
        if len(direct) > 0:
            self.node.rotation = direct.angle()


world = Node()
player = (
    Node()
    .addComponent(
        SpriteComponent(
            texture=MatrixTexture(
                matrix=[
                    [1, 0, 0, 0, 0, 0, 1],
                    [1, 1, 1, 0, 0, 0, 1],
                    [1, 1, 1, 1, 1, 0, 1],
                    [1, 1, 1, 0, 0, 0, 1],
                    [1, 0, 0, 0, 0, 0, 1],
                ],
            ),
        )
    )
    .addComponent(MoveComponent())
)
world.addChild(player)
world.addChild(Node().addComponent(CameraComponent().setCurrent()))
shrimp = Shrimp8(
    screen=Screen(driver=SimulatorRenderer(128, 64, MONO_HLSB, screen)),
    input=Input(
        driver=SimulatorInput(
            triggers=[
                trigger(action="mu", type=TYPE_STATE, key=pygame.K_w),
                trigger(action="md", type=TYPE_STATE, key=pygame.K_s),
                trigger(action="ml", type=TYPE_STATE, key=pygame.K_a),
                trigger(action="mr", type=TYPE_STATE, key=pygame.K_d),
            ]
        ),
        actions=["mu", "md", "ml", "mr"],
    ),
    scene=SceneTree(world),
)


@shrimp.onFrameHead.subscribe
def _(s, *data) -> None:
    shrimp.input.call(s, *data)


async def main():
    await shrimp.run()
    pygame.quit()


asyncio.run(main())
