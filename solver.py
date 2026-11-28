
import pulp


def solve_lp(objective, constraints, optimization="Maximize"):

    # 1. Choose optimization type
    sense = (
        pulp.LpMaximize
        if optimization == "Maximize"
        else pulp.LpMinimize
    )

    # 2. Create the model
    model = pulp.LpProblem("LP_Solver", sense)

    # 3. Create decision variables
    x = model.add_variable("x", lowBound=0)
    y = model.add_variable("y", lowBound=0)

    # 4. Objective function
    a, b = objective
    model += a*x + b*y, "Objective"

    # 5. Add constraints
    for i, (a, b, operator, c) in enumerate(constraints):

        expression = a*x + b*y

        if operator == "<=":
            model += expression <= c, f"Constraint_{i+1}"

        elif operator == ">=":
            model += expression >= c, f"Constraint_{i+1}"

        elif operator == "=":
            model += expression == c, f"Constraint_{i+1}"

        else:
            raise ValueError("Invalid operator")

    # 6. Solve
    result = model.solve()

    # 7. Return results
    status = result.status_str

    if status == "Optimal":
        return {
            "status": status,
            "x": pulp.value(x),
            "y": pulp.value(y),
            "z": pulp.value(model.objective)
        }

    return {
        "status": status,
        "x": None,
        "y": None,
        "z": None
    }


# Test example
if __name__ == "__main__":

    objective = (3, 2)

    constraints = [
        (1, 1, "<=", 4),
        (1, 0, "<=", 2),
        (0, 1, "<=", 3)
    ]

    result = solve_lp(
        objective,
        constraints,
        "Maximize"
    )

    print(result)
