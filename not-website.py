# Install required packages before running:
# pip install matplotlib pandas numpy

import tkinter as tk
from tkinter import ttk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np
import pandas as pd

def simulate_queue(n, A, S):
    ti = np.zeros(n)
    Di = np.zeros(n)
    ci = np.zeros(n)

    # Arrival times
    ti[0] = A[0]
    for i in range(1, n):
        ti[i] = ti[i-1] + A[i]

    # Service and departure calculation
    for i in range(n):
        if i == 0:
            Di[i] = 0
            ci[i] = ti[i] + S[i]
        else:
            Di[i] = max(0, ci[i-1] - ti[i])
            ci[i] = ti[i] + Di[i] + S[i]

    avg_delay = np.mean(Di)
    T_total = ci[-1] - ti[0]
    T_i = [ci[k] - ti[k] for k in range(n)]
    q_n = np.sum([i * T_i[i] for i in range(n)]) / T_total
    u_n = np.sum(S) / T_total

    df = pd.DataFrame({
        'Customer': [f"C{i+1}" for i in range(n)],
        'Arrival': ti,
        'Delay': Di,
        'Service': S,
        'Departure': ci
    })

    return df, avg_delay, q_n, u_n

def run_simulation():
    try:
        n = int(total_customers_entry.get())
        A = list(map(float, interarrival_entry.get().split(',')))
        S = list(map(float, service_entry.get().split(',')))
    except:
        output_text.set("Invalid input. Please enter numbers correctly.")
        return

    df, avg_delay, q_n, u_n = simulate_queue(n, A, S)

    # Console output
    console_lines = ["Customer Arrival & Departure Times:"]
    for idx, row in df.iterrows():
        console_lines.append(f"{row['Customer']}: Arrival={row['Arrival']:.2f}, Departure={row['Departure']:.2f}")
    console_lines.append(f"\nAverage Delay: {avg_delay:.2f}")
    console_lines.append(f"Average Number in Queue: {q_n:.2f}")
    console_lines.append(f"Server Utilization: {u_n:.2f}")
    output_text.set("\n".join(console_lines))

    # Plot Gantt-style
    fig.clear()
    ax = fig.add_subplot(111)
    for idx, row in df.iterrows():
        # Wait time
        if row['Delay'] > 0:
            ax.barh(row['Customer'], row['Delay'], left=row['Arrival'], color='orange', label='Wait' if idx==0 else "")
        # Service time
        ax.barh(row['Customer'], row['Service'], left=row['Arrival'] + row['Delay'], color='green', label='Service' if idx==0 else "")
    ax.set_xlabel("Time")
    ax.set_ylabel("Customer")
    ax.set_title("Single Server Queue Simulation")
    ax.legend()
    canvas.draw()

# Tkinter GUI
root = tk.Tk()
root.title("Single Server Queue Visualization")

ttk.Label(root, text="Total Customers:").grid(row=0, column=0, sticky="w")
total_customers_entry = ttk.Entry(root)
total_customers_entry.insert(0, "5")
total_customers_entry.grid(row=0, column=1)

ttk.Label(root, text="Interarrival Times (comma separated):").grid(row=1, column=0, sticky="w")
interarrival_entry = ttk.Entry(root, width=30)
interarrival_entry.insert(0, "0.5,2.5,4.0,7.5,9.5")
interarrival_entry.grid(row=1, column=1)

ttk.Label(root, text="Service Times (comma separated):").grid(row=2, column=0, sticky="w")
service_entry = ttk.Entry(root, width=30)
service_entry.insert(0, "3,5,2,6,4")
service_entry.grid(row=2, column=1)

run_button = ttk.Button(root, text="Run Simulation", command=run_simulation)
run_button.grid(row=3, column=0, columnspan=2, pady=5)

# Console output
output_text = tk.StringVar()
console_label = ttk.Label(root, textvariable=output_text, justify="left")
console_label.grid(row=4, column=0, columnspan=2, sticky="w")

# Matplotlib Figure
fig = plt.Figure(figsize=(8,5))
canvas = FigureCanvasTkAgg(fig, master=root)
canvas.get_tk_widget().grid(row=5, column=0, columnspan=2)

root.mainloop()
