from solvers.lagrange import LagrangeMultiplierSolver, solve_opt_problem

solve_opt_problem(
    "Minimize distance on circle",
    "x1 + 2*x2",                           # Objective
    [("eq", "x1**2 + x2**2 - 4")]          # x₁² + x₂² = 4
)

# min (x₁-1)² + (x₂-3)² subject to x₁ + x₂ ≤ 2, x₂ ≥ x₁
solve_opt_problem(
    "Quadratic with inequalities",
    "(x1-1)**2 + (x2-3)**2",
    [("ineq", "x1 + x2 - 2"),      # x₁ + x₂ ≤ 2
     ("ineq", "x1 - x2")]          # x₁ - x₂ ≤ 0 (i.e., x₂ ≥ x₁)
)
# min x₁² - x₂² subject to x₁ + 2x₂ + 1 = 0, x₁ - x₂ ≤ 3
solve_opt_problem(
    "Mixed example",
    "x1**2 - x2**2",
    [("eq", "x1 + 2*x2 + 1"),      # Equality constraint
     ("ineq", "x1 - x2 - 3")]      # Inequality constraint
)