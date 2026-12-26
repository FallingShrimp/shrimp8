import asyncio
import os
import random
import sys
from math import pi

import pygame

sys.path.append(os.getcwd())

from drivers.input.pygame import TYPE_STATE, SimulatorInput, trigger
from drivers.renderer.simulator import MONO_HLSB, SimulatorRenderer
from shrimp8 import (
    BaseComponent,
    CameraComponent,
    ClockFlag,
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
    def prepare(self):
        self.attackClock = ClockFlag(0.5)

    def tick(self, delta: float):
        direct = engine.input.getVector("mu", "md", "ml", "mr")
        self.node.position += direct * delta * 25
        if len(direct) > 0:
            self.node.rotation = direct.angle()
        if engine.input.actions["atk"].pressed and self.attackClock.flag():
            world.addChild(
                Node()
                .addComponent(
                    SpriteComponent(
                        texture=MatrixTexture.loadFile(
                            "example/assets/droplet.txt", "*"
                        )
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


class DropletComponent(BaseComponent):
    def tick(self, delta: float):
        self.node.position += Vec2.fromAngle(self.node.rotation) * delta * 50
        if abs(self.node.position.x) > 100 or abs(self.node.position.y) > 100:
            self.node.free()


class EnemyComponent(BaseComponent):
    def tick(self, delta: float):
        self.node.position += (
            (player.position - self.node.position).normalized() * delta * 10
        )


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
for i in range(10):
    world.addChild(
        Node()
        .addComponent(
            InitComponent(
                position=Vec2.fromAngle(random.uniform(-1, 1) * 2 * pi) * 100,
                rotation=0,
                scale=Vec2(1, 1),
            )
        )
        .addComponent(
            SpriteComponent(
                texture=MatrixTexture.loadFile("example/assets/enemy.txt", "*")
            )
        )
        .addComponent(EnemyComponent())
    )
engine = Shrimp8(
    screen=Screen(driver=SimulatorRenderer(128, 64, MONO_HLSB, screen)),
    input=Input(
        driver=SimulatorInput(
            triggers=[
                trigger(action="mu", type=TYPE_STATE, key=pygame.K_w),
                trigger(action="md", type=TYPE_STATE, key=pygame.K_s),
                trigger(action="ml", type=TYPE_STATE, key=pygame.K_a),
                trigger(action="mr", type=TYPE_STATE, key=pygame.K_d),
                trigger(action="atk", type=TYPE_STATE, key=pygame.K_SPACE),
            ]
        ),
        actions=["mu", "md", "ml", "mr", "atk"],
    ),
    scene=SceneTree(world),
)


@engine.onFrameHead.subscribe
def _(_, *data) -> None:
    engine.input.call(engine, *data)


async def main():
    await engine.run()
    pygame.quit()


asyncio.run(main())
