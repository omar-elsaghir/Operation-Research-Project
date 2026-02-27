import tkinter as tk
from tkinter import ttk, messagebox
from solvers.simplex import simplex_solve
from solvers.graphical import GraphicalFunctionSolver
from solvers.big_m import big_m_solve
from solvers.Unconstrained_1_Dimension import unc_1D
from solvers.Unconstrained_Multi_value import unc_MultiD
from solvers.lagrange import LagrangeMaximizer


objective_entries = []
constraint_entries = []  # 2D list: each row is a list of variable entries
operator_combos = []
rhs_entries = []
function_entry = None  # Global variable for function entry widget

#helper function
def create_label_entry(parent,text,row,column,padx = 0,pady = 0):
    label = tk.Label(parent,text=text)
    label.grid(row=row,column=column,pady=pady,padx=padx, sticky="w")

    entry = ttk.Entry(parent,width=10)
    entry.insert(0,2)
    entry.grid(row=row,column=column+1, padx=padx, sticky="w")

    return entry

def choose_method():
    global function_entry
    selection = method_var.get()


    # Unconstrained 1D and Multi-variable
    if selection in (4, 5):
        no_variables_label.config(state="disabled")
        no_constraints_label.config(state="disabled")
        build_input_grid_btn.config(state="disabled")

        for widget in grid_frame.winfo_children():
            widget.destroy()

        tk.Label(grid_frame, text="Enter f(x):").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        function_entry = ttk.Entry(grid_frame, width=40)
        function_entry.insert(0, "12*x**5-45*x**4+40*x**3+5" if selection == 4 else "x**3+y**3+2*x**2+4*y**2+6")
        function_entry.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        return

    # Method 6: Constrained Lagrange Multipliers
    if selection == 6:
        no_variables_label.config(state="normal")
        no_constraints_label.config(state="normal")
        build_input_grid_btn.config(state="normal")

        for widget in grid_frame.winfo_children():
            widget.destroy()

        # Function entry with visible label
        function_label = tk.Label(grid_frame, text="Enter function f(x1, x2, ...):")
        function_label.grid(row=0, column=2, padx=10, pady=10, sticky="w")

        function_entry = ttk.Entry(grid_frame, width=50)
        function_entry.insert(0, "x1**2 * x2")  # placeholder
        function_entry.grid(row=0, column=3, padx=10, pady=10, sticky="w")
        # Build constraints grid below function
        try:
            num_vars = int(no_variables_label.get())
            num_cons = int(no_constraints_label.get())
        except ValueError:
            num_vars = 2
            num_cons = 2
            no_variables_label.delete(0, tk.END)
            no_variables_label.insert(0, str(num_vars))
            no_constraints_label.delete(0, tk.END)
            no_constraints_label.insert(0, str(num_cons))

        build_input_grid(lagrange_mode=True)
        return

    # Other methods (Graphical / Simplex / Big-M)
    no_variables_label.config(state="normal")
    no_constraints_label.config(state="normal")
    build_input_grid_btn.config(state="normal")

    for widget in grid_frame.winfo_children():
        widget.destroy()
    build_input_grid()
    if selection == 2:  # Simplex
        for combo in operator_combos:
            combo.set("<=")
            combo.config(state="disabled")
    else:  # Graphical / Big-M
        for combo in operator_combos:
            combo.config(state="readonly")


def build_input_grid(lagrange_mode=False):
    global objective_entries, constraint_entries, operator_combos, rhs_entries, function_entry

    # Read input with error handling
    try:
        num_vars = int(no_variables_label.get())
        num_cons = int(no_constraints_label.get())
    except ValueError:
        messagebox.showerror("Input Error", "Please enter valid numbers for variables and constraints")
        return

    # Clear old grid except function entry for lagrange_mode
    for widget in grid_frame.winfo_children():
        # Skip function entry and its label in lagrange mode
        if lagrange_mode and (widget == function_entry or (isinstance(widget, tk.Label) and widget.cget('text').startswith('Enter function'))):
            continue
        widget.destroy()

    output_box.config(state="normal")
    output_box.delete("1.0", tk.END)

    # Reset lists
    objective_entries = []
    constraint_entries = []
    operator_combos = []
    rhs_entries = []

    # Objective entries are skipped in Lagrange mode
    if not lagrange_mode:
        objective_label = tk.Label(grid_frame, text="Objective Coefficients (C):")
        objective_label.grid(row=3, column=1, pady=20, padx=20, sticky="w")
        for i in range(num_vars):
            e = ttk.Entry(grid_frame, width=10)
            e.insert(0, 0)
            e.grid(row=3, column=2+i)
            objective_entries.append(e)

    # Constraints
    constraints_label = tk.Label(grid_frame, text="Constraints (A x (<=/>=/=) b):")
    constraints_label.grid(row=4, column=1, pady=10, padx=20, sticky="w")

    for i in range(num_cons):
        row_entries = []
        for j in range(num_vars):
            e = ttk.Entry(grid_frame, width=10)
            e.insert(0, 0)
            e.grid(row=5+i, column=2+j)
            row_entries.append(e)
        constraint_entries.append(row_entries)

        combo = ttk.Combobox(grid_frame, values=["<=", ">=", "="], width=3, state="readonly")
        combo.current(0)
        combo.grid(row=5+i, column=2+num_vars, padx=5)
        operator_combos.append(combo)

        rhs_entry = ttk.Entry(grid_frame, width=10)
        rhs_entry.insert(0, 0)
        rhs_entry.grid(row=5+i, column=3+num_vars)
        rhs_entries.append(rhs_entry)


#function to handle solve button click
def solve():
    output_box.config(state="normal")
    output_box.delete("1.0", tk.END)
    selected_method = method_var.get()

    try:
        if(selected_method == 4 or selected_method == 5 or selected_method == 6):
            pass
        else:
            # Read objective coefficients
            C = [float(e.get()) for e in objective_entries]

            # Read constraints
            A = []
            operators = []
            b = []
            
            for row_entries, op_combo, rhs in zip(constraint_entries, operator_combos, rhs_entries):
                A.append([float(e.get()) for e in row_entries])
                operators.append(op_combo.get())
                b.append(float(rhs.get()))
            
            print("Objective C:", C)
            print("Constraint coefficients A:", A)
            print("Operators:", operators)
            print("RHS b:", b)
            print("----------------------------------------------------")

        if(selected_method ==1):
            print("Solving the LP problem using Graphical Method...")
            num_vars = int(no_variables_label.get())

            for i in operators:
                if i == "=":
                    output_box.insert(tk.END,"Invalid operator detected\n")
                    output_box.config(state="disabled")
                    return
            
            if(num_vars > 2):
                output_box.insert(tk.END,"Can't use more than 2 variables")
            else:
                solver = GraphicalFunctionSolver(
                    constraints=[(*A[i], b[i], operators[i]) for i in range(len(b))],
                    c1=C[0],
                    c2=C[1]
                )
                if solver.get_opt_value() is None:
                    output_box.insert(tk.END,"No Feasible Solution Found\n")
                else:
                    output_box.insert(tk.END,"Optimal Point: "+str(solver.get_opt_point())+"\n")
                    output_box.insert(tk.END,"Optimal Value: "+str(solver.get_opt_value())+"\n")
                    solver.visualization()

        elif(selected_method ==2):
            print("Solving the LP problem using Simplex Method...")
            for i in operators:
                if i == "=":
                    output_box.insert(tk.END,"Invalid operator detected\n")
                    output_box.config(state="disabled")
                    return
            
            simplex_solution = simplex_solve(num_constr=len(b), obj_coeffs=C, constraints=A, rhs_values=b)
            print("Simplex Solution:", simplex_solution)
            if simplex_solution == None:
                output_box.insert(tk.END,"Unbounded Solution")
            else:
                output_box.insert(tk.END, simplex_solution[0]+"\n\n"+simplex_solution[1]+"\n"+simplex_solution[2]+"\n"+simplex_solution[3])
        
        elif(selected_method ==3):
            print("Solving the LP problem using Big-M Method...")
            big_m_solution = big_m_solve(num_constr=len(b), obj_coeffs=C, constraints=A, signs=operators, rhs_values=b)
            
            if big_m_solution[1] == None:
                output_box.insert(tk.END,"No Feasible Solution Found\n")
            else:
                output_box.insert(tk.END, str(big_m_solution[0])+"\n\n"+str(big_m_solution[1])+"\n"+str(big_m_solution[2])+"\n"+str(big_m_solution[3])+"\n"+str(big_m_solution[5])+"\n"+str(big_m_solution[4]))

        elif(selected_method ==4):
            print("Solving the Unconstrained 1D problem...")
            if function_entry is None:
                output_box.insert(tk.END, "Error: Please select method 4 first to enter function")
                return
            f_str = function_entry.get()
            result = unc_1D(f_str)
            output_box.insert(tk.END, result)

        elif(selected_method ==5):
            print("Solving the Unconstrained Multi-variable problem...")
            if function_entry is None:
                output_box.insert(tk.END, "Error: Please select method 5 first to enter function")
                return
            f_str = function_entry.get()
            result = unc_MultiD(f_str)
            output_box.insert(tk.END, result)

        elif(selected_method ==6):
            if function_entry is None:
                output_box.insert(tk.END, "Error: Please select Lagrange method first to enter function")
                return
            
            import sys
            from io import StringIO
            
            # Capture print output
            old_stdout = sys.stdout
            sys.stdout = captured_output = StringIO()
            
            try:
                f_str = function_entry.get()

                # Build constraints as strings
                constraints_eq = []
                for row_entries, op_combo, rhs in zip(constraint_entries, operator_combos, rhs_entries):
                    # Build equation string like "x1 + x2 - 5" for <= 5
                    terms = []
                    for j, e in enumerate(row_entries):
                        coef_str = e.get().strip()
                        try:
                            coef_val = float(coef_str)
                            if coef_val != 0:
                                if coef_val == 1:
                                    terms.append(f"x{j+1}")
                                else:
                                    terms.append(f"x{j+1}*({coef_val})")
                        except ValueError:
                            # Not a number, treat as expression
                            terms.append(f"({coef_str})")
                    
                    left = '+'.join(terms) if terms else "0"
                    right = rhs.get()
                    eq_str = f"{left} - ({right})"  # equation = 0
                    constraints_eq.append(eq_str)

                # Create solver and call solve method
                solver = LagrangeMaximizer(f_str, constraints_eq)
                result = solver.solve_equality_constrained()
                
                # Restore stdout
                sys.stdout = old_stdout
                
                # Get captured output and display
                solver_output = captured_output.getvalue()
                output_box.insert(tk.END, solver_output)
                
                # Add summary if solutions found
                if result:
                    output_text = "\n=== SUMMARY ===\n"
                    max_result = max(result, key=lambda x: x['objective_value'])
                    output_text += f"Best Point: {max_result['point']}\n"
                    output_text += f"Maximum Value: {max_result['objective_value']:.6f}\n"
                    output_box.insert(tk.END, output_text)
                else:
                    output_box.insert(tk.END, "\nNo feasible solution found.\n")
            finally:
                sys.stdout = old_stdout
        
    except ValueError as ve:
        output_box.insert(tk.END, f"Input Error: {str(ve)}\nPlease check your numeric inputs.")
    except Exception as e:
        output_box.insert(tk.END, f"Error: {str(e)}")
    finally:
        output_box.config(state="disabled")

               
def clear_output():
    output_box.config(state="normal")
    output_box.delete("1.0",tk.END)
    output_box.config(state="disabled")

root = tk.Tk()
root.title("LP Calculator")

root.geometry("1250x625")
#problem type selection
problem_type = ['Factory']
tk.Label(root,text="Select Problem Type:").grid(row=0,column=0,padx=20, sticky="w")

var = tk.IntVar(value=1)
for i,option in enumerate(problem_type):
    problem_radio = ttk.Radiobutton(root,text=option,variable=var,value=i+1)
    problem_radio.grid(row=0,column=i+1,padx=10, sticky="w")

#variables and constraints selection
no_variables_label = create_label_entry(root,"Number of Variables:",1,0,padx=20,pady=20)
no_constraints_label= create_label_entry(root,"Number of Constraints: \n(ex:materials, machines)",1,2,padx=20,pady=20)

build_input_grid_btn = ttk.Button(root,text="Build Input Grid",command=build_input_grid)
build_input_grid_btn.grid(row=1,column=4,padx=20, sticky="w")


#method selector
method_label = tk.Label(root,text="Select Method:")
method_label.grid(row=2,column=0,padx=20, pady=10, sticky="w")

methods = ['Graphical','Simplex','Big-M','Unconstrained 1D','Unconstrained Multi-variable','Constrained lagrange Multipliers']
method_var = tk.IntVar(value=1)
for i,option in enumerate(methods):
    method_radio = ttk.Radiobutton(root,text=option,variable=method_var,value=i+1,command=choose_method)
    method_radio.grid(row=2,column=i+1,padx=10, sticky="w")


#grid frame for dynamic input
grid_frame = tk.Frame(root)
grid_frame.grid(row=3, column=0, columnspan=10, pady=10)


#solve button
solve_btn = ttk.Button(root,text="Solve",command=solve)
solve_btn.grid(row=4,column=0,padx=20,pady=20, sticky="w")

#clear output button
clear_btn = ttk.Button(root,text="Clear Output",command=clear_output)
clear_btn.grid(row=4,column=1,padx=20,pady=20, sticky="w")

#output display area
output_box = tk.Text(root, height=10, width=120)
output_box.grid(row=5, column=0, columnspan=10, padx=20, pady=10, sticky="w")
output_box.config(state="disabled")


build_input_grid()

root.mainloop()