import threading, time, random
import matplotlib.pyplot as plt

random.seed(1)
print()
n = int(input("Number of customers: "))
x, y, queue = [], [], []
t_arr, S, t_start, D, t_comp = [0]*n, [0]*n, [0]*n, [0]*n, [0]*n
server_busy, queue_time = 0, []
clock_history = []

def run():
    global server_busy
    clock = arrived = completed = 0
    occupied = False

    for i in range(n):
        x.append(x[i-1]+random.randint(3,10) if i else random.randint(3,10))
        y.append(random.randint(5,7))
    print("\nArrivals:", x, "\nServices:", y)

    while completed < n:
        clock += 1
        time.sleep(0.1)

        if arrived<n and clock==x[arrived]:
            queue.append(arrived); t_arr[arrived]=clock; S[arrived]=y[arrived]; arrived +=1

        if not occupied and queue:
            running = queue.pop(0)
            t_start[running] = clock
            D[running] = t_start[running]-t_arr[running]
            comp_time = clock + S[running]; occupied = True

        if occupied and clock==comp_time:
            t_comp[running]=comp_time; server_busy+=S[running]; completed+=1; occupied=False

        queue_time.append(len(queue))
        clock_history.append(clock)

t = threading.Thread(target=run)
t.start(); t.join()

# --- Graphics ---
plt.figure(figsize=(10,5))
plt.plot(clock_history, queue_time, label='Queue Length', color='blue')
plt.scatter(t_arr, [i+1 for i in range(n)], color='green', marker='^', label='Arrival')
plt.scatter(t_start, [i+1 for i in range(n)], color='orange', marker='s', label='Service Start')
plt.scatter(t_comp, [i+1 for i in range(n)], color='red', marker='x', label='Completion')
plt.xlabel('Time')
plt.ylabel('Customers / Queue Length')
plt.title('Queue Simulation')
plt.legend()
plt.grid(True)
plt.show()
