import random, math

def poisson_knuth(lmbda):
    L = math.exp(-lmbda)
    k = 0
    p = 1.0
    while True:
        k += 1
        p *= random.random()
        if p <= L:
            return k - 1

def simulate_policy(s, S, n_months, I0, K, i_cost, h, pi, lambda_d, seed=None):
    if seed is not None:
        random.seed(seed)
    t = 0.0
    I = I0
    area_pos = 0.0
    area_neg = 0.0
    last_event_time = 0.0
    orders = []
    total_ordering_setup = 0.0
    total_ordering_units = 0.0
    for month in range(n_months):
        month_start = float(month)
        month_end = month_start + 1.0
        dt = month_start - last_event_time
        if dt > 0:
            if I >= 0: area_pos += I * dt
            else: area_neg += (-I) * dt
            last_event_time = month_start
            t = month_start
        if I < s:
            qty = S - I
            lead = random.uniform(0.5, 1.0)
            arrival = t + lead
            orders.append((arrival, qty))
            total_ordering_setup += K
            total_ordering_units += qty
        arrivals_due = [o for o in orders if o[0] <= month_start]
        if arrivals_due:
            arrivals_due.sort()
            for arr_time, qty in arrivals_due:
                dt = arr_time - last_event_time
                if dt > 0:
                    if I >= 0: area_pos += I * dt
                    else: area_neg += (-I) * dt
                    last_event_time = arr_time
                backlog = -I if I < 0 else 0
                if backlog > 0:
                    used = min(backlog, qty)
                    I += used
                    qty -= used
                I += qty
            orders = [o for o in orders if o[0] > month_start]
        k_dem = poisson_knuth(lambda_d)
        demand_times = [month_start + random.random() for _ in range(k_dem)]
        demand_times.sort()
        in_month_arrivals = [o for o in orders if month_start < o[0] <= month_end]
        events = []
        for dtm in demand_times: events.append((dtm, 'd', 1))
        for arr_time, qty in in_month_arrivals: events.append((arr_time, 'a', qty))
        events.sort(key=lambda x: x[0])
        for ev_time, ev_type, ev_qty in events:
            dt = ev_time - last_event_time
            if dt > 0:
                if I >= 0: area_pos += I * dt
                else: area_neg += (-I) * dt
                last_event_time = ev_time
            t = ev_time
            if ev_type == 'd':
                I -= ev_qty
            else:
                qty = ev_qty
                backlog = -I if I < 0 else 0
                if backlog > 0:
                    used = min(backlog, qty)
                    I += used
                    qty -= used
                I += qty
        orders = [o for o in orders if not (month_start < o[0] <= month_end)]
        dt = month_end - last_event_time
        if dt > 0:
            if I >= 0: area_pos += I * dt
            else: area_neg += (-I) * dt
            last_event_time = month_end
            t = month_end
    avg_holding = area_pos / n_months
    avg_backlog = area_neg / n_months
    avg_holding_cost_per_month = h * avg_holding
    avg_shortage_cost_per_month = pi * avg_backlog
    avg_ordering_cost_per_month = (total_ordering_setup + i_cost * total_ordering_units) / n_months
    total_avg_cost_per_month = avg_ordering_cost_per_month + avg_holding_cost_per_month + avg_shortage_cost_per_month
    return {
        's': s,
        'S': S,
        'avg_holding_units': avg_holding,
        'avg_backlog_units': avg_backlog,
        'avg_holding_cost': avg_holding_cost_per_month,
        'avg_shortage_cost': avg_shortage_cost_per_month,
        'avg_ordering_cost': avg_ordering_cost_per_month,
        'total_avg_cost': total_avg_cost_per_month
    }

n_months = int(input("Months (default 40): ") or "40")
I0 = int(input("Initial inventory I(0) (default 60): ") or "60")
K = float(input("Setup cost K (default 32): ") or "32")
i_cost = float(input("Incremental cost i (default 3): ") or "3")
h = float(input("Holding cost h (default 2): ") or "2")
pi = float(input("Backlog cost pi (default 5): ") or "5")
lambda_d = float(input("Average monthly demand lambda (default 20): ") or "20")
seed_input = input("Random seed (enter to skip): ")
seed = int(seed_input) if seed_input.strip() else None

s_list = input("Enter 3 s values space-separated (default: 20 40 60): ") or "20 40 60"
S_list = input("Enter 3 S values space-separated (default: 80 100 120): ") or "80 100 120"
s_values = list(map(int, s_list.split()))
S_values = list(map(int, S_list.split()))

results = []
for s in s_values:
    for S in S_values:
        if S > s:
            r = simulate_policy(s, S, n_months, I0, K, i_cost, h, pi, lambda_d, seed)
            results.append(r)

results.sort(key=lambda r: r['total_avg_cost'])
for r in results:
    print(f"{r['s']=}, {r['S']=}, avg_holding_units={r['avg_holding_units']:.2f}, avg_backlog_units={r['avg_backlog_units']:.2f}, avg_holding_cost={r['avg_holding_cost']:.2f}, avg_shortage_cost={r['avg_shortage_cost']:.2f}, avg_ordering_cost={r['avg_ordering_cost']:.2f}, total_avg_cost={r['total_avg_cost']:.2f}")
