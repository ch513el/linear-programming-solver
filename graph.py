
import numpy as np
import plotly.graph_objects as go


# Check whether a point satisfies a constraint
def is_inside(point, a, b, operator, c):
    x, y = point
    value = a*x + b*y
    eps = 1e-9

    if operator == "<=":
        return value <= c + eps
    if operator == ">=":
        return value >= c - eps
    if operator == "=":
        return abs(value - c) <= eps

    raise ValueError("Invalid operator")


# Find the intersection of a segment and a line
def segment_intersection(p1, p2, a, b, c):
    f1 = a*p1[0] + b*p1[1] - c
    f2 = a*p2[0] + b*p2[1] - c

    denominator = f1 - f2

    if abs(denominator) < 1e-12:
        return p1

    t = f1 / denominator

    return (
        p1[0] + t*(p2[0] - p1[0]),
        p1[1] + t*(p2[1] - p1[1])
    )


# Clip a polygon with one inequality
def clip_polygon(polygon, a, b, operator, c):
    if not polygon:
        return []

    result = []

    previous = polygon[-1]
    previous_inside = is_inside(
        previous, a, b, operator, c
    )

    for current in polygon:
        current_inside = is_inside(
            current, a, b, operator, c
        )

        if current_inside != previous_inside:
            point = segment_intersection(
                previous, current, a, b, c
            )
            result.append(point)

        if current_inside:
            result.append(current)

        previous = current
        previous_inside = current_inside

    return result


# Calculate the feasible region inside the plot
def feasible_polygon(constraints, limit=6):

    # Start with the positive quadrant view
    polygon = [
        (0, 0),
        (limit, 0),
        (limit, limit),
        (0, limit)
    ]

    for a, b, operator, c in constraints:

        if operator == "=":
            # An equality represents two inequalities
            polygon = clip_polygon(
                polygon, a, b, "<=", c
            )
            polygon = clip_polygon(
                polygon, a, b, ">=", c
            )
        else:
            polygon = clip_polygon(
                polygon, a, b, operator, c
            )

        if not polygon:
            break

    return polygon


# Get the visible part of a constraint line
def line_points(a, b, c, limit=6):
    points = []

    if abs(b) > 1e-12:
        for x in (0, limit):
            y = (c - a*x) / b
            if -1e-9 <= y <= limit + 1e-9:
                points.append((x, max(0, min(limit, y))))

    if abs(a) > 1e-12:
        for y in (0, limit):
            x = (c - b*y) / a
            if -1e-9 <= x <= limit + 1e-9:
                points.append((max(0, min(limit, x)), y))

    # Remove duplicate points
    unique = []

    for p in points:
        if not any(
            abs(p[0]-q[0]) < 1e-9
            and abs(p[1]-q[1]) < 1e-9
            for q in unique
        ):
            unique.append(p)

    return unique[:2]


# Main plotting function
def plot_lp(constraints, result=None, limit=6):

    fig = go.Figure()

    # 1. Feasible region
    polygon = feasible_polygon(constraints, limit)

    if polygon:
        px = [p[0] for p in polygon]
        py = [p[1] for p in polygon]

        fig.add_trace(go.Scatter(
            x=px,
            y=py,
            fill="toself",
            fillcolor="rgba(0,180,100,0.25)",
            line=dict(color="green"),
            name="Feasible Region",
            mode="lines"
        ))

    # 2. Constraint lines
    for i, (a, b, operator, c) in enumerate(constraints):
        points = line_points(a, b, c, limit)

        if len(points) == 2:
            fig.add_trace(go.Scatter(
                x=[p[0] for p in points],
                y=[p[1] for p in points],
                mode="lines",
                name=f"{a}x + {b}y {operator} {c}"
            ))

    # 3. Optimal solution
    if result and result.get("status") == "Optimal":
        x_opt = result["x"]
        y_opt = result["y"]
        z_opt = result["z"]

        if x_opt is not None and y_opt is not None:
            fig.add_trace(go.Scatter(
                x=[x_opt],
                y=[y_opt],
                mode="markers+text",
                marker=dict(
                    color="red",
                    size=12
                ),
                text=[f"Optimal ({x_opt:.2f}, {y_opt:.2f})"],
                textposition="top right",
                name=f"Optimal Z = {z_opt:.2f}"
            ))

    # 4. Layout
    fig.update_layout(
        title="Linear Programming Graphical Solution",
        xaxis_title="x",
        yaxis_title="y",
        xaxis=dict(range=[0, limit]),
        yaxis=dict(range=[0, limit]),
        template="plotly_white",
        hovermode="closest"
    )

    fig.update_yaxes(
        scaleanchor="x",
        scaleratio=1
    )

    return fig


# Test the graph
if __name__ == "__main__":

    constraints = [
        (1, 1, "<=", 4),
        (1, 0, "<=", 2),
        (0, 1, "<=", 3)
    ]

    result = {
        "status": "Optimal",
        "x": 2.0,
        "y": 2.0,
        "z": 10.0
    }

    fig = plot_lp(constraints, result)

    fig.write_html(
        "graph_test.html",
        auto_open=True
    )
