import asyncio
import time

try:
    from framebuf import FrameBuffer as F

    FrameBuffer = F
except ImportError:

    class FB:
        pass

    FrameBuffer: type["F"] = FB  # type: ignore
try:
    from collections.abc import Generator
except ImportError:
    pass

Vec2 = tuple[int, int]
Matrix2 = list[list[int]]

TICKMODE_TICKABLE = 0
TICKMODE_INHERIT = 1
TICKMODE_ALWAYS = 2
TICKMODE_NEVER = 3

import sys

if sys.implementation.name == "micropython":
    stamp = lambda: time.ticks_us()
    diff = lambda start, end: time.ticks_diff(end, start)
else:
    stamp = lambda: time.time_ns() / 1000
    diff = lambda start, end: end - start


class BaseTexture:
    def points(self) -> Matrix2:
        return []

    def getSize(self) -> Vec2:
        txt = self.points()
        w = max(len(line) for line in txt)
        h = len(txt)
        return (w, h)


class MatrixTexture(BaseTexture):
    def __init__(self, matrix: Matrix2) -> None:
        self.matrix = matrix

    def points(self) -> Matrix2:
        return self.matrix


class Node:
    def __init__(self) -> None:
        self.children: list[Node] = []
        self.parent: Node | None = None
        self.position: Vec2 = (0, 0)
        self.tickMode = TICKMODE_INHERIT

    def prepare(self):
        pass

    def tick(self, delta: float):
        pass

    def addChild(self, child: "Node"):
        if child.parent is not None:
            raise (
                ValueError(
                    "The node already has a parent.",
                )
            )
        child.parent = self
        self.children.append(child)
        return self

    def walk(self, beforeChildren: bool = False) -> "Generator[Node]":
        if beforeChildren:
            yield self
        for child in self.children:
            yield from child.walk(beforeChildren)
        if not beforeChildren:
            yield self


class Renderable(Node):
    def render(self, screen: "Screen") -> BaseTexture | None:
        return None


class Sprite(Renderable):
    def __init__(self, texture: BaseTexture) -> None:
        super().__init__()
        self.texture = texture

    def render(self, screen: "Screen") -> BaseTexture | None:
        return self.texture


class ScreenDriver(FrameBuffer):
    def drawCall(self):
        pass


class Screen:
    def __init__(
        self,
        driver: ScreenDriver,
        screenSize: Vec2 = (128, 64),
        tickRate: float = 60,
    ) -> None:
        self.driver = driver
        self.screenSize = screenSize
        self.tickRate = tickRate

    def drawTexture(self, txt: BaseTexture):
        image = txt.points()
        w, h = txt.getSize()
        for li in range(h):
            line = image[li]
            for ci in range(w):
                if ci >= len(line):
                    break
                color = line[ci]
                self.driver.pixel(ci, li, color)


class SceneTree:
    def __init__(self, root: Node) -> None:
        self.root = root


class Shrimp8:
    def __init__(
        self,
        screen: Screen,
        scene: SceneTree | None = None,
    ) -> None:
        self.scene = scene
        self.screen = screen
        self.running = True

    async def loop(self):
        self.running = True
        timeAnchor = stamp()
        while True:
            await asyncio.sleep(1.0 / self.screen.tickRate)
            if self.running:
                delta = diff(stamp(), timeAnchor)
                timeAnchor = stamp()
                self.tick(delta)
            self.redraw()
            self.screen.driver.drawCall()

    def tick(self, delta: float):
        if self.scene is None:
            return
        for node in self.scene.root.walk():
            node.tick(delta)

    def redraw(self):
        self.screen.driver.fill(0)
        if self.scene is None:
            return
        for node in self.scene.root.walk(True):
            if isinstance(node, Renderable):
                txt = node.render(self.screen)
                if txt is not None:
                    self.screen.drawTexture(txt)
