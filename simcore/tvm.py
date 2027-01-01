from .track import LinkedTrack
from .interlock import Interlocking

TVMCODE: dict[int, int] = {1:0, 2:80, 3:170, 4:230, 5:270, 6:300}

class TVM:
    def __init__(self, whole_line, interlocking):
        self.whole_line: LinkedTrack = whole_line
        self.interlocking: Interlocking = interlocking
        self.block_to_signal: dict[str, str]= {signal.block:signal.id for signal in self.interlocking.signals.values()}
    
    def _is_stop_after(self, block_id): #입력 블록의 다음 블록이 정지할 조건인가
        next_block_id = self.whole_line.next_block(block_id)
        if next_block_id is None:
            return True
        if self.whole_line.block_dict[next_block_id].occupied:
            return True
        signal_id = self.block_to_signal.get(block_id)
        if signal_id is not None and not any(signal_id == self.interlocking.routes[route_id].signal for route_id in self.interlocking.active_routes):
            return True #해당 신호 시작 진로 없음
        return False

    def compute_all(self)->dict[str,int]:
        return {block_id: self.code_of(block_id) for block_id in self.whole_line.block_dict.keys()}

    def code_of(self, block_id)->int: #TVM 핵심
        distance = self._distance_to_stop(block_id)
        return self._code_from_distance(distance)
        
    def _distance_to_stop(self, block_id)->int:
        distance = 1
        cur_block_id = block_id
        while distance < 6:
            if self._is_stop_after(cur_block_id):
                return distance
            distance += 1
            cur_block_id = self.whole_line.next_block(cur_block_id)
        return 6

    def _code_from_distance(self, distance)->int:
        return TVMCODE[distance]