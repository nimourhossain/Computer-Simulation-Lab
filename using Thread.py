import threading
import time
import random

x = []
y = []
z = []

def run():

  print(f"Thread Starts")
  for i in range(5):
       y.append(random.randint(5,7))
       if i==0:
           
        x.append(random.randint(1,10))
       else:
           x.append(x[i-1]+random.randint(1,10))
    #    print(f"Customer {i}") 
    #
    #    time.sleep(1)
clock = 0
customer = 0
running = 0
occupied = False
while True:
   clock+=1
   time.sleep(1)
   if clock == x[customer]:
      print(f"At time {clock} Customer {customer} arrives")
      queue.append(customer)
      customer+=1
   if len(queue)>0 and occupied == False:
      occupied = True
      running = queue.pop(0)
      print(f"At time {clock} Customer {running} goes for service")   
      z.append(clock+y[running])

   if clock == z[running]:
      occupied = False
      print(f"At time {clock} Customer {running} completes")


   if running == 5:
      break

t = threading.Thread(target=run) 
t.start()
t.join()   