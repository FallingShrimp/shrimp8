import pygame
from pygame.event import Event

from shrimp8 import Input, InputDriver

TYPE_SIGNAL = 0
TYPE_STATE = 1

Trigger = tuple[str, int, int, int]
ParseResult = tuple[bool, tuple | None]


def trigger(action: str, type: int, key: int = 0, event: int = 0) -> Trigger:
    return (action, type, key, event)


class SimulatorInput(InputDriver):
    def __init__(self, triggers: list[Trigger]) -> None:
        self.triggers = triggers

    def parse(self, input: Input, *data) -> dict[str, ParseResult]:
        result: dict[str, ParseResult] = {}
        keys = pygame.key.get_pressed()
        for action, type, key, e in self.triggers:
            for event in data[0]:
                event: Event
                print(event)
                if event.type == pygame.QUIT:
                    input.shrimp.running = False
                    break
                else:
                    closeAction = action.startswith("!")
                    if closeAction:
                        action = action[1:]
                    if type == TYPE_STATE:
                        result[action] = (keys[key], None)
                    elif type == TYPE_SIGNAL and event.type == e:
                        result[action] = (not closeAction, None)
        return result
