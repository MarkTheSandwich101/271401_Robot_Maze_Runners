#Rat_In_The_Maze The Game
import pygame
import random
from collections import deque

# --- ตั้งค่าเริ่มต้น ---
pygame.init()
COLS, ROWS = 30, 30
CELL_SIZE = 16
WIDTH, HEIGHT = COLS * CELL_SIZE, ROWS * CELL_SIZE + 60 
FPS = 30

# โทนสี
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (100, 100, 100)
MOUSE_COLOR = (100, 150, 255)
CHEESE_COLOR = (255, 215, 0)
SMELL_COLOR = (144, 238, 144) # คืนค่าสีเขียวอ่อนให้กลิ่นชีส
RED = (255, 0, 0)
YELLOW = (255, 255, 0)

# หน้าต่างเกม
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Maze Mouse Game - Toggle Smell")
font = pygame.font.SysFont("Arial", 16) # ปรับขนาดฟอนต์ลงเล็กน้อยให้พอดีจอ

class Cell:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.walls = {'top': True, 'right': True, 'bottom': True, 'left': True}
        self.visited = False

def generate_maze():
    grid = [[Cell(x, y) for y in range(ROWS)] for x in range(COLS)]
    stack = []
    current = grid[0][0]
    current.visited = True
    
    def get_unvisited_neighbors(c):
        neighbors = []
        x, y = c.x, c.y
        if y > 0 and not grid[x][y-1].visited: neighbors.append(('top', grid[x][y-1]))
        if x < COLS-1 and not grid[x+1][y].visited: neighbors.append(('right', grid[x+1][y]))
        if y < ROWS-1 and not grid[x][y+1].visited: neighbors.append(('bottom', grid[x][y+1]))
        if x > 0 and not grid[x-1][y].visited: neighbors.append(('left', grid[x-1][y]))
        return neighbors

    while True:
        neighbors = get_unvisited_neighbors(current)
        if neighbors:
            direction, next_cell = random.choice(neighbors)
            stack.append(current)
            if direction == 'top':
                current.walls['top'] = False
                next_cell.walls['bottom'] = False
            elif direction == 'right':
                current.walls['right'] = False
                next_cell.walls['left'] = False
            elif direction == 'bottom':
                current.walls['bottom'] = False
                next_cell.walls['top'] = False
            elif direction == 'left':
                current.walls['left'] = False
                next_cell.walls['right'] = False
            
            current = next_cell
            current.visited = True
        elif stack:
            current = stack.pop()
        else:
            break
            
    return grid

def find_shortest_path(grid, start_x, start_y, target_x, target_y):
    queue = deque([(start_x, start_y)])
    came_from = {(start_x, start_y): None}
    
    while queue:
        cx, cy = queue.popleft()
        if cx == target_x and cy == target_y:
            break
            
        current_cell = grid[cx][cy]
        directions = []
        if not current_cell.walls['top']: directions.append((cx, cy-1))
        if not current_cell.walls['right']: directions.append((cx+1, cy))
        if not current_cell.walls['bottom']: directions.append((cx, cy+1))
        if not current_cell.walls['left']: directions.append((cx-1, cy))
        
        for nx, ny in directions:
            if (nx, ny) not in came_from:
                queue.append((nx, ny))
                came_from[(nx, ny)] = (cx, cy)
                
    path = []
    curr = (target_x, target_y)
    while curr != (start_x, start_y):
        path.append(curr)
        if curr in came_from:
            curr = came_from[curr]
        else:
            break
    path.reverse()
    return path

def main():
    clock = pygame.time.Clock()
    grid = generate_maze()
    
    # สถานะผู้เล่น
    mouse_x, mouse_y = 0, 0
    target_x, target_y = COLS - 1, ROWS - 1
    
    # ระบบเวลา
    TIME_LIMIT = 180
    start_ticks = pygame.time.get_ticks()
    
    # ระบบ AI, ความเร็ว และ การแสดงผล
    auto_mode = False
    move_delay = 100 
    last_move_time = pygame.time.get_ticks()
    show_smell = False # เริ่มต้นด้วยการปิดกลิ่นชีส (ซ่อนไว้)
    
    game_over = False
    game_won = False
    
    running = True
    while running:
        screen.fill(BLACK)
        current_ticks = pygame.time.get_ticks()
        
        # คำนวณเวลาถอยหลัง
        seconds_passed = (current_ticks - start_ticks) / 1000
        time_left = TIME_LIMIT - seconds_passed
        
        if time_left <= 0 and not game_won:
            time_left = 0
            game_over = True
            
        # --- รับคำสั่งจากผู้เล่น ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if event.type == pygame.KEYDOWN and not game_over and not game_won:
                # สลับโหมด AI
                if event.key == pygame.K_SPACE:
                    auto_mode = not auto_mode
                
                # เปิด/ปิด กลิ่นชีส (Toggle)
                elif event.key == pygame.K_s:
                    show_smell = not show_smell
                
                # ปรับความเร็ว AI
                elif event.key == pygame.K_EQUALS or event.key == pygame.K_PLUS:
                    move_delay = max(20, move_delay - 20)
                elif event.key == pygame.K_MINUS:
                    move_delay = min(500, move_delay + 20)

                # เดินแบบ Manual
                elif not auto_mode:
                    current_cell = grid[mouse_x][mouse_y]
                    if event.key == pygame.K_UP and not current_cell.walls['top']:
                        mouse_y -= 1
                    elif event.key == pygame.K_DOWN and not current_cell.walls['bottom']:
                        mouse_y += 1
                    elif event.key == pygame.K_LEFT and not current_cell.walls['left']:
                        mouse_x -= 1
                    elif event.key == pygame.K_RIGHT and not current_cell.walls['right']:
                        mouse_x += 1

        # AI ต้องคำนวณเส้นทางเสมอ ไม่ว่าจะแสดงผลหรือไม่
        path = []
        if not game_over and not game_won:
            path = find_shortest_path(grid, mouse_x, mouse_y, target_x, target_y)

        # --- ระบบเดินอัตโนมัติ (AI Mode) ---
        if auto_mode and not game_over and not game_won:
            if current_ticks - last_move_time > move_delay:
                if path:
                    mouse_x, mouse_y = path[0] 
                last_move_time = current_ticks

        # ตรวจสอบจุดสิ้นสุด
        if mouse_x == target_x and mouse_y == target_y:
            game_won = True

        # --- ส่วนการวาดภาพ ---
        # วาดเขาวงกต
        for x in range(COLS):
            for y in range(ROWS):
                px, py = x * CELL_SIZE, y * CELL_SIZE
                c = grid[x][y]
                if c.walls['top']: pygame.draw.line(screen, GRAY, (px, py), (px + CELL_SIZE, py), 1)
                if c.walls['right']: pygame.draw.line(screen, GRAY, (px + CELL_SIZE, py), (px + CELL_SIZE, py + CELL_SIZE), 1)
                if c.walls['bottom']: pygame.draw.line(screen, GRAY, (px, py + CELL_SIZE), (px + CELL_SIZE, py + CELL_SIZE), 1)
                if c.walls['left']: pygame.draw.line(screen, GRAY, (px, py), (px, py + CELL_SIZE), 1)

        # วาดเส้นทางกลิ่นชีส (เมื่อเปิด Toggle เท่านั้น)
        if show_smell:
            for (px, py) in path:
                center_x = px * CELL_SIZE + CELL_SIZE // 2
                center_y = py * CELL_SIZE + CELL_SIZE // 2
                pygame.draw.circle(screen, SMELL_COLOR, (center_x, center_y), 3)

        # วาดชีสและหนู
        cheese_rect = pygame.Rect(target_x * CELL_SIZE + 2, target_y * CELL_SIZE + 2, CELL_SIZE - 4, CELL_SIZE - 4)
        pygame.draw.rect(screen, CHEESE_COLOR, cheese_rect)
        mouse_rect = pygame.Rect(mouse_x * CELL_SIZE + 2, mouse_y * CELL_SIZE + 2, CELL_SIZE - 4, CELL_SIZE - 4)
        pygame.draw.rect(screen, MOUSE_COLOR, mouse_rect)

        # --- UI ข้อมูลด้านล่าง ---
        # แถวที่ 1: เวลา และ สถานะเกม
        if game_won:
            status_text = font.render("You Win!", True, YELLOW)
        elif game_over:
            status_text = font.render("Mouse Died! (Time Over)", True, RED)
        else:
            status_text = font.render(f"Time: {int(time_left)}s", True, WHITE)
            
        screen.blit(status_text, (10, ROWS * CELL_SIZE + 5))

        # แถวที่ 2: โหมด, ความเร็ว และ สถานะกลิ่น
        mode_color = YELLOW if auto_mode else WHITE
        mode_str = "AUTO" if auto_mode else "MANUAL"
        smell_str = "ON" if show_smell else "OFF"
        smell_color = SMELL_COLOR if show_smell else GRAY
        
        mode_text = font.render(f"Mode: {mode_str} (Space)", True, mode_color)
        speed_text = font.render(f"Delay: {move_delay}ms (+/-)", True, WHITE)
        smell_text = font.render(f"Smell: {smell_str} (S)", True, smell_color)
        
        screen.blit(mode_text, (10, ROWS * CELL_SIZE + 30))
        screen.blit(speed_text, (170, ROWS * CELL_SIZE + 30))
        screen.blit(smell_text, (360, ROWS * CELL_SIZE + 30))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()
import pygame
import random
from collections import deque

# --- ตั้งค่าเริ่มต้น ---
pygame.init()
COLS, ROWS = 30, 30
CELL_SIZE = 16
WIDTH, HEIGHT = COLS * CELL_SIZE, ROWS * CELL_SIZE + 60 
FPS = 30

# โทนสี
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (100, 100, 100)
MOUSE_COLOR = (100, 150, 255)
CHEESE_COLOR = (255, 215, 0)
SMELL_COLOR = (144, 238, 144) # คืนค่าสีเขียวอ่อนให้กลิ่นชีส
RED = (255, 0, 0)
YELLOW = (255, 255, 0)

# หน้าต่างเกม
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Maze Mouse Game - Toggle Smell")
font = pygame.font.SysFont("Arial", 16) # ปรับขนาดฟอนต์ลงเล็กน้อยให้พอดีจอ

class Cell:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.walls = {'top': True, 'right': True, 'bottom': True, 'left': True}
        self.visited = False

def generate_maze():
    grid = [[Cell(x, y) for y in range(ROWS)] for x in range(COLS)]
    stack = []
    current = grid[0][0]
    current.visited = True
    
    def get_unvisited_neighbors(c):
        neighbors = []
        x, y = c.x, c.y
        if y > 0 and not grid[x][y-1].visited: neighbors.append(('top', grid[x][y-1]))
        if x < COLS-1 and not grid[x+1][y].visited: neighbors.append(('right', grid[x+1][y]))
        if y < ROWS-1 and not grid[x][y+1].visited: neighbors.append(('bottom', grid[x][y+1]))
        if x > 0 and not grid[x-1][y].visited: neighbors.append(('left', grid[x-1][y]))
        return neighbors

    while True:
        neighbors = get_unvisited_neighbors(current)
        if neighbors:
            direction, next_cell = random.choice(neighbors)
            stack.append(current)
            if direction == 'top':
                current.walls['top'] = False
                next_cell.walls['bottom'] = False
            elif direction == 'right':
                current.walls['right'] = False
                next_cell.walls['left'] = False
            elif direction == 'bottom':
                current.walls['bottom'] = False
                next_cell.walls['top'] = False
            elif direction == 'left':
                current.walls['left'] = False
                next_cell.walls['right'] = False
            
            current = next_cell
            current.visited = True
        elif stack:
            current = stack.pop()
        else:
            break
            
    return grid

def find_shortest_path(grid, start_x, start_y, target_x, target_y):
    queue = deque([(start_x, start_y)])
    came_from = {(start_x, start_y): None}
    
    while queue:
        cx, cy = queue.popleft()
        if cx == target_x and cy == target_y:
            break
            
        current_cell = grid[cx][cy]
        directions = []
        if not current_cell.walls['top']: directions.append((cx, cy-1))
        if not current_cell.walls['right']: directions.append((cx+1, cy))
        if not current_cell.walls['bottom']: directions.append((cx, cy+1))
        if not current_cell.walls['left']: directions.append((cx-1, cy))
        
        for nx, ny in directions:
            if (nx, ny) not in came_from:
                queue.append((nx, ny))
                came_from[(nx, ny)] = (cx, cy)
                
    path = []
    curr = (target_x, target_y)
    while curr != (start_x, start_y):
        path.append(curr)
        if curr in came_from:
            curr = came_from[curr]
        else:
            break
    path.reverse()
    return path

def main():
    clock = pygame.time.Clock()
    grid = generate_maze()
    
    # สถานะผู้เล่น
    mouse_x, mouse_y = 0, 0
    target_x, target_y = COLS - 1, ROWS - 1
    
    # ระบบเวลา
    TIME_LIMIT = 180
    start_ticks = pygame.time.get_ticks()
    
    # ระบบ AI, ความเร็ว และ การแสดงผล
    auto_mode = False
    move_delay = 100 
    last_move_time = pygame.time.get_ticks()
    show_smell = False # เริ่มต้นด้วยการปิดกลิ่นชีส (ซ่อนไว้)
    
    game_over = False
    game_won = False
    
    running = True
    while running:
        screen.fill(BLACK)
        current_ticks = pygame.time.get_ticks()
        
        # คำนวณเวลาถอยหลัง
        seconds_passed = (current_ticks - start_ticks) / 1000
        time_left = TIME_LIMIT - seconds_passed
        
        if time_left <= 0 and not game_won:
            time_left = 0
            game_over = True
            
        # --- รับคำสั่งจากผู้เล่น ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                
            if event.type == pygame.KEYDOWN and not game_over and not game_won:
                # สลับโหมด AI
                if event.key == pygame.K_SPACE:
                    auto_mode = not auto_mode
                
                # เปิด/ปิด กลิ่นชีส (Toggle)
                elif event.key == pygame.K_s:
                    show_smell = not show_smell
                
                # ปรับความเร็ว AI
                elif event.key == pygame.K_EQUALS or event.key == pygame.K_PLUS:
                    move_delay = max(20, move_delay - 20)
                elif event.key == pygame.K_MINUS:
                    move_delay = min(500, move_delay + 20)

                # เดินแบบ Manual
                elif not auto_mode:
                    current_cell = grid[mouse_x][mouse_y]
                    if event.key == pygame.K_UP and not current_cell.walls['top']:
                        mouse_y -= 1
                    elif event.key == pygame.K_DOWN and not current_cell.walls['bottom']:
                        mouse_y += 1
                    elif event.key == pygame.K_LEFT and not current_cell.walls['left']:
                        mouse_x -= 1
                    elif event.key == pygame.K_RIGHT and not current_cell.walls['right']:
                        mouse_x += 1

        # AI ต้องคำนวณเส้นทางเสมอ ไม่ว่าจะแสดงผลหรือไม่
        path = []
        if not game_over and not game_won:
            path = find_shortest_path(grid, mouse_x, mouse_y, target_x, target_y)

        # --- ระบบเดินอัตโนมัติ (AI Mode) ---
        if auto_mode and not game_over and not game_won:
            if current_ticks - last_move_time > move_delay:
                if path:
                    mouse_x, mouse_y = path[0] 
                last_move_time = current_ticks

        # ตรวจสอบจุดสิ้นสุด
        if mouse_x == target_x and mouse_y == target_y:
            game_won = True

        # --- ส่วนการวาดภาพ ---
        # วาดเขาวงกต
        for x in range(COLS):
            for y in range(ROWS):
                px, py = x * CELL_SIZE, y * CELL_SIZE
                c = grid[x][y]
                if c.walls['top']: pygame.draw.line(screen, GRAY, (px, py), (px + CELL_SIZE, py), 1)
                if c.walls['right']: pygame.draw.line(screen, GRAY, (px + CELL_SIZE, py), (px + CELL_SIZE, py + CELL_SIZE), 1)
                if c.walls['bottom']: pygame.draw.line(screen, GRAY, (px, py + CELL_SIZE), (px + CELL_SIZE, py + CELL_SIZE), 1)
                if c.walls['left']: pygame.draw.line(screen, GRAY, (px, py), (px, py + CELL_SIZE), 1)

        # วาดเส้นทางกลิ่นชีส (เมื่อเปิด Toggle เท่านั้น)
        if show_smell:
            for (px, py) in path:
                center_x = px * CELL_SIZE + CELL_SIZE // 2
                center_y = py * CELL_SIZE + CELL_SIZE // 2
                pygame.draw.circle(screen, SMELL_COLOR, (center_x, center_y), 3)

        # วาดชีสและหนู
        cheese_rect = pygame.Rect(target_x * CELL_SIZE + 2, target_y * CELL_SIZE + 2, CELL_SIZE - 4, CELL_SIZE - 4)
        pygame.draw.rect(screen, CHEESE_COLOR, cheese_rect)
        mouse_rect = pygame.Rect(mouse_x * CELL_SIZE + 2, mouse_y * CELL_SIZE + 2, CELL_SIZE - 4, CELL_SIZE - 4)
        pygame.draw.rect(screen, MOUSE_COLOR, mouse_rect)

        # --- UI ข้อมูลด้านล่าง ---
        # แถวที่ 1: เวลา และ สถานะเกม
        if game_won:
            status_text = font.render("You Win!", True, YELLOW)
        elif game_over:
            status_text = font.render("Mouse Died! (Time Over)", True, RED)
        else:
            status_text = font.render(f"Time: {int(time_left)}s", True, WHITE)
            
        screen.blit(status_text, (10, ROWS * CELL_SIZE + 5))

        # แถวที่ 2: โหมด, ความเร็ว และ สถานะกลิ่น
        mode_color = YELLOW if auto_mode else WHITE
        mode_str = "AUTO" if auto_mode else "MANUAL"
        smell_str = "ON" if show_smell else "OFF"
        smell_color = SMELL_COLOR if show_smell else GRAY
        
        mode_text = font.render(f"Mode: {mode_str} (Space)", True, mode_color)
        speed_text = font.render(f"Delay: {move_delay}ms (+/-)", True, WHITE)
        smell_text = font.render(f"Smell: {smell_str} (S)", True, smell_color)
        
        screen.blit(mode_text, (10, ROWS * CELL_SIZE + 30))
        screen.blit(speed_text, (170, ROWS * CELL_SIZE + 30))
        screen.blit(smell_text, (360, ROWS * CELL_SIZE + 30))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()