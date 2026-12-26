import asyncio
import os
import random
import sys

sys.path.append(os.getcwd())
from math import floor, pi, radians

import pygame
from textures import TEXTURE_DROPLET, TEXTURE_ENEMY, TEXTURE_PLAYER, ProgressBarTexture

from drivers.input.pygame import TYPE_STATE, SimulatorInput, trigger
from drivers.renderer.simulator import MONO_HLSB, SimulatorRenderer
from shrimp8 import (
    BaseComponent,
    CameraComponent,
    ClockFlag,
    ColliderComponent,
    EventSubscriber,
    InitComponent,
    Input,
    Node,
    SceneTree,
    Screen,
    Shrimp8,
    SpriteComponent,
    TextTexture,
    Vec2,
    rotateTo,
)

pygame.init()
screen = pygame.display.set_mode((128, 64))
pygame.display.set_caption("test")

STANCE_PLAYER = 0
STANCE_ENEMY = 1


class PlayerComponent(BaseComponent):
    def prepare(self):
        self.attackClock = ClockFlag(0.5)

    def tick(self, delta: float):
        self.attackClock.timeScale = 1.0 + atkSpeed
        direct = engine.input.getVector("mu", "md", "ml", "mr")
        self.node.position += direct * delta * (25 + speed)
        texture = self.node.findChild("texture")
        if texture is None:
            return
        if len(direct) > 0:
            texture.rotation = direct.angle()
        if engine.input.actions["atk"].pressed and self.attackClock.flag():
            count = floor(multiShot) + int(
                random.random() < multiShot - floor(multiShot)
            )
            for i in range(count):
                self.shoot(texture.rotation)

    def shoot(self, rot: float):
        launcherHp = self.node.findComponent(HealthComponent)
        if isinstance(launcherHp, HealthComponent):
            coll = ColliderComponent(TEXTURE_DROPLET, False)
            droplet = DropletComponent(launcherHp, 10 + atk)
            world.addChild(
                Node()
                .addComponent(SpriteComponent(TEXTURE_DROPLET))
                .addComponent(
                    InitComponent(
                        position=player.position,
                        rotation=rot + random.uniform(-1, 1) * radians(offset),
                        scale=Vec2(1, 1),
                    )
                )
                .addComponent(droplet)
                .addComponent(coll)
            )

            @coll.onCollide.subscribe
            def _(collision: ColliderComponent.Collision):
                targetHp = collision.node.findComponent(HealthComponent)
                if (
                    isinstance(targetHp, HealthComponent)
                    and targetHp.stance != launcherHp.stance
                ):
                    targetHp.current -= droplet.dmg * random.uniform(0.8, 1.2)
                    if targetHp.current <= 0:
                        collision.node.free()
                        onEnemyDie.emit(collision.node, self.node)
                    droplet.penetrate -= 1
                    if droplet.penetrate <= 0:
                        droplet.node.free()


class DropletComponent(BaseComponent):
    def __init__(self, launcher: "HealthComponent", dmg: float = 10) -> None:
        super().__init__()
        self.launcher = launcher
        self.dmg = dmg
        self.penetrate = 0
        self.target: Node | None = None
        self.lifeClock = ClockFlag(3)
        if engine.scene:
            enemies = [*engine.scene.getNodesInGroup("enemy")]
            if len(enemies) > 0:
                self.target = random.choice(enemies)  # type: ignore

    def tick(self, delta: float):
        self.node.position += Vec2.fromAngle(self.node.rotation) * delta * 50
        if abs(self.node.position.x) > 100 or abs(self.node.position.y) > 100:
            self.node.free()
        if isinstance(self.target, Node) and not self.target.freed:
            self.node.rotation = rotateTo(
                self.node.rotation,
                (self.target.position - self.node.position).angle(),
                radians(trace) * delta,
            )
        if self.lifeClock.flag():
            self.node.free()


class EnemyComponent(BaseComponent):
    def prepare(self):
        self.speed = random.uniform(5, 15)

    def tick(self, delta: float):
        for component in self.node.components:
            if isinstance(component, ColliderComponent):
                component.move(
                    (player.position - self.node.position).normalized()
                    * delta
                    * self.speed
                )
                break


class HealthComponent(BaseComponent):
    def __init__(self, max: float, stance: int, oy: int = 10, width: int = 10) -> None:
        super().__init__()
        self.oy = oy
        self.width = width
        self.max = max
        self.stance = stance
        self.current = max

    def prepare(self):
        self.hp = ProgressBarTexture(1, self.width)
        self.txt = TextTexture(str(self.current))
        self.node.addChild(
            Node()
            .addComponent(
                InitComponent(
                    position=Vec2(0, self.oy),
                    rotation=0,
                    scale=Vec2(1, 1),
                )
            )
            .addComponent(SpriteComponent(self.hp))
            .addChild(
                Node()
                .addComponent(
                    InitComponent(
                        position=Vec2(0, 7),
                        rotation=0,
                        scale=Vec2(1, 1),
                    )
                )
                .addComponent(SpriteComponent(self.txt))
            )
        )

    def tick(self, delta: float):
        self.hp.progress = self.current / self.max
        self.txt.text = f"{self.current:.0f}"


onEnemyDie = EventSubscriber()


@onEnemyDie.subscribe
async def _(enemy: Node, killer: Node):
    global atk, atkSpeed, speed, multiShot, trace, level, offset
    if engine.scene and len([*engine.scene.getNodesInGroup("enemy")]) == 0:
        level += 1
        reward = random.randint(0, 4)
        rewardText = ""
        if reward == 0:
            atk += 3
            rewardText = "damage +3"
        elif reward == 1:
            atkSpeed += 0.1
            rewardText = "atk speed +10%"
        elif reward == 2:
            speed += 5
            rewardText = "move speed +5"
        elif reward == 3:
            multiShot += 0.2
            offset += 1
            rewardText = "multi shot +0.2"
        elif reward == 4:
            trace += 10
            rewardText = "trace +10"
        rogueText.text = f"LEVEL-{level}\n{rewardText}"
        await asyncio.sleep(3)
        rogueText.text = ""
        spawn(1)


atk = 0
atkSpeed = 0
speed = 0
offset = 5
multiShot = 1
trace = 0
level = 0

world = Node()
player = (
    Node()
    .addChild(Node("texture").addComponent(SpriteComponent(TEXTURE_PLAYER)))
    .addComponent(PlayerComponent())
    .addComponent(HealthComponent(100, STANCE_PLAYER, 9))
    .addComponent(ColliderComponent(TEXTURE_PLAYER, False))
)
rogueText = TextTexture("")
rogueTip = Node().addComponent(SpriteComponent(rogueText))
world.addChild(player)
world.addChild(Node().addComponent(CameraComponent().setCurrent()))
world.addChild(rogueTip)

enemySize = TEXTURE_ENEMY.getSize()
minEnemyDistance = max(enemySize.x, enemySize.y) + 1


def spawn(count: int):
    spawnPositions: list[Vec2] = []
    while len(spawnPositions) < count:
        candidate = Vec2.fromAngle(random.uniform(-1, 1) * 2 * pi) * 50
        valid = True
        for otherPosition in spawnPositions:
            if (candidate - otherPosition).length() < minEnemyDistance:
                valid = False
                break
        if valid:
            spawnPositions.append(candidate)
    for startPos in spawnPositions:
        colli = ColliderComponent(TEXTURE_ENEMY)
        world.addChild(
            Node(None, ["enemy"])
            .addComponent(
                InitComponent(
                    position=startPos,
                    rotation=0,
                    scale=Vec2(1, 1),
                )
            )
            .addComponent(SpriteComponent(TEXTURE_ENEMY))
            .addComponent(EnemyComponent())
            .addComponent(colli)
            .addComponent(HealthComponent(40 + 20 * level, STANCE_ENEMY, 8, 30))
        )

        @colli.onCollide.subscribe
        def _(collision: ColliderComponent.Collision):
            targetHp = collision.node.findComponent(HealthComponent)
            if (
                isinstance(targetHp, HealthComponent)
                and targetHp.stance == STANCE_PLAYER
            ):
                targetHp.current -= 10


spawn(1)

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
