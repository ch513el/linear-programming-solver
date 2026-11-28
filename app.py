
# Import libraries
import streamlit as st

# Import our own Python functions
from solver import solve_lp
from graph import plot_lp


# 1. Configure the page
st.set_page_config(
    page_title="LP Graphical Solver",
    page_icon="📊",
    layout="wide"
)

# 2. Application title
st.title("📊 Linear Programming Graphical Solver")

st.write(
    "Solve two-variable linear programming "
    "problems using PuLP and the graphical method."
)

st.info("This application assumes x >= 0 and y >= 0.")


# 3. Objective function
st.header("1. Objective Function")

optimization = st.selectbox(
    "Optimization Type",
    ["Maximize", "Minimize"]
)

col1, col2 = st.columns(2)

with col1:
    obj_x = st.number_input(
        "Coefficient of x",
        value=3.0,
        step=1.0
    )

with col2:
    obj_y = st.number_input(
        "Coefficient of y",
        value=2.0,
        step=1.0
    )

st.latex(
    rf"Z = ({obj_x:g})x + ({obj_y:g})y"
)


# 4. Constraints
st.header("2. Constraints")

n_constraints = st.number_input(
    "Number of constraints",
    min_value=1,
    max_value=10,
    value=3,
    step=1
)

# Default example
defaults = [
    (1.0, 1.0, "<=", 4.0),
    (1.0, 0.0, "<=", 2.0),
    (0.0, 1.0, "<=", 3.0)
]

constraints = []

for i in range(n_constraints):

    st.subheader(f"Constraint {i + 1}")

    default = (
        defaults[i] if i < len(defaults)
        else (1.0, 1.0, "<=", 5.0)
    )

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        a = st.number_input(
            f"x coefficient (C{i+1})",
            value=default[0],
            key=f"a_{i}"
        )

    with col2:
        b = st.number_input(
            f"y coefficient (C{i+1})",
            value=default[1],
            key=f"b_{i}"
        )

    with col3:
        operator = st.selectbox(
            f"Operator (C{i+1})",
            ["<=", ">=", "="],
            index=["<=", ">=", "="].index(default[2]),
            key=f"op_{i}"
        )

    with col4:
        c = st.number_input(
            f"Right side (C{i+1})",
            value=default[3],
            key=f"c_{i}"
        )

    constraints.append((a, b, operator, c))


# 5. Solve button
st.header("3. Solve the Problem")

if st.button("Solve", type="primary"):

    objective = (obj_x, obj_y)

    try:
        # Solve the LP using PuLP
        result = solve_lp(
            objective,
            constraints,
            optimization
        )

        # Display solution status
        status = result["status"]

        st.subheader("Optimization Results")

        if status == "Optimal":

            st.success("Optimal solution found!")

            x_opt = result["x"]
            y_opt = result["y"]
            z_opt = result["z"]

            # Display numerical results
            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Optimal x", f"{x_opt:.4f}")

            with col2:
                st.metric("Optimal y", f"{y_opt:.4f}")

            with col3:
                st.metric("Optimal Z", f"{z_opt:.4f}")

            # Display interactive graph
            st.subheader("Graphical Solution")

            fig = plot_lp(constraints, result)

            st.plotly_chart(
                fig,
                use_container_width=True
            )

        elif status == "Infeasible":
            st.error(
                "Infeasible problem: "
                "no feasible solution exists."
            )

        elif status == "Unbounded":
            st.warning(
                "Unbounded problem: "
                "no finite optimum exists."
            )

        else:
            st.warning(f"Solver status: {status}")

    except (ValueError, TypeError) as error:
        st.error(f"Invalid problem: {error}")

    except Exception as error:
        st.error(
            "An error occurred during optimization."
        )
        st.exception(error)


# 6. Footer
st.divider()

st.caption(
    "Linear Programming Project | "
    "Python - PuLP - Plotly - Streamlit"
)
