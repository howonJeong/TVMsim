import yaml
import pygame
from simcore import render, track, train, interlock, tvm

def train_occpy_block(line: track.LinkedTrack, test_train: train.Train) -> list:
    train_pos_info = []
    curr = test_train.head_block_id
    remaining_length = test_train.length - test_train.head_offset
    train_pos_info.append(line.block_dict[curr].id)

    while remaining_length>0: #경계 조건
        curr=line.block_dict[curr].prev
        if curr is None:    
            break
        train_pos_info.append(line.block_dict[curr].id)
        remaining_length -= line.block_dict[curr].length

    return train_pos_info

def update_all_occupancy(line: track.LinkedTrack, train_pos_info_agg: list):
    for block in line.block_dict.values():
        block.occupied = False

    for bid in train_pos_info_agg:
        line.block_dict[bid].occupied=True

if __name__ == "__main__":
    with open('./data/Interlocking_test.yaml', 'r', encoding='utf-8') as f:
        data = yaml.safe_load(f)

    whole_line = track.LinkedTrack(data)
    print("Line Loaded - Normal")
    #print(whole_line)

    test_interlock = interlock.Interlocking(data, whole_line)
    print("Interlocking Loaded - Normal")

    test_train1 = train.Train('K101', 'A3', 500, 388)
    update_all_occupancy(whole_line, train_occpy_block(whole_line, test_train1))
    #print("Train Loaded - Normal")

    print(whole_line)

    renderer = render.Renderer(whole_line, test_interlock)
    tvm_codes = tvm.TVM(whole_line, test_interlock)
    
    pygame.init()
    screen = pygame.display.set_mode((1200, 600))
    pygame.display.set_caption("TVMsim")
    clock = pygame.time.Clock()

    running = True

    route_keys = {
        pygame.K_q: "R1",   # S1 → 1번선
        pygame.K_w: "R2",   # S1 → 2번선
        pygame.K_e: "R3",   # S1 → 3번선
        pygame.K_a: "R4",   # S2 → 유치선1
        pygame.K_s: "R5",   # S2 → 유치선2
        pygame.K_d: "R6",   # S3 → 본선 출발
    }

    last_result = None
    code_result = None

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in route_keys:
                    route_id = route_keys[event.key]
                    if event.mod & pygame.KMOD_SHIFT:
                        last_result =  test_interlock.cancel_route(route_id)   # 취소
                    else:
                        last_result = test_interlock.request_route(route_id)   # 요청
                    print(last_result)
                    code_result = tvm_codes.compute_all()
        screen.fill((15, 15, 20))
        renderer.draw(screen, last_result, code_result)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()