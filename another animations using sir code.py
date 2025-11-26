import threading, time, random, sys, math
import pygame

print()
print()
n = int(input("Number of customers: "))
x, y, queue = [], [], []
t_arr, S, t_start, D, t_comp = [0]*n, [0]*n, [0]*n, [0]*n, [0]*n
server_busy, queue_time, idle_time = 0, [], 0
sim_clock = 0
running_customer = None
queue_snapshot = []

def run():
    global server_busy, sim_clock, running_customer, queue_snapshot, idle_time
    clock = arrived = completed = 0
    occupied = False
    comp_time = None
    for i in range(n):
        x.append(x[i-1]+random.randint(3,10) if i else random.randint(3,10))
        y.append(random.randint(5,7))
    print("\nArrivals:", x)
    print("Services:", y)
    while completed < n:
        clock += 1
        sim_clock = clock
        time.sleep(1)
        while arrived < n and clock == x[arrived]:
            queue.append(arrived)
            queue_snapshot = list(queue)
            t_arr[arrived] = clock
            S[arrived] = y[arrived]
            print(f"At time {clock}: Customer {arrived+1} has arrived. Service = {S[arrived]}.")
            arrived += 1
        if occupied and comp_time is not None and clock == comp_time:
            t_comp[running_customer] = comp_time
            server_busy += S[running_customer]
            completed += 1
            print(f"At time {clock}: Customer {running_customer+1} completed service.")
            running_customer = None
            occupied = False
            comp_time = None
            queue_snapshot = list(queue)
        while not occupied and queue:
            running_customer = queue.pop(0)
            queue_snapshot = list(queue)
            t_start[running_customer] = clock
            D[running_customer] = t_start[running_customer] - t_arr[running_customer]
            comp_time = clock + S[running_customer]
            occupied = True
            print(f"At time {clock}: Customer {running_customer+1} starts service. Waited = {D[running_customer]}. Will finish at {comp_time}")
        if not occupied and not queue:
            idle_time += 1
        queue_time.append(len(queue))
    sim_clock = clock
    print("\nPer-customer records:")
    for i in range(n):
        print(f"C{i}: t_i={t_arr[i]}, S_i={S[i]}, start={t_start[i]}, D_i={D[i]}, c_i={t_comp[i]}")
    print("\nMetrics:")
    print(f"1. Avg delay d(n) = {sum(D)/n:.2f}")
    print(f"2. Avg number in queue q(n) = {sum(queue_time)/clock:.2f}")
    print(f"3. Server utilization = {server_busy/clock:.2f}")
    print(f"4. Idle time = {idle_time}")

def draw_stick_figure(surface, x, y, scale=1.0, sway=0.0):
    color = (18,18,18)
    head_r = max(3, int(6 * scale))
    body_h = 14 * scale
    arm_len = 10 * scale
    leg_len = 12 * scale
    head_cx = int(x); head_cy = int(y - body_h - head_r + 2)
    pygame.draw.circle(surface, color, (head_cx, head_cy), head_r, 2)
    body_top = (int(x), int(y - body_h)); body_bottom = (int(x), int(y))
    pygame.draw.line(surface, color, body_top, body_bottom, 2)
    angle = sway * 0.35
    ax = arm_len * math.cos(angle); ay = arm_len * math.sin(angle)
    pygame.draw.line(surface, color, (body_top[0] - int(ax), body_top[1] + int(ay)),
                     (body_top[0] + int(ax), body_top[1] - int(ay)), 2)
    lx = leg_len * math.cos(-angle/2); ly = leg_len * math.sin(-angle/2)
    pygame.draw.line(surface, color, body_bottom, (int(x - lx/2), int(y + ly)), 2)
    pygame.draw.line(surface, color, body_bottom, (int(x + lx/2), int(y + ly)), 2)

def build_timeline_rows(n, chart_y, bar_h, gap):
    return [chart_y + (i)*(bar_h + gap) for i in range(n)]

t = threading.Thread(target=run, daemon=True)
t.start()

pygame.init()
WIN_W, WIN_H = 1100, 600
screen = pygame.display.set_mode((WIN_W, WIN_H))
pygame.display.set_caption("Queue Animation")
clock = pygame.time.Clock()
F_SMALL = pygame.font.SysFont("Consolas", 12)
F_BOLD  = pygame.font.SysFont("Arial", 16, bold=True)
WHITE, ORANGE, GREEN, BLACK, GRID = (255,255,255),(255,165,0),(0,160,0),(18,18,18),(230,230,230)
chart_x, chart_y, chart_w = 60, 80, WIN_W - 260
bar_h, gap = 28, 12
rows = build_timeline_rows(n, chart_y, bar_h, gap)
chart_h = n * (bar_h + gap) + 8
try:
    max_time = max(x) + max(y) + 3
except:
    max_time = 30
scale_x = chart_w / (max_time + 1.0)

sway = 0.0
running = True
while running:
    delta = clock.tick(60)/1000.0
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            running = False
    sc = sim_clock
    sway += 0.12
    screen.fill(WHITE)
    screen.blit(F_BOLD.render("Queue Animation (Merged Logic)", True, BLACK), (chart_x, 20))
    pygame.draw.line(screen, GRID, (chart_x, chart_y+chart_h+6), (chart_x+chart_w, chart_y+chart_h+6))
    for tt in range(0, int(max_time)+2):
        xpix = chart_x + tt*scale_x
        if xpix <= chart_x + chart_w:
            pygame.draw.line(screen, GRID, (xpix, chart_y-6), (xpix, chart_y + chart_h), 1)
            lbl = F_SMALL.render(f"{tt}s", True, BLACK)
            screen.blit(lbl, (xpix - lbl.get_width()/2, chart_y + chart_h + 8))
    for i in range(n):
        arrival = float(t_arr[i])
        delay   = float(D[i])
        start_s = float(t_start[i])
        service = float(S[i])
        departure = float(t_comp[i]) if t_comp[i] else (start_s + service if start_s>0 else 0)
        ry = rows[i]
        wait_fill = max(0.0, min(delay, sc - arrival))
        if wait_fill > 0:
            x0 = chart_x + arrival*scale_x
            pygame.draw.rect(screen, ORANGE, (x0, ry, wait_fill*scale_x, bar_h), border_radius=6)
        service_fill = 0.0
        if start_s>0:
            service_fill = max(0.0, min(service, sc - start_s))
        if service_fill > 0:
            x0s = chart_x + (arrival+delay)*scale_x
            pygame.draw.rect(screen, GREEN, (x0s, ry, service_fill*scale_x, bar_h), border_radius=6)
        figx = None
        if service_fill>0:
            figx = chart_x + (arrival + delay + service_fill) * scale_x
        elif wait_fill>0:
            figx = chart_x + (arrival + wait_fill) * scale_x
        if figx is not None:
            draw_stick_figure(screen, figx, ry + bar_h/2 + 6, scale=1.0, sway=math.sin(sway + i))
        atxt = F_SMALL.render(f"A:{arrival:.0f}s", True, BLACK)
        screen.blit(atxt, (chart_x - 48, ry + (bar_h - atxt.get_height())/2))
        dtxt = F_SMALL.render(f"D:{departure:.0f}s", True, BLACK)
        screen.blit(dtxt, (chart_x + chart_w + 8, ry + (bar_h - dtxt.get_height())/2))
    qx = chart_x
    qy = chart_y + chart_h + 48
    screen.blit(F_SMALL.render("Queue (front → right):", True, BLACK), (qx, qy - 22))
    qsnap = list(queue_snapshot)
    for idx, cid in enumerate(qsnap):
        cx = qx + idx*40
        cy = qy
        pygame.draw.rect(screen, (240,240,240), (cx-12, cy-18, 28, 36), border_radius=6)
        draw_stick_figure(screen, cx+2, cy+8, scale=0.7, sway=math.sin(sway + cid))
    if running_customer is not None:
        screen.blit(F_SMALL.render(f"In service: C{running_customer}", True, BLACK), (qx + 10, qy + 36))
    else:
        screen.blit(F_SMALL.render("In service: -", True, BLACK), (qx + 10, qy + 36))
    pygame.display.flip()
    time.sleep(0.01)

pygame.quit()
t.join()
sys.exit()
