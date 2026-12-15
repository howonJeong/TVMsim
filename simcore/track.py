from dataclasses import dataclass
from enum import Enum

@dataclass
class Block:
    id: str
    length: int
    occupied: bool = False
    next: str | None = None
    prev: str | None = None
    switch_id: str | None = None

    def __str__(self) -> str :
        return f"[{self.id}{'*' if self.occupied else ''}-{self.length}m]"


class SwitchDir(Enum):
    NORMAL = "NORMAL"    # 정위
    REVERSE = "REVERSE"  # 반위


@dataclass
class Switch:
    id: str
    block: str
    normal_next: str
    reverse_next: str
    direction: SwitchDir = SwitchDir.NORMAL  #정위
    locked: bool = False

    def __post_init__(self):
        if isinstance(self.direction, str):
            self.direction = SwitchDir(self.direction)

class LinkedTrack:
    def __init__(self, data):
        self.block_dict: dict[str, Block] = {}
        self.switch_dict: dict[str, Switch] = {}
        self.head: list[str] =[]

        for block in data["blocks"]:
            self.block_dict[block['id']] = Block(**block)
        for switch in data["switches"]:
            self.switch_dict[switch['id']] = Switch(**switch)
        
        self._validate_switches()

        for switch in self.switch_dict.values():
            self.block_dict[switch.block].switch_id = switch.id

        self.connect_track()

        for block in self.block_dict.values():
            if block.prev is None:
                self.head.append(block.id) #시작점 여러개 상황?

    def _validate_switches(self):
        for switch in self.switch_dict.values():
            if switch.block not in self.block_dict : 
                raise ValueError(f"{switch.id}: 놓인 블록 '{switch.block}'이 없음")            
            if switch.normal_next not in self.block_dict : 
                raise ValueError(f"{switch.id}: 정위 블록 대상 '{switch.normal_next}'이 없음")  
            if switch.reverse_next not in self.block_dict : 
                raise ValueError(f"{switch.id}: 반위 블록 대상 '{switch.reverse_next}'이 없음") 
            if switch.normal_next != self.block_dict[switch.block].next: 
                raise ValueError(f"분기기 상 정위 위치 '{switch.normal_next}' 포함 블록'{switch.block}' next가 동일하지 않음")  
                    
    def connect_track(self):
        for block in self.block_dict.values():
            if block.next is not None:
                self.block_dict[block.next].prev = block.id 
        #반위
        for switch in self.switch_dict.values():
            self.block_dict[switch.reverse_next].prev = switch.block

    def next_block(self, block_id: str, overrides: dict[str, SwitchDir] | None = None) -> str | None:
        if self.block_dict[block_id].switch_id is None: #일반 블록일 때
            return self.block_dict[block_id].next
        else: #분기기일때
            cur_switch = self.switch_dict[self.block_dict[block_id].switch_id]
            if overrides is not None and self.block_dict[block_id].switch_id in overrides:
                target_dir = overrides[cur_switch.id]
            else:
                target_dir = cur_switch.direction     
            if target_dir is SwitchDir.REVERSE:
                return cur_switch.reverse_next
            else:
                return cur_switch.normal_next

    def _render_from(self, block:str, single_line:list=">>") -> list[str]:
        cur_block = self.block_dict[block]
        if cur_block.next is None and cur_block.switch_id is None: #None이 없는 - cycle - 추후 검사로 확장
            return [single_line + str(cur_block)]
        if cur_block.switch_id is None: 
            return self._render_from(cur_block.next, single_line + str(cur_block))
        else: #스위치 포함 블록이라면?
            cur_switch = self.switch_dict[cur_block.switch_id]
            if cur_switch.direction is SwitchDir.NORMAL:
                normal_str = '=N='
                reverse_str = '-R-'
            else:
                normal_str = '-N-'
                reverse_str = '=R='
            normal = self._render_from(cur_switch.normal_next, single_line + str(cur_block) + '-' + normal_str)
            reverse_indent = len(single_line)+len(str(cur_block))-1
            normal = normal[:1] + [line[:reverse_indent] + "|" + line[reverse_indent+1:] for line in normal[1:]]
            reverse = self._render_from(cur_switch.reverse_next, ' '*(reverse_indent)+'\\'+reverse_str)       
            return normal + reverse
        
    def __str__(self) -> str:
        ret_str = []
        for cur in self.head:
            ret_str.extend(self._render_from(cur))
        return  '\n'.join(ret_str)
