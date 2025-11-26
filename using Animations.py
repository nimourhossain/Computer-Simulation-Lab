# Requires: pip install pygame numpy pandas

import pygame
import sys
import numpy as np
import pandas as pd
import math

# ----------------- Simulation Logic -----------------
def simulate_queue(n, A, S):
    ti = np.zeros(n)
    Di = np.zeros(n)
    si = np.zeros(n)
    ci = np.zeros(n)

    ti[0] = A[0]
    for i in range(1, n):
        ti[i] = ti[i-1] + A[i]

    for i in range(n):
        if i == 0:
            Di[i] = 0.0
            si[i] = ti[i]
            ci[i] = si[i] + S[i]
        else:
            Di[i] = max(0.0, ci[i-1] - ti[i])
            si[i] = ti[i] + Di[i]
            ci[i] = si[i] + S[i]

    avg_delay = float(np.mean(Di))
    total_idle = ci[-1] - ci[0] - np.sum(S)  # Total idle = total time - total service time

    T_total = float(ci[-1] - ti[0]) if ci[-1] - ti[0] > 0 else 1.0
    T_i = [float(ci[k] - ti[k]) for k in range(n)]
    q_n = float(np.sum([i * T_i[i] for i in range(n)]) / T_total)
    u_n = float(np.sum(S) / T_total) if T_total > 0 else 0.0

    df = pd.DataFrame({
        'Customer': [f"C-{i+1}" for i in range(n)],
        'Arrival': ti,
        'Delay': Di,
        'Service': S,
        'ServiceStart': si,
        'Departure': ci
    })

    return df, avg_delay, total_idle, q_n, u_n

# ----------------- Pygame UI helpers -----------------
def draw_stick_figure(surface, x, y, scale=1.0, color=(18,18,18), sway=0.0):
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

def build_server_busy_array(df, resolution=0.1):
    max_time = df['Departure'].max()
    times = np.arange(0.0, max_time + resolution, resolution)
    busy = np.zeros_like(times, dtype=bool)
    for i, t in enumerate(times):
        busy[i] = any((df['ServiceStart'] <= t) & (df['Departure'] > t))
    return times, busy

# ----------------- Main program -----------------
def run():
    # ---------------- Input first ----------------
    try:
        n = int(input("Enter total customers: "))
        A = list(map(float, input(f"Enter {n} interarrival times in seconds (comma separated): ").split(',')))
        S = list(map(float, input(f"Enter {n} service times in seconds (comma separated): ").split(',')))
        if len(A) != n or len(S) != n:
            raise ValueError("Entry counts mismatch.")
    except Exception as e:
        print("Input error:", e)
        return  # Quit before creating Pygame window

    df, avg_delay, total_idle, q_n, u_n = simulate_queue(n, A, S)

    print("\nCustomer Arrival & Departure Times (s):")
    for idx,row in df.iterrows():
        print(f"{row['Customer']}: Arrival={row['Arrival']:.2f}s Start={row['ServiceStart']:.2f}s Departure={row['Departure']:.2f}s")
    print(f"\nAverage delay: {avg_delay:.2f}s  Total idle time: {total_idle:.2f}s")
    print(f"Average # in queue: {q_n:.2f}  Server utilization: {u_n:.2f}")

    # ---------------- Pygame window ----------------
    pygame.init()
    WIN_W, WIN_H = 1280, 720
    screen = pygame.display.set_mode((WIN_W, WIN_H))
    pygame.display.set_caption("Single Server Queue Visualization (seconds)")
    clock = pygame.time.Clock()

    # Fonts
    F_SMALL = pygame.font.SysFont("Consolas", 12)
    F_BOLD  = pygame.font.SysFont("Arial", 18, bold=True)
    F_TITLE = pygame.font.SysFont("Arial", 20, bold=True)
    F_MONO  = pygame.font.SysFont("Consolas", 12)

    # Colors
    WHITE = (255,255,255); BLACK=(18,18,18)
    ORANGE=(255,165,0); GREEN=(0,128,0); BLUE=(0,110,220)
    LIGHT_GRAY=(245,247,250); GRID=(230,230,230); IDLE=(250,200,200)
    DARK_GRAY = (120,120,120)

    # Layout panels
    RIGHT_PANEL_W = 340; MARGIN = 20
    chart_x = MARGIN; chart_y = 100
    chart_w = WIN_W - RIGHT_PANEL_W - 3*MARGIN
    bar_h = 30; gap = 12
    needed_h = n*(bar_h + gap) + 40
    chart_h = min(max(needed_h, 220), WIN_H - 260)
    if chart_h + chart_y + 140 > WIN_H:
        WIN_H = chart_h + chart_y + 180
        screen = pygame.display.set_mode((WIN_W, WIN_H))

    right_x = chart_x + chart_w + MARGIN
    right_y = chart_y; right_w = RIGHT_PANEL_W - MARGIN; right_h = chart_h

    max_time = df['Departure'].max() + 2.0
    scale_x = 55.0
    if max_time * scale_x > chart_w - 40:
        scale_x = (chart_w - 40) / (max_time + 0.5)

    server_times, server_busy = build_server_busy_array(df, resolution=0.1)
    stats_area = pygame.Rect(right_x, right_y, right_w, right_h)
    restart_button = pygame.Rect(right_x + 20, right_y + right_h - 60, right_w - 40, 42)

    current_t = 0.0
    time_scale = 1.0
    sway = 0.0
    done = False
    rows = [chart_y + chart_h - ((i+1)*(bar_h + gap)) + gap/2 for i in range(n)]

    running = True
    while running:
        delta = clock.tick(60)/1000.0
        for ev in pygame.event.get():
            if ev.type == pygame.QUIT:
                running = False
            elif ev.type == pygame.MOUSEBUTTONDOWN and ev.button == 1:
                if done and restart_button.collidepoint(ev.pos):
                    current_t = 0.0; done = False

        screen.fill(WHITE)
        chart_rect = pygame.Rect(chart_x, chart_y, chart_w, chart_h)
        pygame.draw.rect(screen, LIGHT_GRAY, chart_rect, border_radius=6)

        # Server timeline
        server_y = chart_y - 36
        pygame.draw.rect(screen, WHITE, (chart_x, server_y - 8, chart_w, 28))
        samp_res = 0.2
        samp_count = int((max_time / samp_res) + 1)
        for k in range(samp_count):
            t0 = k * samp_res
            x0 = chart_x + t0 * scale_x
            w = samp_res * scale_x
            if x0 <= chart_x + chart_w:
                idx = int(round(t0 / 0.1))
                busy_flag = server_busy[idx] if 0 <= idx < len(server_busy) else False
                color = GREEN if busy_flag else IDLE
                pygame.draw.rect(screen, color, (x0, server_y, max(1,w), 14))
        server_label_surf = F_SMALL.render("Server: green=busy red=idle", True, BLACK)
        screen.blit(server_label_surf, (chart_x, server_y - 22))

        # Axis
        step = 0.5
        ticks = int((max_time/step)+2)
        for k in range(ticks):
            tval = k * step
            x = chart_x + tval * scale_x
            if x <= chart_x + chart_w:
                pygame.draw.line(screen, GRID, (x, chart_y), (x, chart_y + chart_h))
                if abs((tval*2) % 2) < 1e-6:
                    pygame.draw.line(screen, BLACK, (x, chart_y + chart_h), (x, chart_y + chart_h + 10), 2)
                    lbl = f"{int(tval)}s" if tval.is_integer() else f"{tval:.1f}s"
                    surf = F_SMALL.render(lbl, True, BLACK)
                    sx = max(chart_x+2, min(x - surf.get_width()/2, chart_x + chart_w - surf.get_width() - 2))
                    screen.blit(surf, (sx, chart_y + chart_h + 12))
                else:
                    pygame.draw.line(screen, DARK_GRAY, (x, chart_y + chart_h), (x, chart_y + chart_h + 6), 1)

        # Bars + figures
        sway += 0.09
        for i in range(n):
            arrival, delay, service = df.at[i,'Arrival'], df.at[i,'Delay'], df.at[i,'Service']
            start_s, departure = df.at[i,'ServiceStart'], df.at[i,'Departure']
            ry = rows[i]

            wait_fill = min(delay, max(0.0, current_t - arrival))
            if wait_fill > 0:
                x0 = chart_x + arrival*scale_x; w = wait_fill*scale_x
                pygame.draw.rect(screen, ORANGE, (x0, ry, w, bar_h), border_radius=6)

            service_fill = min(service, max(0.0, current_t - start_s))
            if service_fill > 0:
                x0s = chart_x + (arrival+delay)*scale_x; w2 = service_fill*scale_x
                pygame.draw.rect(screen, GREEN, (x0s, ry, w2, bar_h), border_radius=6)

            figx = None
            if service_fill>0:
                figx = chart_x + (arrival+delay)*scale_x + service_fill*scale_x
            elif wait_fill>0:
                figx = chart_x + arrival*scale_x + wait_fill*scale_x
            if figx is not None:
                figx = max(chart_x+4, min(chart_x+chart_w-4, figx))
                draw_stick_figure(screen, figx, ry + bar_h/2 + 6, scale=1.0, sway=math.sin(sway+i))

            # Labels
            ax = chart_x + arrival*scale_x
            atxt = F_MONO.render(f"{arrival:.1f}s", True, BLACK)
            screen.blit(atxt, (max(chart_x + 2, min(ax - atxt.get_width()/2, chart_x + chart_w - atxt.get_width() - 2)), ry - 18))
            dx = chart_x + departure*scale_x
            dtxt = F_MONO.render(f"{departure:.1f}s", True, BLACK)
            screen.blit(dtxt, (max(chart_x + 2, min(dx - dtxt.get_width()/2, chart_x + chart_w - dtxt.get_width() - 2)), ry + bar_h + 6))
            pygame.draw.rect(screen, GRID, (chart_x, ry + bar_h + 2, chart_w, 1))

        # Vertical labels as C-1, C-2
        for i in range(n):
            ry = rows[i]; lab = F_BOLD.render(df.at[i,'Customer'], True, BLACK)
            screen.blit(lab, (chart_x - 12 - lab.get_width(), ry + (bar_h - lab.get_height())/2))

        # Right stats panel (summary)
        pygame.draw.rect(screen, (245,245,247), (right_x, right_y, right_w, right_h), border_radius=6)
        screen.blit(F_TITLE.render("Summary (seconds)", True, BLACK), (right_x + 12, right_y + 8))
        sx, sy = right_x + 12, right_y + 44
        lines = [
            f"Average delay: {avg_delay:.2f} s",
            f"Total idle time: {total_idle:.2f} s",
            f"Average # in queue: {q_n:.2f}",
            f"Server utilization: {u_n:.2f}"
        ]
        for j, ln in enumerate(lines):
            screen.blit(F_BOLD.render(ln, True, BLACK), (sx, sy + j*30))

        # Restart button
        if current_t >= max_time:
            pygame.draw.rect(screen, BLUE, restart_button, border_radius=6)
            screen.blit(F_BOLD.render("Restart", True, WHITE), (restart_button.x + 30, restart_button.y + 8))

        pygame.display.flip()

        if current_t < max_time:
            current_t += delta * time_scale
        else:
            done = True

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    run()

