from math import ceil

from shrimp8 import BaseTexture, MatrixTexture

TEXTURE_PLAYER = MatrixTexture.loadFile("example/assets/shrimp.txt", "*")
TEXTURE_ENEMY = MatrixTexture.loadFile("example/assets/enemy.txt", "*")
TEXTURE_DROPLET = MatrixTexture.loadFile("example/assets/droplet.txt", "*")


class ProgressBarTexture(BaseTexture):
    def __init__(self, progress: float = 1, width: int = 10) -> None:
        self.w = width
        self.progress = progress

    def points(self) -> list[list[int]]:
        fg = ceil(self.w * self.progress)
        bg = self.w - fg
        return [
            [1 for _ in range(self.w + 2)],
            [1, *[1] * fg, *[0] * bg, 1],
            [1 for _ in range(self.w + 2)],
        ]
