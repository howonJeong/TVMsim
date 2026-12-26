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
        self.active_routes: set[str] = set()

        for route in data["routes"]:
            self.routes[route["id"]] = Route(**route) #전체 연동도표
        for signal in data["signals"]:
            self.signals[signal["id"]] = Signal(**signal)

        self._validate_routes() #연동도표 유효성 검사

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

    def request_route(self, requested_route_id: str):
        if requested_route_id not in self.routes: #타당성
            return  (False, f"{requested_route_id}: 없는 진로") #결과 시각화는 Main.py에서
        if requested_route_id in self.active_routes:
            return  (False, f"{requested_route_id}: 이미 설정된 진로")
        for block in self.routes[requested_route_id].blocks:
            if self.whole_line.block_dict[block].occupied:
                return (False, f"{block} 블록이 점유!")

        requested_block_set = set(self.routes[requested_route_id].blocks)
        
        for active_route_id in self.active_routes: #충돌 진로
            active_block_set = set(self.routes[active_route_id].blocks)    
            overlap = active_block_set&requested_block_set
            if overlap:
                return (False, f"요청된 {requested_route_id} 루트는 활성화된 {overlap} 블록들과 겹침")
            
            active_switches = self.routes[active_route_id].switches
            for requested_switch_id, requested_direction in self.routes[requested_route_id].switches.items():
                if requested_switch_id in active_switches and active_switches[requested_switch_id] is not requested_direction:
                    return (False, f"설정된 루트 {active_route_id}에서 {requested_switch_id} 분기기를 {active_switches[requested_switch_id].name}로 사용중. 요청: {requested_direction.name}")

        for requested_switch_id, requested_switch_direction in self.routes[requested_route_id].switches.items(): #최종 : 분기기 전환 가능 여부
            on_track_switch = self.whole_line.switch_dict[requested_switch_id]
            if on_track_switch.direction is not requested_switch_direction:
                if on_track_switch.locked:
                    return (False, f"진로 {requested_route_id} 상의 분기기 {requested_switch_id}는 잠겨 있어 전환 불가")
                if self.whole_line.block_dict[on_track_switch.block].occupied:
                    return (False, f"진로 {requested_route_id} 상의 분기기 {requested_switch_id}는 점유 중으로 전환 불가")

        self.active_routes.add(requested_route_id)
        for requested_switch_id, requested_switch_direction in self.routes[requested_route_id].switches.items():
            self.whole_line.switch_dict[requested_switch_id].direction = requested_switch_direction
            self.whole_line.switch_dict[requested_switch_id].locked = True
        return (True, f"진로 {requested_route_id} 추가 성공")

    def cancel_route(self, cancel_route_id: str):
        if cancel_route_id not in self.active_routes:
            return (False, f"진로 {cancel_route_id}는 활성화된 연동 도표에 없습니다")
        self.active_routes.remove(cancel_route_id)
        for switch_id in self.routes[cancel_route_id].switches:
            self.whole_line.switch_dict[switch_id].locked = False
        return (True, f"진로 {cancel_route_id} 삭제 성공")
    #근데 나중에 같은 분기기 사용하는 2개 이상 루트 허용하면 무작정 풀어버리면 안됨 -> 추후 해결