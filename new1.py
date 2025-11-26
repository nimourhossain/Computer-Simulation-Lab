import threading
import time
import random
from collections import defaultdict

# ----- Simulation parameters -----
MIN_IA, MAX_IA = 1, 5      # inter-arrival time range (seconds)
MIN_S, MAX_S = 2, 7        # service time range (seconds)
RANDOM_SEED = None         # set int for reproducible runs

# ----- Shared data and sync primitives -----
queue = []                 # stores customer indices waiting
queue_lock = threading.Lock()
queue_cv = threading.Condition(queue_lock)

# metrics (indexed by customer id)
t_arrival = []
A = []
S = []
t_start = []
D = []
t_complete = []

# queue-length time tracker
T_k = defaultdict(float)
last_q_change_time = None
last_q = 0
q_lock = threading.Lock()

# control flags
n_customers = 0
arrival_done = False

def update_queue_time(new_q):
    """Call whenever queue length changes to accumulate time spent at last_q."""
    global last_q_change_time, last_q
    with q_lock:
        now = time.time()
        if last_q_change_time is None:
            last_q_change_time = now
            last_q = new_q
            return
        # accumulate
        dt = now - last_q_change_time
        if dt > 0:
            T_k[last_q] += dt
        last_q_change_time = now
        last_q = new_q

def arrival_thread_fn(n):
    global arrival_done
    if RANDOM_SEED is not None:
        random.seed(RANDOM_SEED)
    # generate inter-arrival and arrival times on the fly
    prev = 0.0
    for i in range(n):
        ia = random.randint(MIN_IA, MAX_IA)
        A.append(ia)
        prev += ia
        # sleep for ia seconds (real time inter-arrival)
        time.sleep(ia)
        now = time.time()
        with queue_cv:
            t_arrival.append(now)
            S.append(random.randint(MIN_S, MAX_S))
            queue.append(i)
            update_queue_time(len(queue))   # queue changed
            queue_cv.notify()               # notify server
        print(f"[{now:.2f}] Arrival: Customer {i} (A={ia}s, S={S[i]}s)")
    with queue_cv:
        arrival_done = True
        queue_cv.notify_all()

def server_thread_fn(n):
    served = 0
    while True:
        with queue_cv:
            while len(queue) == 0:
                if arrival_done and served >= n:
                    return
                if arrival_done and len(queue) == 0:
                    # all arrivals done and queue empty -> finish
                    return
                queue_cv.wait()
            # pop next customer
            cust = queue.pop(0)
            update_queue_time(len(queue))   # queue changed
        # record service start
        start_time = time.time()
        t_start.append(start_time)
        waiting = start_time - t_arrival[cust]
        D.append(waiting)
        service_time = S[cust]
        print(f"[{start_time:.2f}] Start service: Customer {cust} waited {waiting:.2f}s, will take {service_time}s")
        time.sleep(service_time)  # simulate service
        complete_time = time.time()
        t_complete.append(complete_time)
        print(f"[{complete_time:.2f}] Complete: Customer {cust}")
        served += 1
        # If all finished, signal done
        if served >= n and arrival_done and len(queue) == 0:
            return

def finalize_queue_time():
    """After simulation, finalize remaining T_k using last change to now."""
    with q_lock:
        now = time.time()
        if last_q_change_time is None:
            return
        dt = now - last_q_change_time
        if dt > 0:
            T_k[last_q] += dt

def print_results(n):
    # compute average delay
    avg_delay = sum(D)/n if n>0 else 0.0
    # total observed time for queue-length proportions
    total_time = sum(T_k.values()) if T_k else 0.0
    max_k = max(T_k.keys()) if T_k else 0
    p_i = {k: (T_k.get(k,0.0)/total_time if total_time>0 else 0.0) for k in range(max_k+1)}
    q_avg = sum(k * p_i[k] for k in p_i)

    print("\n--- Simulation Results ---")
    for i in range(n):
        print(f"Customer {i}: t_i={t_arrival[i]:.2f}, A_i={A[i]}s, S_i={S[i]}s, start={t_start[i]:.2f}, D_i={D[i]:.2f}, c_i={t_complete[i]:.2f}")

    print(f"\nAverage delay d(n) = {avg_delay:.4f} seconds")
    print("\nT_k (time spent with k waiting customers):")
    for k in sorted(T_k.keys()):
        print(f"  T_{k} = {T_k[k]:.4f} s")
    print("\nProportions p_i:")
    for k in sorted(p_i.keys()):
        print(f"  p_{k} = {p_i[k]:.4f}")
    print(f"\nAverage number in queue q(n) = {q_avg:.4f}")

if __name__ == "__main__":
    try:
        n_customers = int(input("Enter number of customers: ").strip())
    except:
        print("Invalid input. Exiting.")
        raise SystemExit

    if RANDOM_SEED is not None:
        random.seed(RANDOM_SEED)

    print("Starting threaded real-time simulation...")
    # initialize timing baseline
    with q_lock:
        global_start = time.time()
        last_q_change_time = global_start
        last_q = 0

    t1 = threading.Thread(target=arrival_thread_fn, args=(n_customers,), daemon=True)
    t2 = threading.Thread(target=server_thread_fn, args=(n_customers,), daemon=True)

    t1.start()
    t2.start()

    # wait for threads to finish
    t1.join()
    t2.join()

    finalize_queue_time()
    print_results(n_customers)
