import threading, time, random

# ------- setup -------
random.seed(1)
n = int(input("Number of customers: "))
x, y = [], []
queue = []
t_arr, S, t_start, D, t_comp = [None]*n, [None]*n, [None]*n, [None]*n, [None]*n
server_busy_time = 0

def run():
    global server_busy_time
    clock = 0
    arrived = 0
    occupied = False
    running = None
    comp_time = None
    completed = 0
    total_time = 0

    # generate arrival and service times
    for i in range(n):
        x.append(x[i-1]+random.randint(3,10) if i>0 else random.randint(3,10))
        y.append(random.randint(5,7))

    start_sim = time.time()
    while completed < n:
        clock += 1
        time.sleep(1)
        total_time +=1

        # arrivals
        if arrived<n and clock == x[arrived]:
            queue.append(arrived)
            t_arr[arrived] = clock
            S[arrived] = y[arrived]
            arrived +=1
            print(f"[{clock}] Arrival: Customer {arrived-1}, S={S[arrived-1]}")

        # start service
        if not occupied and queue:
            running = queue.pop(0)
            t_start[running] = clock
            D[running] = t_start[running]-t_arr[running]
            comp_time = clock + S[running]
            occupied = True
            print(f"[{clock}] Start service: Customer {running}, waited {D[running]}s, will finish at {comp_time}")

        # complete service
        if occupied and clock == comp_time:
            server_busy_time += S[running]
            t_comp[running] = comp_time
            completed +=1
            occupied = False
            running = None
            comp_time = None
            print(f"[{clock}] Complete: Customer {completed-1}")

    end_sim = time.time()

    # --- per-customer records ---
    print("\n--- Per-customer records ---")
    for i in range(n):
        print(f"C{i}: t_i={t_arr[i]}, S_i={S[i]}, start={t_start[i]}, D_i={D[i]}, c_i={t_comp[i]}")

    # metrics
    avg_delay = sum(D)/n
    utilization = server_busy_time / total_time
    q_avg = server_busy_time / total_time  # approx average number in queue

    print("\n--- Metrics ---")
    print(f"1. Average delay in queue d(n) = {avg_delay:.2f}")
    print(f"2. Average number in queue q(n) = {q_avg:.2f}")
    print(f"3. Server utilization = {utilization:.2f}")

t = threading.Thread(target=run)
t.start()
t.join()
