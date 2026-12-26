import asyncio
import os
import sys

import pygame

sys.path.append(os.getcwd())

from drivers.input.pygame import TYPE_SIGNAL, TYPE_STATE, SimulatorInput, trigger
from drivers.renderer.simulator import MONO_HLSB, SimulatorRenderer
from shrimp8 import (
    BaseComponent,
    CameraComponent,
    InitComponent,
    Input,
    MatrixTexture,
    Node,
    SceneTree,
    Screen,
    Shrimp8,
    SpriteComponent,
    Vec2,
)

pygame.init()
screen = pygame.display.set_mode((128, 64))
pygame.display.set_caption("test")


class PlayerComponent(BaseComponent):
    def tick(self, delta: float):
        direct = engine.input.getVector("mu", "md", "ml", "mr")
        self.node.position += direct * delta * 100
        if len(direct) > 0:
            self.node.rotation = direct.angle()


class DropletComponent(BaseComponent):
    def tick(self, delta: float):
        self.node.position += Vec2.fromAngle(self.node.rotation) * delta * 20


world = Node()
player = (
    Node()
    .addComponent(
        SpriteComponent(
            texture=MatrixTexture.loadFile("example/assets/shrimp.txt", "*")
        )
    )
    .addComponent(PlayerComponent())
)
world.addChild(player)
world.addChild(Node().addComponent(CameraComponent().setCurrent()))
engine = Shrimp8(
    screen=Screen(driver=SimulatorRenderer(128, 64, MONO_HLSB, screen)),
    input=Input(
        driver=SimulatorInput(
            triggers=[
                trigger(action="mu", type=TYPE_STATE, key=pygame.K_w),
                trigger(action="md", type=TYPE_STATE, key=pygame.K_s),
                trigger(action="ml", type=TYPE_STATE, key=pygame.K_a),
                trigger(action="mr", type=TYPE_STATE, key=pygame.K_d),
                trigger(action="atk", type=TYPE_SIGNAL, event=pygame.MOUSEBUTTONDOWN),
            ]
        ),
        actions=["mu", "md", "ml", "mr", "atk"],
    ),
    scene=SceneTree(world),
)


@engine.onFrameHead.subscribe
def _(_, *data) -> None:
    engine.input.call(engine, *data)


@engine.input.onPress.subscribe
def _(action, *data):
    if action == "atk":
        world.addChild(
            Node()
            .addComponent(
                SpriteComponent(
                    texture=MatrixTexture.loadFile("example/assets/droplet.txt", "*")
                )
            )
            .addComponent(
                InitComponent(
                    position=player.position,
                    rotation=player.rotation,
                    scale=Vec2(1, 1),
                )
            )
            .addComponent(DropletComponent())
        )


async def main():
    await engine.run()
    pygame.quit()


asyncio.run(main())
