
import numpy as np
import plotly.graph_objects as go


# 1. Check if a point satisfies a constraint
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


# 2. Intersection between a segment and a line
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


# 3. Clip a polygon with one inequality
def clip_polygon(polygon, a, b, operator, c):
    if not polygon:
        return []

    result = []
    previous = polygon[-1]

    for current in polygon:
        prev_inside = is_inside(
            previous, a, b, operator, c
        )
        curr_inside = is_inside(
            current, a, b, operator, c
        )

        if prev_inside != curr_inside:
            result.append(
                segment_intersection(
                    previous, current, a, b, c
                )
            )

        if curr_inside:
            result.append(current)

        previous = current

    # Remove consecutive duplicate points
    unique = []

    for p in result:
        if not unique or np.linalg.norm(
            np.array(p) - np.array(unique[-1])
        ) > 1e-8:
            unique.append(p)

    if len(unique) > 1 and np.linalg.norm(
        np.array(unique[0]) - np.array(unique[-1])
    ) < 1e-8:
        unique.pop()

    return unique


# 4. Calculate the visible feasible region
def feasible_polygon(constraints, limit):

    polygon = [
        (0, 0),
        (limit, 0),
        (limit, limit),
        (0, limit)
    ]

    for a, b, operator, c in constraints:

        if operator == "=":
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


# 5. Calculate a useful display limit
def get_plot_limit(constraints, result=None):
    values = [6.0]

    for a, b, operator, c in constraints:
        if abs(a) > 1e-12:
            intercept = c/a
            if intercept > 0:
                values.append(intercept)

        if abs(b) > 1e-12:
            intercept = c/b
            if intercept > 0:
                values.append(intercept)

    if result and result.get("status") == "Optimal":
        for key in ("x", "y"):
            value = result.get(key)
            if value is not None:
                values.append(abs(value))

    return 1.25 * max(values)


# 6. Find where a line crosses the plot boundaries
def line_points(a, b, c, limit):
    points = []

    if abs(b) > 1e-12:
        for x in (0, limit):
            y = (c - a*x)/b
            if -1e-9 <= y <= limit + 1e-9:
                points.append((x, np.clip(y, 0, limit)))

    if abs(a) > 1e-12:
        for y in (0, limit):
            x = (c - b*y)/a
            if -1e-9 <= x <= limit + 1e-9:
                points.append((np.clip(x, 0, limit), y))

    unique = []

    for p in points:
        if not any(
            np.linalg.norm(np.array(p)-np.array(q)) < 1e-8
            for q in unique
        ):
            unique.append(p)

    return unique[:2]


# 7. Create the main interactive graph
def plot_lp(constraints, result=None, limit=None):

    if limit is None:
        limit = get_plot_limit(constraints, result)

    fig = go.Figure()
    polygon = feasible_polygon(constraints, limit)

    # Feasible region
    if len(polygon) >= 3:
        px = [p[0] for p in polygon]
        py = [p[1] for p in polygon]

        fig.add_trace(go.Scatter(
            x=px,
            y=py,
            fill="toself",
            fillcolor="rgba(0,180,100,0.25)",
            line=dict(color="green", width=2),
            name="Feasible Region",
            mode="lines"
        ))

    # Constraint boundaries
    for a, b, operator, c in constraints:
        points = line_points(a, b, c, limit)

        if len(points) == 2:
            fig.add_trace(go.Scatter(
                x=[p[0] for p in points],
                y=[p[1] for p in points],
                mode="lines",
                name=f"{a}x + {b}y {operator} {c}"
            ))

    # Feasible polygon vertices within the view
    # These may include artificial plot-boundary corners.
    if len(polygon) >= 3:
        fig.add_trace(go.Scatter(
            x=[p[0] for p in polygon],
            y=[p[1] for p in polygon],
            mode="markers",
            marker=dict(size=7, color="green"),
            name="Visible Region Vertices"
        ))

    # Optimal point from PuLP
    if result and result.get("status") == "Optimal":
        x_opt = result.get("x")
        y_opt = result.get("y")
        z_opt = result.get("z")

        if x_opt is not None and y_opt is not None:
            label = f"Optimal ({x_opt:.2f}, {y_opt:.2f})"

            fig.add_trace(go.Scatter(
                x=[x_opt],
                y=[y_opt],
                mode="markers+text",
                marker=dict(color="red", size=13),
                text=[label],
                textposition="top right",
                name=f"Optimal Z = {z_opt:.2f}"
            ))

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


# 8. Test the graph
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
