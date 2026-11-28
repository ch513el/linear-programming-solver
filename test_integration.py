
from solver import solve_lp
from graph import plot_lp

# Objective function
objective = (3, 2)

# Constraints
constraints = [
    (1, 1, "<=", 4),
    (1, 0, "<=", 2),
    (0, 1, "<=", 3)
]

# Solve with PuLP
result = solve_lp(
    objective,
    constraints,
    "Maximize"
)

print("Result:", result)

# Generate the graph
fig = plot_lp(
    constraints,
    result
)

fig.write_html(
    "graph_test.html",
    auto_open=True
)

