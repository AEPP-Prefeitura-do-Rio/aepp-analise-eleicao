import streamlit as st
import plotly.graph_objects as go
import numpy as np

def hex_to_rgb(hex_color):
    """Converts a hex color string to an RGB tuple."""
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))

def interpolate_color(norm_val, rgb_colors):
    """Interpolates a color from a list of RGB colors based on a normalized value."""
    num_colors = len(rgb_colors)
    if num_colors == 0:
        return (0, 0, 0) # Default to black if no colors
    if num_colors == 1:
        return rgb_colors[0]

    # Calculate which two colors to interpolate between
    # Each segment has a length of 1.0 / (num_colors - 1)
    segment_length = 1.0 / (num_colors - 1)
    segment_index = int(norm_val / segment_length)

    # Clamp segment_index to ensure it's within bounds (0 to num_colors - 2)
    segment_index = min(segment_index, num_colors - 2)

    color_start = rgb_colors[segment_index]
    color_end = rgb_colors[segment_index + 1]

    # Calculate the ratio within the current segment
    # Avoid division by zero if segment_length is 0 (only if num_colors=1, handled above)
    if segment_length == 0:
        ratio_in_segment = 0
    else:
        ratio_in_segment = (norm_val - (segment_index * segment_length)) / segment_length

    r = int(color_start[0] * (1 - ratio_in_segment) + color_end[0] * ratio_in_segment)
    g = int(color_start[1] * (1 - ratio_in_segment) + color_end[1] * ratio_in_segment)
    b = int(color_start[2] * (1 - ratio_in_segment) + color_end[2] * ratio_in_segment)

    return (r, g, b)

def create_gradient_bar_figure(max_value: float, bar_height: float = 0.3, title: str = "Gradient Bar", left_label: str = "", right_label: str = ""):
    """
    Creates a horizontal bar with a color gradient using Plotly and returns the figure.

    Args:
        max_value (float): The maximum possible value for the bar (determines length).
        bar_height (float): The height of the bar (between 0 and 1).
        title (str): The title to display above the bar.
        left_label (str): Text to display on the left side of the bar (x-axis start).
        right_label (str): Text to display on the right side of the bar (x-axis end).
    """
    if max_value <= 0:
        st.error("max_value must be greater than 0.")
        return go.Figure() # Return an empty figure on error

    # Define the new color palette
    hex_colors = ["#264653", "#2a9d8f", "#e9c46a", "#f4a261", "#e76f51", "#e63946"]
    rgb_colors = [hex_to_rgb(c) for c in hex_colors]

    traces = []
    num_segments = 200 # Number of small bar segments to create the gradient
    segment_width = max_value / num_segments

    # Create multiple go.Bar traces to form the gradient
    for i in range(num_segments):
        segment_start_x = i * segment_width
        # Use the midpoint of the segment to determine its color
        segment_mid_x = segment_start_x + (segment_width / 2)
        norm_val_for_color = segment_mid_x / max_value
        r, g, b = interpolate_color(norm_val_for_color, rgb_colors)

        traces.append(go.Bar(
            x=[segment_width], # The width of this individual bar segment
            y=[0.5], # Y-position for the bar (constant for horizontal bar)
            base=segment_start_x, # The starting X position for this bar segment
            orientation='h', # Make it a horizontal bar
            marker=dict(color=f'rgb({r},{g},{b})'),
            width=bar_height, # Height of the overall bar
            hoverinfo='none', # No hover information for these small segments
            showlegend=False
        ))

    fig = go.Figure(data=traces)

    divisor = 10
    fig.update_layout(
        # title_text=title,
        # title_x=0.5, # Center the title
        xaxis=dict(
            range=[0, max_value],
            showgrid=False,
            zeroline=False,
            showticklabels=True, # Show x-axis labels
            tickmode='array',    # Use an array for ticks
            tickvals=[max_value/divisor, (divisor-1)*max_value/divisor], # Positions for the custom labels
            ticktext=[left_label, right_label], # The custom labels
            title_text="",       # Remove x-axis title
            side='bottom',       # Place labels below the bar
            tickfont=dict(size=12, color='black') # Adjust font size and color
        ),
        yaxis=dict(
            range=[0, 1], # Keep y-axis small to make it look like a bar
            showgrid=False,
            zeroline=False,
            showticklabels=False
        ),
        margin=dict(l=1, r=1, t=20, b=20), # Increased bottom margin for labels
        height=60, # Adjust overall figure height to be shorter
        plot_bgcolor='rgba(0,0,0,0)', # Transparent background
        paper_bgcolor='rgba(0,0,0,0)', # Transparent paper background
        barmode='stack' # Crucial for stacking the small bar segments horizontally
    )
    return fig

if __name__ == "__main__":
    # --- Streamlit App ---
    st.set_page_config(layout="centered")
    st.title("Simplified Horizontal Gradient Bar in Streamlit")

    # Example usage of the simplified bar with labels on the x-axis
    fig1 = create_gradient_bar_figure(
        max_value=100.0,
        bar_height=1,
        title="My Awesome Gradient Bar",
        left_label="Menos votos",
        right_label="Mais votos"
    )
    st.plotly_chart(fig1, use_container_width=True)

    st.markdown("---")