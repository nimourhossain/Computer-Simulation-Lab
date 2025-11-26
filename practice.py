import threading,time,random
print()
print()
n = int(input("Total Number of Customers: "))
x,y,queue = [],[],[]
t_arr,S,t_start,D,t_comp = [0]*n,[0]*n,[0]*n,[0]*n,[0]*n
server_busy,queue_time,idle_time = 0,[],0

ia = []
for i in range(n):
    ia.append(random.randint(3,10))
    y.append(random.randint(5,7))
x = [sum(ia[:i+1]) for i in range(n)]    


def run():
    global server_busy,idle_time
    clock = completed = arrived = 0
    occupied = False

    while completed < n:
        clock = clock + 1
        time.sleep(0.5)

        while arrived < n and clock==x[arrived]:
            queue.append(arrived)
            t_arr[arrived] = clock
            S[arrived] = y[arrived]
            print(clock,arrived,S[arrived])
            arrived = arrived + 1

        while not occupied and queue:
            running = queue.pop(0)
            t_start[running] = clock
            D[running]  = t_start[running] - t_arr[running]
            comp_time = clock + S[running]
            print(clock,running,D[running],comp_time)

        if occupied and clcok     