from dataclasses import dataclass
from .track import SwitchDir, LinkedTrack

@dataclass
class Signal:
    id: str
    block: str

@dataclass
class Route:
    id: str
    signal: str
    switches: dict[str,SwitchDir]
    blocks: list[str]

    def __post_init__(self):
        self.switches = {switch_id: SwitchDir(switch_dir) for switch_id, switch_dir in self.switches.items()}

class Interlocking:
    def __init__(self, data, whole_line):
        self.signals: dict[str, Signal] = {}
        self.routes: dict[str, Route] = {}
        self.whole_line: LinkedTrack = whole_line

        for route in data["routes"]:
            self.routes[route["id"]] = Route(**route)
        for signal in data["signals"]:
            self.signals[signal["id"]] = Signal(**signal)

        self._validate_routes()

    def _validate_routes(self):
        for signal in self.signals.values():
            if signal.block not in self.whole_line.block_dict:
                raise ValueError(f"{signal.id}번 신호 위치한 블록 '{signal.block}' 유효하지 않음") 
        for route in self.routes.values():
            if route.signal not in self.signals:
                raise ValueError(f"{route.id}번 루트의 시작 신호 '{route.signal}' 유효하지 않음")            
            for switch in route.switches:
                if switch not in self.whole_line.switch_dict:
                    raise ValueError(f"{route.id}번 루트 상의 분기기 '{switch}' 유효하지 않음")
            #여기서부터 블록/스위치 빠진거 없는지, 루트 무결성 증명
            curr_block = self.whole_line.next_block(self.signals[route.signal].block, route.switches)
            passed_switch = set()
            for block in route.blocks:
                if block != curr_block:
                    raise ValueError(f"{route.id}번 연동도표 상 {block}이 실제 선로 상에서 {curr_block}으로 불일치")
                curr_switch = self.whole_line.block_dict[block].switch_id
                if curr_switch is not None:
                    if curr_switch not in route.switches:
                        raise ValueError(f"{route.id}번 루트 내에 {block} 분기기가 방향 미지정")
                    passed_switch.add(curr_switch)
                curr_block = self.whole_line.next_block(curr_block, route.switches)
                    
            if passed_switch != set(route.switches):
                raise ValueError(f"검사 결과 {set(route.switches)-passed_switch} 분기기가 {route.id}루트에 없습니다")
