import pygame
from .track import LinkedTrack, SwitchDir
from .interlock import Interlocking

CELL_W = 80
ROW_H = 60
MARGIN = 40
GAP = 5

COLOR_FREE = (120, 120, 120)
COLOR_FREE_TEXT = (200, 200, 200)
COLOR_ROUTE_ENABLED = (60, 200, 90)

COLOR_OCCUPIED = (220, 60, 60)

COLOR_LINK_INACTIVE = (60, 60, 60)
COLOR_LINK_ACTIVE = (120, 120, 120)
COLOR_SWITCH_FREE = (110, 110, 110)
COLOR_SWITCH_LOCKED = (240, 200, 60)

COLOR_SIGNAL_RED = (255, 70, 70)
COLOR_SIGNAL_GREEN = (70, 230, 110)

COLOR_HUD_FAIL = (220, 60, 60)
COLOR_HUD_GOOD = (70, 230, 110)
class Renderer:
    def __init__(self, track: LinkedTrack, interlocking: Interlocking | None = None):
        self.track = track
        self.interlocking = interlocking
        self.layout: dict[str, tuple[int, int]] = {}
        self.text: dict[str, pygame.Surface] = {}
        pygame.font.init()
        self.font = pygame.font.SysFont("menlo", 14)
        self.hudfont = pygame.font.SysFont("applesdgothicneo", 14)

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

    def draw(self, screen, last_result):
        route_blocks = self._active_route_blocks()
        self._draw_blocks(screen, route_blocks)
        self._draw_switches(screen, route_blocks)
        self._draw_signals(screen)
        self._draw_hud(screen, last_result)

    def _active_route_blocks(self) -> set[str]:
        if self.interlocking is None:
            return set()
        ret = set()
        for route_id in self.interlocking.active_routes:
            for block in self.interlocking.routes[route_id].blocks:
                ret.add(block)
        return ret
    
    def _draw_blocks(self, screen: pygame.Surface, route_blocks: set[str]):
        for block_id, (col, row) in self.layout.items(): #일반선
            x, y = self._to_pixel(col, row)
            block = self.track.block_dict[block_id]

            if block.occupied:
                color = COLOR_OCCUPIED 
            elif block_id in route_blocks:
                color = COLOR_ROUTE_ENABLED 
            else:
                color = COLOR_FREE

            pygame.draw.line(screen, color, (x, y), (x+CELL_W-GAP, y), 5)
            rect = self.text[block_id].get_rect(center=(x+(CELL_W-GAP)/2, y-12))
            screen.blit(self.text[block_id], rect)

    def _draw_switches(self, screen: pygame.Surface, route_blocks: set[str]):
        for switch in self.track.switch_dict.values():
            start_x, start_y = self._to_pixel(*self.layout[switch.block])
            end_x, end_y = self._to_pixel(*self.layout[switch.reverse_next])
            if switch.block in route_blocks and switch.reverse_next in route_blocks:
                color = COLOR_ROUTE_ENABLED
            else:
                color = COLOR_LINK_ACTIVE
            if switch.direction is SwitchDir.REVERSE:
                pygame.draw.line(screen, color, (start_x+CELL_W-GAP, start_y), (end_x, end_y), 5) 
            else:
                pygame.draw.line(screen, COLOR_LINK_INACTIVE, (start_x+CELL_W-GAP, start_y), (end_x, end_y), 5) 

            if switch.locked:
                rect = pygame.Rect(0, 0, 8, 8) 
                rect.center = (start_x + CELL_W - GAP, start_y)
                pygame.draw.rect(screen, COLOR_SWITCH_LOCKED, rect)
            else:
                rect = pygame.Rect(0, 0, 8, 8) 
                rect.center = (start_x + CELL_W - GAP, start_y)
                pygame.draw.rect(screen, COLOR_SWITCH_FREE, rect, 1)

    def _draw_signals(self, screen: pygame.Surface):
        if self.interlocking is None:
            return
        for signal in self.interlocking.signals.values():
            x, y = self._to_pixel(*self.layout[signal.block])
            if any(signal.id == self.interlocking.routes[route_id].signal for route_id in self.interlocking.active_routes):
                color = COLOR_SIGNAL_GREEN
            else:
                color = COLOR_SIGNAL_RED
            pygame.draw.circle(screen, color, (x + CELL_W - GAP, y + 12), 5)

    def _draw_hud(self, screen: pygame.Surface, last_result: tuple[bool,str] | None):
        texts: list[pygame.Surface] = []
        active_routes_str: str = "Active Routes: "
        if self.interlocking is not None:
            active_routes_str += ", ".join(sorted(self.interlocking.active_routes))
            texts.append(self.hudfont.render(active_routes_str, True, COLOR_HUD_GOOD))
        if last_result is not None:
            ok, message = last_result
            color = COLOR_HUD_GOOD if ok else COLOR_HUD_FAIL
            texts.append(self.hudfont.render(message, True, color))
        for i, text in enumerate(texts):
            rect = text.get_rect(bottomleft=(MARGIN, screen.get_height() - MARGIN - i*self.font.get_linesize()))
            screen.blit(text, rect) 