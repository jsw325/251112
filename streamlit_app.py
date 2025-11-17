# Streamlit app to visualize g(x) = (x^2 - 1) / (x - 1) and demonstrate limits

import streamlit as st
import numpy as np
import plotly.graph_objects as go

# Function definition
def g(x):
    return (x**2 - 1) / (x - 1) if x != 1 else np.inf  # Handle the limit at x=1

# Streamlit app layout
st.title("Graph of g(x) = (x^2 - 1) / (x - 1)")
st.write("Enter a value for x between 0 and 2 (up to three decimal places):")

st.latex(r"g(x)=\frac{x^{2}-1}{x-1}")
# Input for x value
x_input = st.number_input("x value", min_value=0.0, max_value=2.0, format="%.3f")

# Store previous inputs
if 'x_values' not in st.session_state:
    st.session_state.x_values = []

# Track last submitted index for coloring
if 'last_index' not in st.session_state:
    st.session_state.last_index = None

# Button to submit the input
if st.button("Submit"):
    if 0 <= x_input <= 2:
        st.session_state.x_values.append(x_input)
        st.session_state.last_index = len(st.session_state.x_values) - 1

# Prepare data for plotting (avoid x==1 to prevent infinite values)
x_range = np.linspace(0, 2, 800)
y_values = [g(x) if x != 1 else np.nan for x in x_range]

# Zoom control: allow user to jump to a close neighborhood around x=1
if 'x_axis_range' not in st.session_state:
    st.session_state.x_axis_range = None

col1, col2 = st.columns(2)
with col1:
    if st.button("Zoom: 1 ± 0.005"):
        st.session_state.x_axis_range = [0.995, 1.005]
with col2:
    if st.button("Reset Zoom"):
        st.session_state.x_axis_range = None

# Create Plotly figure for interactive zooming
fig = go.Figure()

# main function line
fig.add_trace(go.Scatter(x=x_range, y=y_values, mode='lines', name='g(x)', line=dict(color='blue')))

# vertical limit line at x=1
fig.add_shape(type='line', x0=1, x1=1, y0=-100, y1=100, line=dict(color='red', width=2, dash='dash'))

# Plot previous inputs and the most recent input with different colors
x_vals = st.session_state.get('x_values', [])
last_idx = st.session_state.get('last_index', None)
if x_vals:
    if last_idx is None:
        prev = x_vals
        new = []
    else:
        prev = x_vals[:last_idx]
        new = [x_vals[last_idx]]
    if prev:
        fig.add_trace(go.Scatter(x=prev, y=[g(x) for x in prev], mode='markers', name='Previous Inputs', marker=dict(color='orange', size=10)))
    if new:
        fig.add_trace(go.Scatter(x=new, y=[g(x) for x in new], mode='markers', name='Most Recent Input', marker=dict(color='red', size=12, symbol='diamond')))

# Layout adjustments
fig.update_layout(title='Graph of g(x) with Input Points', xaxis_title='x', yaxis_title='g(x)', height=600)
# default y-range for better visibility
fig.update_yaxes(range=[-10, 10])

# Apply x-axis range from session state if set
if st.session_state.x_axis_range is not None:
    fig.update_xaxes(range=st.session_state.x_axis_range)

st.plotly_chart(fig, use_container_width=True)