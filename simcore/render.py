import pygame
from .track import LinkedTrack
from .interlock import Interlocking

CELL_W = 80
ROW_H = 60
MARGIN = 40
GAP = 5
COLOR_FREE = (120, 120, 120)
COLOR_OCCUPIED = (220, 60, 60)

class Renderer:
    def __init__(self, track: LinkedTrack, interlocking: Interlocking | None = None):
        self.track = track
        self.interlocking = interlocking
        self.layout: dict[str, tuple[int, int]] = {} # 블록 id, 칸, 줄

        next_row = 0
        for head_each in self.track.head:
            next_row += self._layout_from(head_each, 0, next_row) 
        print(self.layout)

    def _layout_from(self, block_id: str, col: int, row: int) -> int:
        cur = block_id
        while cur is not None:
            self.layout[cur] = (col, row)
            col += 1
            cur = self.track.block_dict[cur].next
        return 1

    def _to_pixel(self, col: int, row: int) -> tuple[int, int]:
        return (MARGIN + CELL_W * col, MARGIN + ROW_H * row)
    
    def draw(self, screen: pygame.Surface):
        for block_id, (col, row) in self.layout.items():
            x, y = self._to_pixel(col, row)
            block = self.track.block_dict[block_id]
            color = COLOR_OCCUPIED if block.occupied else COLOR_FREE
            pygame.draw.line(screen, color, (x, y), (x+CELL_W-GAP, y), 5)