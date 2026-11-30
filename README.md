
# Linear Programming Graphical Solver

## Project Overview

Linear Programming Graphical Solver is an interactive web application developed using Python.

The application allows users to solve two-variable linear programming problems through mathematical optimization and graphical visualization.

Users can define an objective function, add constraints, and choose between maximization and minimization.

The application calculates the optimal solution using PuLP and displays the feasible region and constraint lines using Plotly.

## Main Features

- Solve maximization and minimization problems.
- Define objective function coefficients.
- Add multiple linear constraints.
- Support <=, >= and = constraints.
- Calculate optimal values of x, y and Z.
- Detect infeasible and unbounded problems.
- Display constraint lines and the visible feasible region.
- Visualize the optimal solution on an interactive graph.


## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| PuLP | Linear programming optimization |
| CBC | Optimization solver |
| NumPy | Numerical computations |
| Plotly | Interactive graphical visualization |
| Streamlit | Web application interface |
| unittest | Automated testing |
| Git | Version control |
| GitHub | Source code hosting |
| Streamlit Community Cloud | Application deployment |


## Installation

### 1. Clone the repository

```bash
git clone https://github.com/USERNAME/linear-programming-solver.git
```

Replace USERNAME with the GitHub account name.

### 2. Open the project folder

```bash
cd linear-programming-solver
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Run the application

```bash
python -m streamlit run app.py
```

## How to Use

1. Select Maximize or Minimize.
2. Enter the objective function coefficients.
3. Choose the number of constraints.
4. Enter each constraint.
5. Click Solve.
6. View the optimization status, numerical results and interactive graph.



## Live Demo

Try the application online:

[Open the application](https://lp-graphical-solver-chaimae-el-ouahabi.streamlit.app/)

