import threading, time, random

random.seed(1)
n = int(input("Number of customers: "))
x, y, queue = [], [], []
t_arr, S, t_start, D, t_comp = [0]*n, [0]*n, [0]*n, [0]*n, [0]*n
server_busy = 0
queue_time = []  # store length of queue at each time

def run():
    global server_busy
    clock = arrived = completed = 0
    occupied = False
    running = comp_time = None

    # generate arrivals & services
    for i in range(n):
        x.append(x[i-1]+random.randint(3,10) if i>0 else random.randint(3,10))
        y.append(random.randint(5,7))

    print("\nGenerated Arrival Times (t_i):", x)
    print("Generated Service Times (S_i):", y)

    while completed < n:
        clock += 1
        time.sleep(0.5)  # faster simulation

        # arrivals
        if arrived<n and clock==x[arrived]:
            queue.append(arrived)
            t_arr[arrived] = clock
            S[arrived] = y[arrived]
            print(f"[{clock}] Arrival: Customer {arrived}, S={S[arrived]}")
            arrived +=1

        # start service
        if not occupied and queue:
            running = queue.pop(0)
            t_start[running] = clock
            D[running] = t_start[running]-t_arr[running]
            comp_time = clock + S[running]
            occupied = True
            print(f"[{clock}] Start: Customer {running}, waited {D[running]}, finishes at {comp_time}")

        # complete service
        if occupied and clock==comp_time:
            t_comp[running] = comp_time
            server_busy += S[running]
            completed +=1
            print(f"[{clock}] Complete: Customer {running}")
            occupied = False

        # track queue length for q(n)
        queue_time.append(len(queue))

    # per-customer records
    print("\n--- Per-customer records ---")
    for i in range(n):
        print(f"C{i}: t_i={t_arr[i]}, S_i={S[i]}, start={t_start[i]}, D_i={D[i]}, c_i={t_comp[i]}")

    # metrics
    avg_delay = sum(D)/n
    avg_num_in_queue = sum(queue_time)/clock  # correct q(n)
    utilization = server_busy/clock
    print("\n--- Metrics ---")
    print(f"1. Average delay d(n) = {avg_delay:.2f}")
    print(f"2. Average number in queue q(n) = {avg_num_in_queue:.2f}")
    print(f"3. Server utilization = {utilization:.2f}")

t = threading.Thread(target=run)
t.start()
t.join()
