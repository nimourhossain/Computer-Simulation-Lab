import threading, time

n = int(input("Number of customers: "))

inter_arrival = []
y = []
x = []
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
    ia = int(input(f"Inter-arrival time before Customer {i+1}: "))
    s = int(input(f"Service time for Customer {i+1}: "))
    inter_arrival.append(ia)
    y.append(s)

x = [sum(inter_arrival[:i+1]) for i in range(n)]

print("\nInter-arrival times:", inter_arrival)
print("Arrival times (x):", x)
print("Service times (y):", y)

def run():
    global server_busy, idle_time
    clock = arrived = completed = 0
    occupied = False

    print("\nArrivals:", x, "\nServices:", y)

    while completed < n:
        clock += 1
        time.sleep(0.5)

        while arrived < n and clock == x[arrived]:
            queue.append(arrived)
            t_arr[arrived] = clock
            S[arrived] = y[arrived]
            print(f"At time {clock}: Customer {arrived+1} has arrived. Service = {S[arrived]}.")
            arrived += 1

        if occupied and clock == comp_time:
            t_comp[running] = comp_time
            server_busy += S[running]
            completed += 1
            occupied = False
            print(f"At time {clock}: Customer {running+1} completed service.")

        while not occupied and queue:
            running = queue.pop(0)
            t_start[running] = clock
            D[running] = t_start[running] - t_arr[running]
            comp_time = clock + S[running]
            occupied = True
            print(f"At time {clock}: Customer {running+1} starts service. Waited = {D[running]}. Will finish at {comp_time}")

        if not occupied and not queue:
            idle_time += 1

        queue_time.append(len(queue))

    print("\nPer-customer records:")
    for i in range(n):
        print(f"C{i+1}: Arrival={t_arr[i]}, Service={S[i]}, Start={t_start[i]}, Delay={D[i]}, Completion={t_comp[i]}")

    print("\nMetrics:")
    print(f"1. Avg delay d(n) = {sum(D)/n:.2f}")
    print(f"2. Avg number in queue q(n) = {sum(queue_time)/clock:.2f}")
    print(f"3. Server utilization = {server_busy/clock:.2f}")
    print(f"4. Idle time = {idle_time}")

t = threading.Thread(target=run)
t.start()
t.join()
