import threading, time, random

n = int(input("Number of customers: "))
x, y, queue = [], [], []
t_arr, S, t_start, D, t_comp = [0.0]*n, [0.0]*n, [0.0]*n, [0.0]*n, [0.0]*n
server_busy, queue_time, idle_time = 0.0, [], 0.0

def run():
    global server_busy, idle_time
    clock = 0.0
    arrived = 0
    completed = 0
    occupied = False

    for i in range(n):
        x.append(x[i-1]+random.uniform(3.0,10.0) if i else random.uniform(3.0,10.0))
        y.append(random.uniform(5.0,7.0))
    print("\nArrivals:", [f"{i:.2f}" for i in x])
    print("Services:", [f"{i:.2f}" for i in y])

    while completed < n:
        clock += 0.1
        time.sleep(0.05)  # short sleep for demo

        while arrived < n and clock >= x[arrived]:
            queue.append(arrived)
            t_arr[arrived] = clock
            S[arrived] = y[arrived]
            print(f"At time {clock:.2f}: Customer {arrived+1} has arrived. Service = {S[arrived]:.2f}.")
            arrived += 1

        if occupied and clock >= comp_time:
            t_comp[running] = comp_time
            server_busy += S[running]
            completed += 1
            occupied = False
            print(f"At time {clock:.2f}: Customer {running+1} completed service.")

        while not occupied and queue:
            running = queue.pop(0)
            t_start[running] = clock
            D[running] = t_start[running] - t_arr[running]
            comp_time = clock + S[running]
            occupied = True
            print(f"At time {clock:.2f}: Customer {running+1} starts service. Waited = {D[running]:.2f}. Will finish at {comp_time:.2f}")

        if not occupied and not queue:
            idle_time += 0.1

        queue_time.append(float(len(queue)))

    print("\nPer-customer records:")
    for i in range(n):
        print(f"C{i+1}: t_i={t_arr[i]:.2f}, S_i={S[i]:.2f}, start={t_start[i]:.2f}, D_i={D[i]:.2f}, c_i={t_comp[i]:.2f}")

    print("\nMetrics:")
    print(f"1. Avg delay d(n) = {sum(D)/n:.2f}")
    print(f"2. Avg number in queue q(n) = {sum(queue_time)/clock:.2f}")
    print(f"3. Server utilization = {server_busy/clock:.2f}")
    print(f"4. Idle time = {idle_time:.2f}")

t = threading.Thread(target=run)
t.start()
t.join()
