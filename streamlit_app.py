# Streamlit app to visualize g(x) = (x^2 - 1) / (x - 1) and demonstrate limits

import streamlit as st
import numpy as np
import plotly.graph_objects as go
import math

# Function definition
def g(x):
    return (x**2 - 1) / (x - 1) if x != 1 else np.inf  # Handle the limit at x=1

# Streamlit app layout
st.markdown(r"# Graph of $g(x)=\frac{x^{2}-1}{x-1}$")
st.write("Enter a value for x between 0 and 2 (up to three decimal places):")

# Also show the formula in display mode below the title for clarity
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
        # Prevent recording duplicate submissions (consider floating point precision)
        exists = any(math.isclose(x_input, v, rel_tol=1e-9, abs_tol=1e-9) for v in st.session_state.x_values)
        if not exists:
            st.session_state.x_values.append(x_input)
            st.session_state.last_index = len(st.session_state.x_values) - 1
        else:
            st.info('같은 값이 이미 제출되어 기록되지 않습니다.')

# Prepare data for plotting: plot g(x) on a wide domain (all real numbers except x=1)
# but keep the initial viewport focused on the student input domain [0,2].
plot_x_range = np.linspace(-10, 10, 2000)
plot_y_values = [g(x) if x != 1 else np.nan for x in plot_x_range]

# Note: Plotly's built-in zoom/drag tools are used; custom zoom buttons removed.

# Create Plotly figure for interactive zooming
fig = go.Figure()

# main function line
fig.add_trace(go.Scatter(x=plot_x_range, y=plot_y_values, mode='lines', name='g(x)', line=dict(color='blue')))

# vertical limit line at x=1
fig.add_shape(type='line', x0=1, x1=1, y0=-100, y1=100, line=dict(color='red', width=2, dash='dash'))

# Add x-axis (y=0) and y-axis (x=0) reference lines so axes are visible on the plot
fig.add_shape(type='line', x0=-100, x1=100, y0=0, y1=0, line=dict(color='black', width=1, dash='solid'))
fig.add_shape(type='line', x0=0, x1=0, y0=-100, y1=100, line=dict(color='black', width=1, dash='solid'))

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
        prev_y = [g(x) if x != 1 else np.nan for x in prev]
        fig.add_trace(go.Scatter(x=prev, y=prev_y, mode='markers', name='Previous Inputs', marker=dict(color='orange', size=10)))
    if new:
        new_y = [g(x) if x != 1 else np.nan for x in new]
        fig.add_trace(go.Scatter(x=new, y=new_y, mode='markers', name='Most Recent Input', marker=dict(color='red', size=12, symbol='diamond')))

# Layout adjustments
fig.update_layout(title='Graph of g(x) with Input Points', xaxis_title='x', yaxis_title='g(x)', height=600)
# default axis ranges to focus on g(x) for first view (students input 0..2)
# show the curve clearly on initial load; user zoom buttons will still override x-axis
fig.update_xaxes(range=[0, 2])
fig.update_yaxes(range=[0.5, 3.5])

# Display plot and a right-side panel listing submitted x values.
left_col, right_col = st.columns([3, 1])

# Right column: submitted x list and selection control
with right_col:
    st.subheader('Submitted x values')
    if x_vals:
        # Show the list sorted by value (작은 수 -> 큰 수)
        sorted_vals = sorted(x_vals)
        # Add a '선택 없음' option at the top so 사용자가 선택 해제 버튼 없이도 비선택 상태로 둘 수 있음
        options = ['선택 없음'] + [f"{i+1}: {v:.3f}" for i, v in enumerate(sorted_vals)]

        # Previously selected value (stored as float) if any
        prev_selected = st.session_state.get('selected_value', None)

        # Determine default index for radio from prev_selected (0 -> '선택 없음')
        default_index = 0
        if prev_selected is not None:
            for i, v in enumerate(sorted_vals):
                if math.isclose(v, prev_selected, rel_tol=1e-9, abs_tol=1e-9):
                    default_index = i + 1
                    break

        selected_label = st.radio('목록에서 선택', options, index=default_index, key='selected_radio')

        # Update selected_value in session state based on radio selection
        try:
            sel_idx = options.index(selected_label)
            if sel_idx == 0:
                st.session_state['selected_value'] = None
            else:
                st.session_state['selected_value'] = sorted_vals[sel_idx - 1]
        except Exception:
            st.session_state['selected_value'] = None
    else:
        st.write('아직 제출된 값이 없습니다.')

    st.markdown('---')
    st.markdown('**설명**')
    st.write('목록은 값 기준으로 오름차순 정렬됩니다. 선택하면 동일한 값의 제출 점(모두)이 초록색으로 강조됩니다.')

# If a submitted x is selected, add a green marker on the figure
selected_value = st.session_state.get('selected_value', None)
if selected_value is not None:
    # highlight all submitted points equal to the selected value (handle floating precision)
    match_indices = [i for i, v in enumerate(x_vals) if math.isclose(v, selected_value, rel_tol=1e-9, abs_tol=1e-9)]
    if match_indices:
        xs = [x_vals[i] for i in match_indices]
        ys = [g(x) if x != 1 else np.nan for x in xs]
        # Make green marker slightly larger than orange (10) but smaller than previous 14
        fig.add_trace(go.Scatter(x=xs, y=ys, mode='markers', name='Selected',
                                 marker=dict(color='green', size=12, symbol='circle')))

with left_col:
    # Show the plot (use_container_width kept for backward compatibility)
    try:
        st.plotly_chart(fig, width='stretch')
    except Exception:
        st.plotly_chart(fig, use_container_width=True)