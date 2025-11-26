# Install required packages before running:
# pip install dash plotly pandas

import dash
from dash import dcc, html
from dash.dependencies import Input, Output, State
import pandas as pd
import plotly.graph_objects as go
import numpy as np

# Create Dash app
app = dash.Dash(__name__)

app.layout = html.Div([
    html.H1("Single Server Queue Visualization"),

    html.Label("Total Customers:"),
    dcc.Input(id="total_customers", type="number", value=5, min=1),

    html.Label("Interarrival Times (comma separated):"),
    dcc.Input(id="interarrival_times", type="text", value="0.5,2.5,4.0,7.5,9.5"),

    html.Label("Service Times (comma separated):"),
    dcc.Input(id="service_times", type="text", value="3,5,2,6,4"),

    html.Button("Run Simulation", id="run_btn"),

    html.Hr(),

    dcc.Graph(id="queue_graph"),

    html.Div(id="console_output", style={'whiteSpace': 'pre-line', 'font-family': 'monospace'})
])

def simulate_queue(n, A, S):
    """
    Simulate single server queue and return data for visualization
    """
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
    
    # Average delay
    avg_delay = np.mean(Di)
    
    # Average number in queue (time-weighted)
    T_total = ci[-1] - ti[0]
    T_i = []
    for k in range(n):
        if k == 0:
            start = ti[0]
            end = ci[0]
            T_i.append(end - start)
        else:
            start = ti[k]
            end = ci[k]
            T_i.append(end - start)
    q_n = np.sum([i * T_i[i] for i in range(n)]) / T_total
    
    # Server utilization
    u_n = np.sum(S) / T_total
    
    # Prepare dataframe for plotting
    df = pd.DataFrame({
        'Customer': [f"C{i+1}" for i in range(n)],
        'Arrival': ti,
        'Delay': Di,
        'Service': S,
        'Departure': ci
    })
    
    return df, avg_delay, q_n, u_n

@app.callback(
    [Output("queue_graph", "figure"),
     Output("console_output", "children")],
    [Input("run_btn", "n_clicks")],
    [State("total_customers", "value"),
     State("interarrival_times", "value"),
     State("service_times", "value")]
)
def update_simulation(n_clicks, n_customers, interarrival_str, service_str):
    if not n_clicks:
        return go.Figure(), ""
    
    # Parse inputs
    A = list(map(float, interarrival_str.split(',')))
    S = list(map(float, service_str.split(',')))
    
    df, avg_delay, q_n, u_n = simulate_queue(n_customers, A, S)
    
    # Plot Gantt-style chart for visualization
    fig = go.Figure()
    for idx, row in df.iterrows():
        # Queue wait time
        if row['Delay'] > 0:
            fig.add_trace(go.Bar(
                x=[row['Delay']],
                y=[row['Customer']],
                base=row['Arrival'],
                name=f"{row['Customer']} Wait",
                marker=dict(color='orange'),
                orientation='h',
                hovertemplate="Wait: %{x} min"
            ))
        # Service time
        fig.add_trace(go.Bar(
            x=[row['Service']],
            y=[row['Customer']],
            base=row['Arrival'] + row['Delay'],
            name=f"{row['Customer']} Service",
            marker=dict(color='green'),
            orientation='h',
            hovertemplate="Service: %{x} min"
        ))
    
    fig.update_layout(
        barmode='stack',
        title="Single Server Queue Simulation",
        xaxis_title="Time",
        yaxis_title="Customer",
        xaxis=dict(range=[0, df['Departure'].max()+2])
    )
    
    # Console output
    console_text = "Customer Arrival & Departure Times:\n"
    for idx, row in df.iterrows():
        console_text += f"{row['Customer']}: Arrival = {row['Arrival']:.2f}, Departure = {row['Departure']:.2f}\n"
    
    console_text += f"\nAverage Delay in Queue: {avg_delay:.2f}\n"
    console_text += f"Average Number in Queue: {q_n:.2f}\n"
    console_text += f"Server Utilization: {u_n:.2f}"
    
    return fig, console_text

if __name__ == "__main__":
    # Use app.run instead of deprecated run_server
    app.run(debug=True)
