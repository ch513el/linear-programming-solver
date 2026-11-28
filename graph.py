
import numpy as np
import plotly.graph_objects as go


# --------------------------------------------------
# 1. Check whether a point satisfies a constraint
# --------------------------------------------------

def is_inside(point, a, b, operator, c):
    x, y = point

    value = a * x + b * y
    tolerance = 1e-8 * (
        1 + abs(value) + abs(c)
    )

    if operator == "<=":
        return value <= c + tolerance

    elif operator == ">=":
        return value >= c - tolerance

    elif operator == "=":
        return abs(value - c) <= tolerance

    else:
        raise ValueError("Invalid constraint operator")


# --------------------------------------------------
# 2. Calculate the intersection of two lines
# --------------------------------------------------

def line_intersection(line1, line2):

    a1, b1, c1 = line1
    a2, b2, c2 = line2

    matrix = np.array([
        [a1, b1],
        [a2, b2]
    ], dtype=float)

    values = np.array([c1, c2], dtype=float)

    determinant = np.linalg.det(matrix)

    norm1 = np.hypot(a1, b1)
    norm2 = np.hypot(a2, b2)

    if norm1 == 0 or norm2 == 0:
        return None

    # Parallel or coincident lines
    if abs(determinant) < 1e-12 * norm1 * norm2:
        return None

    point = np.linalg.solve(matrix, values)

    return tuple(point)


# --------------------------------------------------
# 3. Remove duplicate points
# --------------------------------------------------

def unique_points(points):

    unique = []

    for p in points:

        if not any(
            np.linalg.norm(
                np.array(p) - np.array(q)
            ) < 1e-7 * (
                1 + max(
                    np.linalg.norm(p),
                    np.linalg.norm(q)
                )
            )
            for q in unique
        ):
            unique.append(p)

    return unique


# --------------------------------------------------
# 4. Calculate the feasible region
# --------------------------------------------------

def feasible_polygon(constraints, limit):

    # Plot boundaries
    boundaries = [
        (1, 0, 0),         # x = 0
        (0, 1, 0),         # y = 0
        (1, 0, limit),     # x = limit
        (0, 1, limit)      # y = limit
    ]

    # Add constraint boundary lines
    for a, b, operator, c in constraints:
        if abs(a) > 1e-12 or abs(b) > 1e-12:
            boundaries.append((a, b, c))

    points = []

    # Find all pairwise intersections
    for i in range(len(boundaries)):

        for j in range(i + 1, len(boundaries)):

            point = line_intersection(
                boundaries[i],
                boundaries[j]
            )

            if point is None:
                continue

            x, y = point

            # Check plot boundaries
            if not (
                -1e-8 <= x <= limit + 1e-8
                and -1e-8 <= y <= limit + 1e-8
            ):
                continue

            # Check all constraints
            valid = all(
                is_inside(point, a, b, op, c)
                for a, b, op, c in constraints
            )

            if valid:
                points.append((
                    float(np.clip(x, 0, limit)),
                    float(np.clip(y, 0, limit))
                ))

    points = unique_points(points)

    if len(points) <= 2:
        return points

    # Sort vertices around the center
    center = np.mean(points, axis=0)

    points.sort(
        key=lambda p: np.arctan2(
            p[1] - center[1],
            p[0] - center[0]
        )
    )

    return points


# --------------------------------------------------
# 5. Automatically choose graph limits
# --------------------------------------------------

def get_plot_limit(constraints, result=None):

    values = [6.0]

    for a, b, operator, c in constraints:

        if abs(a) > 1e-12:
            intercept = c / a
            if intercept > 0:
                values.append(intercept)

        if abs(b) > 1e-12:
            intercept = c / b
            if intercept > 0:
                values.append(intercept)

    # Include intersections between constraint lines
    for i in range(len(constraints)):
        for j in range(i + 1, len(constraints)):

            c1 = constraints[i]
            c2 = constraints[j]

            point = line_intersection(
                (c1[0], c1[1], c1[3]),
                (c2[0], c2[1], c2[3])
            )

            if point is not None:
                x, y = point

                if x >= 0 and y >= 0:
                    if all(
                        is_inside(point, a, b, op, c)
                        for a, b, op, c in constraints
                    ):
                        values.extend([x, y])

    # Include the optimal point
    if result and result.get("status") == "Optimal":

        for variable in ("x", "y"):

            value = result.get(variable)

            if value is not None:
                values.append(abs(value))

    return 1.25 * max(values)


# --------------------------------------------------
# 6. Get visible points on a constraint line
# --------------------------------------------------

def line_points(a, b, c, limit):

    # No drawable line for 0x + 0y = c
    if abs(a) < 1e-12 and abs(b) < 1e-12:
        return []

    boundaries = [
        (1, 0, 0),
        (0, 1, 0),
        (1, 0, limit),
        (0, 1, limit)
    ]

    points = []

    for boundary in boundaries:

        point = line_intersection(
            (a, b, c),
            boundary
        )

        if point is None:
            continue

        x, y = point

        if (
            -1e-8 <= x <= limit + 1e-8
            and -1e-8 <= y <= limit + 1e-8
        ):
            points.append((
                float(np.clip(x, 0, limit)),
                float(np.clip(y, 0, limit))
            ))

    points = unique_points(points)

    if len(points) < 2:
        return points

    # Use the farthest two points
    best_pair = None
    max_distance = -1

    for i in range(len(points)):
        for j in range(i + 1, len(points)):

            distance = np.linalg.norm(
                np.array(points[i]) -
                np.array(points[j])
            )

            if distance > max_distance:
                max_distance = distance
                best_pair = [points[i], points[j]]

    return best_pair


# --------------------------------------------------
# 7. Create the graphical solution
# --------------------------------------------------

def plot_lp(constraints, result=None, limit=None):

    if limit is None:
        limit = get_plot_limit(constraints, result)

    fig = go.Figure()

    # Calculate feasible region
    polygon = feasible_polygon(
        constraints,
        limit
    )

    # ----------------------------------------------
    # A. Display feasible region
    # ----------------------------------------------

    if len(polygon) >= 3:

        px = [p[0] for p in polygon]
        py = [p[1] for p in polygon]

        fig.add_trace(go.Scatter(
            x=px,
            y=py,
            fill="toself",
            fillcolor="rgba(0,180,100,0.25)",
            line=dict(
                color="green",
                width=2
            ),
            mode="lines",
            name="Visible Feasible Region"
        ))

    elif len(polygon) == 2:

        fig.add_trace(go.Scatter(
            x=[p[0] for p in polygon],
            y=[p[1] for p in polygon],
            mode="lines+markers",
            line=dict(
                color="green",
                width=4
            ),
            marker=dict(
                color="green",
                size=9
            ),
            name="Feasible Segment"
        ))

    elif len(polygon) == 1:

        fig.add_trace(go.Scatter(
            x=[polygon[0][0]],
            y=[polygon[0][1]],
            mode="markers",
            marker=dict(
                color="green",
                size=11
            ),
            name="Feasible Point"
        ))

    # ----------------------------------------------
    # B. Display constraint lines
    # ----------------------------------------------

    for i, (a, b, operator, c) in enumerate(constraints):

        points = line_points(
            a, b, c, limit
        )

        if len(points) == 2:

            fig.add_trace(go.Scatter(
                x=[p[0] for p in points],
                y=[p[1] for p in points],
                mode="lines",
                line=dict(width=2),
                name=(
                    f"C{i+1}: "
                    f"{a:g}x + {b:g}y "
                    f"{operator} {c:g}"
                )
            ))

    # ----------------------------------------------
    # C. Display visible vertices
    # ----------------------------------------------

    if len(polygon) >= 1:

        fig.add_trace(go.Scatter(
            x=[p[0] for p in polygon],
            y=[p[1] for p in polygon],
            mode="markers",
            marker=dict(
                color="green",
                size=7
            ),
            name="Visible Region Vertices"
        ))

    # ----------------------------------------------
    # D. Display the optimal solution from PuLP
    # ----------------------------------------------

    if result and result.get("status") == "Optimal":

        x_opt = result.get("x")
        y_opt = result.get("y")
        z_opt = result.get("z")

        if (
            x_opt is not None
            and y_opt is not None
        ):

            fig.add_trace(go.Scatter(
                x=[x_opt],
                y=[y_opt],
                mode="markers+text",
                marker=dict(
                    color="red",
                    size=13
                ),
                text=[
                    f"Optimal ({x_opt:.2f}, {y_opt:.2f})"
                ],
                textposition="top right",
                name=(
                    f"Optimal Z = {z_opt:.2f}"
                    if z_opt is not None
                    else "Optimal Point"
                )
            ))

    # ----------------------------------------------
    # E. Configure graph appearance
    # ----------------------------------------------

    fig.update_layout(
        title="Linear Programming Graphical Solution",
        xaxis_title="x",
        yaxis_title="y",
        template="plotly_white",
        hovermode="closest",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0
        ),
        margin=dict(
            l=40,
            r=40,
            t=100,
            b=40
        )
    )

    # Fix axes to the positive quadrant
    fig.update_xaxes(
        range=[0, limit],
        autorange=False,
        zeroline=True,
        showgrid=True
    )

    fig.update_yaxes(
        range=[0, limit],
        autorange=False,
        zeroline=True,
        showgrid=True
    )

    return fig


# --------------------------------------------------
# 8. Test the graph independently
# --------------------------------------------------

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

    fig = plot_lp(
        constraints,
        result
    )

    fig.write_html(
        "graph_test.html",
        auto_open=True
    )
