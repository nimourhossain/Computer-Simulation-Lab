import threading, time, random

n = int(input("Number of customers: "))

inter_arrival = []
x = []
y = []
queue = []

t_arr = [0]*n
S     = [0]*n
t_start = [0]*n
D       = [0]*n
t_comp  = [0]*n

server_busy = 0
queue_time = []
idle_time = 0

for i in range(n):
    inter_arrival.append(random.randint(3, 10))
    y.append(random.randint(5, 7))

x = [sum(inter_arrival[:i+1]) for i in range(n)]

print("\nInter-arrival times:", inter_arrival)
print("Arrival times (x):", x)
print("Service times (y):", y)

def run():
    global server_busy, idle_time
    clock = arrived = completed = 0
    occupied = False

    while completed < n:
        clock += 1
        time.sleep(0.5)

        while arrived < n and clock == x[arrived]:
            queue.append(arrived)
            t_arr[arrived] = clock
            S[arrived] = y[arrived]
            print(f"[{clock}] Arrival C{arrived} S={S[arrived]}")
            arrived += 1

        if occupied and clock == comp_time:
            t_comp[running] = comp_time
            server_busy += S[running]
            completed += 1
            occupied = False
            print(f"[{clock}] Complete C{running}")

        while not occupied and queue:
            running = queue.pop(0)
            t_start[running] = clock
            D[running] = t_start[running] - t_arr[running]
            comp_time = clock + S[running]
            occupied = True
            print(f"[{clock}] Start C{running}, waited {D[running]}, finishes at {comp_time}")

        if not occupied and not queue:
            idle_time += 1

        queue_time.append(len(queue))

    print("\nPer-customer records:")
    for i in range(n):
        print(f"C{i}: t_i={t_arr[i]}, S_i={S[i]}, start={t_start[i]}, D_i={D[i]}, c_i={t_comp[i]}")

    print("\nMetrics:")
    print(f"1. Avg delay d(n) = {sum(D)/n:.2f}")
    print(f"2. Avg number in queue q(n) = {sum(queue_time)/clock:.2f}")
    print(f"3. Server utilization = {server_busy/clock:.2f}")
    print(f"4. Idle time = {idle_time}")

t = threading.Thread(target=run)
t.start()
t.join()
