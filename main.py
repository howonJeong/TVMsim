import yaml
import pygame
from simcore import render, track, train, interlock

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

    test_train1 = train.Train('K101', 'A4', 700, 388)

    update_all_occupancy(whole_line, train_occpy_block(whole_line, test_train1))

    print("Train Loaded - Normal")

    print(whole_line)

    renderer = render.Renderer(whole_line, test_interlock)

    pygame.init()
    screen = pygame.display.set_mode((1200, 600))
    pygame.display.set_caption("TVMsim")
    clock = pygame.time.Clock()

    switch_keys = {
        pygame.K_1: "W1",
        pygame.K_2: "W2",
        pygame.K_3: "W3",
    }

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in switch_keys:
                    sw = whole_line.switch_dict[switch_keys[event.key]]
                    sw.direction = track.SwitchDir.REVERSE if sw.direction is track.SwitchDir.NORMAL else track.SwitchDir.NORMAL
                    print(f"{sw.id} → {sw.direction.name}")

        screen.fill((15, 15, 20))
        renderer.draw(screen)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()