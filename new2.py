import threading, time, random
# ------- params -------
random.seed(1)
n = int(input("Number of customers: ").strip())  # e.g. 5
# ------- state -------
x = []             # arrival times (clock)
y = []             # service times
queue = []
t_arr = [None]*n
S = [None]*n
t_start = [None]*n
D = [None]*n
t_comp = [None]*n

T_k = {}           # seconds spent with k waiting customers

def run():
    print("Thread starts")
    # generate arrival times and service times (cumulative arrivals)
    for i in range(n):
        if i==0:
            x.append(random.randint(3,10))
        else:
            x.append(x[i-1] + random.randint(3,10))
        y.append(random.randint(5,7))
    print("Arrival schedule (t_i):", x)
    clock = 0
    arrived = 0
    occupied = False
    running = None
    comp_time = None
    completed = 0

    while True:
        clock += 1
        time.sleep(1)
        # arrivals at this tick
        if arrived < n and clock == x[arrived]:
            queue.append(arrived)
            t_arr[arrived] = clock
            S[arrived] = y[arrived]
            print(f"[{clock}] Arrival: Customer {arrived} (S={S[arrived]}s)")
            arrived += 1

        # start service if free
        if not occupied and queue:
            running = queue.pop(0)
            t_start[running] = clock
            D[running] = t_start[running] - t_arr[running]
            comp_time = clock + S[running]
            t_comp[running] = comp_time
            occupied = True
            print(f"[{clock}] Start: Customer {running} waited {D[running]}s, will finish at {comp_time}")

        # completion check
        if occupied and comp_time is not None and clock == comp_time:
            print(f"[{clock}] Complete: Customer {running}")
            completed += 1
            occupied = False
            running = None
            comp_time = None
            if completed >= n:
                # update T_k for this last tick below then break
                pass

        # track queue-length time (waiting customers only)
        k = len(queue)
        T_k[k] = T_k.get(k, 0) + 1

        # finish condition
        if completed >= n:
            print(f"[{clock}] All {n} customers served. Stopping.")
            break

    # final prints (lists)
    print("\n--- Per-customer records ---")
    for i in range(n):
        print(f"C{i}: t_i={t_arr[i]}, S_i={S[i]}, start={t_start[i]}, D_i={D[i]}, c_i={t_comp[i]}")

    # metrics
    avg_delay = sum(D)/n if n>0 else 0
    total_time = sum(T_k.values()) if T_k else 0
    p_i = {k: (T_k.get(k,0)/total_time if total_time>0 else 0) for k in sorted(T_k.keys())}
    q_avg = sum(k * p_i[k] for k in p_i)

    print(f"\nAverage delay d(n) = {avg_delay:.3f} seconds")
    print("\nT_k (seconds at queue length k):", T_k)
    print("p_i (proportion):")
    for k,v in p_i.items():
        print(f"  p_{k} = {v:.4f}")
    print(f"\nAverage number in queue q(n) = {q_avg:.4f}")

# run in a thread like your original
t = threading.Thread(target=run)
t.start()
t.join()
