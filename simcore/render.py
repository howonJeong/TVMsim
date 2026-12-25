import pygame
from .track import LinkedTrack, SwitchDir
from .interlock import Interlocking

CELL_W = 80
ROW_H = 60
MARGIN = 40
GAP = 5
COLOR_FREE = (120, 120, 120)
COLOR_OCCUPIED = (220, 60, 60)
COLOR_FREE_TEXT = (200, 200, 200)
COLOR_LINK_INACTIVE = (60, 60, 60)
COLOR_LINK_ACTIVE = (120, 120, 120)
class Renderer:
    def __init__(self, track: LinkedTrack, interlocking: Interlocking | None = None):
        self.track = track
        self.interlocking = interlocking
        self.layout: dict[str, tuple[int, int]] = {}
        self.text: dict[str, pygame.surface] = {}
        pygame.font.init()
        self.font = pygame.font.SysFont("menlo", 14)

        next_row = 0
        for head_each in self.track.head:
            next_row += self._layout_from(head_each, 0, next_row) 
        print(self.layout)

    def _layout_from(self, block_id: str | None, col: int, row: int) -> int:
        cur = block_id
        if cur is None: #끝블록
            return 1
        self.layout[cur] = (col, row)
        self.text[cur] = self.font.render(cur, True, COLOR_FREE_TEXT)
        cur_switch = self.track.block_dict[cur].switch_id

        if cur_switch is None: #일반 블록
            return self._layout_from(self.track.block_dict[cur].next, col+1, row)
        else: #분기기
            normal_rows = self._layout_from(self.track.switch_dict[cur_switch].normal_next, col+1, row)
            return  normal_rows + self._layout_from(self.track.switch_dict[cur_switch].reverse_next, col+1, row+normal_rows)
        
    def _to_pixel(self, col: int, row: int) -> tuple[int, int]:
        return (MARGIN + CELL_W * col, MARGIN + ROW_H * row)
    
    def draw(self, screen: pygame.Surface):
        for block_id, (col, row) in self.layout.items(): #일반선
            x, y = self._to_pixel(col, row)
            block = self.track.block_dict[block_id]
            color = COLOR_OCCUPIED if block.occupied else COLOR_FREE
            pygame.draw.line(screen, color, (x, y), (x+CELL_W-GAP, y), 5)
            rect = self.text[block_id].get_rect(center=(x+(CELL_W-GAP)/2, y-12))
            screen.blit(self.text[block_id], rect)

        for switch in self.track.switch_dict.values():
            start_x, start_y = self._to_pixel(*self.layout[switch.block])
            end_x, end_y = self._to_pixel(*self.layout[switch.reverse_next])
            if switch.direction is SwitchDir.REVERSE:
                pygame.draw.line(screen, COLOR_LINK_ACTIVE, (start_x+CELL_W-GAP, start_y), (end_x, end_y), 5) 
            else:
                pygame.draw.line(screen, COLOR_LINK_INACTIVE, (start_x+CELL_W-GAP, start_y), (end_x, end_y), 5) 
            