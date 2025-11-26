import threading, time

print()
print()
n = int(input("Number of customers: "))
x, y, queue = [], [], []
t_arr, S, t_start, D, t_comp = [0]*n, [0]*n, [0]*n, [0]*n, [0]*n
server_busy, queue_time = 0, []

for i in range(n):
    a = int(input(f"Arrival time for Customer {i+1}: "))
    x.append(a)
    
for i in range(n):
    s = int(input(f"Service time for Customer {i+1}: "))
    y.append(s)    

def run():
    global server_busy
    clock = arrived = completed = 0
    occupied = False
    idle_time = 0

    print("\nArrivals:", x, "\nServices:", y)

    while completed < n:
        clock += 1
        time.sleep(1)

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
  