import threading

n = int(input("Number of customers: "))
x, c, queue = [], [], []
t_arr, t_start, D, S, t_comp = [0]*n, [0]*n, [0]*n, [0]*n, [0]*n
server_busy, queue_time, idle_time = 0, [], 0

for i in range(n):
    a = int(input(f"Arrival time for Customer {i+1}: "))
    d = int(input(f"Completion time for Customer {i+1}: "))
    x.append(a)
    c.append(d)

def run():
    global server_busy, idle_time
    clock = arrived = completed = 0
    occupied = False

    while completed < n:
        clock += 1

        while arrived < n and clock == x[arrived]:
            queue.append(arrived)
            t_arr[arrived] = clock
            t_comp[arrived] = c[arrived]
            arrived += 1

        while not occupied and queue:
            running = queue.pop(0)
            t_start[running] = clock
            S[running] = t_comp[running] - t_start[running]
            D[running] = t_start[running] - t_arr[running]
            comp_time = t_comp[running]
            occupied = True

        if occupied and clock == comp_time:
            server_busy += S[running]
            completed += 1
            occupied = False

        if not occupied and not queue:
            idle_time += 1

        queue_time.append(len(queue))

    print("\nPer-customer records:")
    for i in range(n):
        print(f"C{i+1}: Arrival={t_arr[i]}, Start={t_start[i]}, Delay={D[i]}, Service={S[i]}, Completion={t_comp[i]}")

    print("\nMetrics:")
    print(f"1. Avg delay d(n) = {sum(D)/n:.2f}")
    print(f"2. Avg number in queue q(n) = {sum(queue_time)/clock:.2f}")
    print(f"3. Server utilization = {server_busy/clock:.2f}")
    print(f"4. Idle time = {idle_time}")

t = threading.Thread(target=run)
t.start()
t.join()
