import pygame
import threading, time, random

# Initialize Pygame
pygame.init()
WIDTH, HEIGHT = 800, 400
win = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Queue Simulation")
clock_fps = pygame.time.Clock()

# Colors
WHITE = (255,255,255)
BLACK = (0,0,0)
GREEN = (0,200,0)
ORANGE = (255,165,0)
RED = (200,0,0)
BLUE = (0,0,200)

# Simulation setup
random.seed(1)
print()
n = int(input("Number of customers: "))
x, y, queue = [], [], []
t_arr, S, t_start, D, t_comp = [0]*n, [0]*n, [0]*n, [0]*n, [0]*n
server_busy, queue_time = 0, []
clock_val = 0
running_customers = []

# Generate arrivals & service times
for i in range(n):
    x.append(x[i-1]+random.randint(3,10) if i else random.randint(3,10))
    y.append(random.randint(5,7))

def simulation():
    global clock_val, server_busy
    arrived = completed = 0
    occupied = False
    current = None
    comp_time = None

    while completed < n:
        clock_val += 1
        time.sleep(0.5)

        if arrived<n and clock_val==x[arrived]:
            queue.append(arrived)
            t_arr[arrived]=clock_val
            S[arrived]=y[arrived]
            arrived += 1

        if not occupied and queue:
            current = queue.pop(0)
            t_start[current] = clock_val
            D[current] = t_start[current]-t_arr[current]
            comp_time = clock_val + S[current]
            occupied = True
            running_customers.append(current)

        if occupied and clock_val==comp_time:
            t_comp[current]=comp_time
            server_busy += S[current]
            completed +=1
            occupied=False
            running_customers.remove(current)

        queue_time.append(len(queue))

# Start simulation thread
t = threading.Thread(target=simulation)
t.start()

# Pygame main loop
font = pygame.font.SysFont(None, 24)
run_display = True
while run_display:
    win.fill(WHITE)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            run_display = False

    # Draw queue
    for i, cust in enumerate(queue):
        pygame.draw.circle(win, BLUE, (50 + i*50, HEIGHT//2), 20)
        win.blit(font.render(f"C{cust}", True, WHITE), (45 + i*50, HEIGHT//2 - 10))

    # Draw server
    if running_customers:
        pygame.draw.rect(win, ORANGE, (WIDTH//2, HEIGHT//2 - 25, 50, 50))
        win.blit(font.render(f"C{running_customers[0]}", True, WHITE), (WIDTH//2+5, HEIGHT//2-10))
    else:
        pygame.draw.rect(win, BLACK, (WIDTH//2, HEIGHT//2 - 25, 50, 50))

    # Display info
    win.blit(font.render(f"Queue length: {len(queue)}", True, BLACK), (10,10))
    win.blit(font.render(f"Clock: {clock_val}", True, BLACK), (10,30))

    pygame.display.update()
    clock_fps.tick(10)

pygame.quit()

# Print metrics after simulation
print("\n--- Per-customer records ---")
for i in range(n):
    print(f"C{i}: t_i={t_arr[i]}, S_i={S[i]}, start={t_start[i]}, D_i={D[i]}, c_i={t_comp[i]}")

avg_delay = sum(D)/n
avg_num_in_queue = sum(queue_time)/clock_val
utilization = server_busy/clock_val
print("\n--- Metrics ---")
print(f"1. Avg delay d(n) = {avg_delay:.2f}")
print(f"2. Avg number in queue q(n) = {avg_num_in_queue:.2f}")
print(f"3. Server utilization = {utilization:.2f}")
