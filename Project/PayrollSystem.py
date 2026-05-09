import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import os
import csv
from datetime import datetime

# --- Constants for File Saving ---
DATA_FILE = "employees.json"
LOG_FILE = "pay_stubs_log.txt"
CSV_FILE = "pay_stubs_export.csv"
APP_FONT = ("Helvetica", 10)

FICA_SS_RATE = 0.062   # 6.2% Social Security
FICA_MED_RATE = 0.0145 # 1.45% Medicare

pay_stub_history = []

# --- Employee Classes ---
class Employee:
    def __init__(self, emp_id, first_name, last_name, state_tax_rate, k401_pct, health_premium):
        self.emp_id = emp_id
        self.first_name = first_name
        self.last_name = last_name
        self.state_tax_rate = float(state_tax_rate)
        self.k401_pct = float(k401_pct)
        self.health_premium = float(health_premium)

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def calculate_payroll(self, gross_pay):
        k401_deduction = gross_pay * self.k401_pct
        health_deduction = self.health_premium
        total_pre_tax = k401_deduction + health_deduction
        
        taxable_income = max(0, gross_pay - total_pre_tax)

        if taxable_income <= 500:
            fed_tax = taxable_income * 0.10
        elif taxable_income <= 1000:
            fed_tax = taxable_income * 0.15
        else:
            fed_tax = taxable_income * 0.20
            
        state_tax = taxable_income * self.state_tax_rate
        ss_tax = gross_pay * FICA_SS_RATE
        med_tax = gross_pay * FICA_MED_RATE
        total_taxes = fed_tax + state_tax + ss_tax + med_tax

        net_pay = gross_pay - total_pre_tax - total_taxes

        return {
            "gross": gross_pay,
            "k401": k401_deduction,
            "health": health_deduction,
            "taxable": taxable_income,
            "fed_tax": fed_tax,
            "state_tax": state_tax,
            "ss_tax": ss_tax,
            "med_tax": med_tax,
            "net": net_pay
        }

class HourlyEmployee(Employee):
    def __init__(self, emp_id, first_name, last_name, hourly_rate, state_tax_rate, k401_pct, health_premium):
        super().__init__(emp_id, first_name, last_name, state_tax_rate, k401_pct, health_premium)
        self.hourly_rate = float(hourly_rate)

    def generate_pay(self, hours_worked):
        if hours_worked > 40:
            regular_pay = 40 * self.hourly_rate
            overtime_pay = (hours_worked - 40) * (self.hourly_rate * 1.5)
            gross_pay = regular_pay + overtime_pay
        else:
            gross_pay = hours_worked * self.hourly_rate
            
        return self.calculate_payroll(gross_pay)
    
class SalariedEmployee(Employee):
    def __init__(self, emp_id, first_name, last_name, weekly_salary, state_tax_rate, k401_pct, health_premium):
        super().__init__(emp_id, first_name, last_name, state_tax_rate, k401_pct, health_premium)
        self.weekly_salary = float(weekly_salary)

    def generate_pay(self):
        return self.calculate_payroll(self.weekly_salary)

# --- Data Management ---
employee_database = {}

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as file:
            try:
                data = json.load(file)
                for emp_id, info in data.items():
                    state_tax = info.get('state_tax', 0.0) 
                    k401_pct = info.get('k401_pct', 0.0)
                    health_prem = info.get('health_premium', 0.0)
                    
                    # Backward compatibility for old saves that only had 'name'
                    if 'first_name' in info:
                        f_name = info['first_name']
                        l_name = info['last_name']
                    else:
                        parts = info.get('name', 'Unknown Name').split(' ', 1)
                        f_name = parts[0]
                        l_name = parts[1] if len(parts) > 1 else ""

                    if info['type'] == 'Hourly':
                        employee_database[emp_id] = HourlyEmployee(emp_id, f_name, l_name, info['rate'], state_tax, k401_pct, health_prem)
                    else:
                        employee_database[emp_id] = SalariedEmployee(emp_id, f_name, l_name, info['rate'], state_tax, k401_pct, health_prem)
            except json.JSONDecodeError:
                pass

def save_data():
    data_to_save = {}
    for emp_id, emp in employee_database.items():
        base_data = {
            'first_name': emp.first_name,
            'last_name': emp.last_name,
            'state_tax': emp.state_tax_rate,
            'k401_pct': emp.k401_pct,
            'health_premium': emp.health_premium
        }
        if isinstance(emp, HourlyEmployee):
            base_data.update({'type': 'Hourly', 'rate': emp.hourly_rate})
        else:
            base_data.update({'type': 'Salaried', 'rate': emp.weekly_salary})
        data_to_save[emp_id] = base_data
            
    with open(DATA_FILE, 'w') as file:
        json.dump(data_to_save, file, indent=4)

load_data()

# --- GUI Setup ---
root = tk.Tk()
root.title("Warehouse Payroll Management System")
root.geometry("650x780") 
root.configure(bg="#f0f0f0")

style = ttk.Style(root)
if "clam" in style.theme_names():
    style.theme_use("clam")

notebook = ttk.Notebook(root)
notebook.pack(pady=10, expand=True, fill="both", padx=10)

# ==========================================
# --- Tab 1: Calculate Pay ---
# ==========================================
tab_calc = ttk.Frame(notebook)
notebook.add(tab_calc, text="Generate Pay Stub")

calc_input_frame = ttk.LabelFrame(tab_calc, text="Manual Entry Details", padding=(15, 10))
calc_input_frame.pack(pady=10, padx=20, fill="x")

ttk.Label(calc_input_frame, text="Employee ID:", font=APP_FONT).grid(row=0, column=0, pady=5, sticky="e")
entry_calc_id = ttk.Entry(calc_input_frame, font=APP_FONT, width=15)
entry_calc_id.grid(row=0, column=1, pady=5, padx=10)

ttk.Label(calc_input_frame, text="Hours Worked:", font=APP_FONT).grid(row=1, column=0, pady=5, sticky="e")
entry_hours = ttk.Entry(calc_input_frame, font=APP_FONT, width=15)
entry_hours.grid(row=1, column=1, pady=5, padx=10)
ttk.Label(calc_input_frame, text="(Enter 0 for Salaried)", font=("Helvetica", 9)).grid(row=1, column=2, sticky="w")

text_output = tk.Text(tab_calc, height=21, width=55, font=("Courier", 10), bg="#fafafa", relief="solid", borderwidth=1)
text_output.pack(pady=10)

def core_stub_generation(employee, hours_worked):
    if isinstance(employee, HourlyEmployee):
        pay_data = employee.generate_pay(hours_worked)
        rate_display = f"Pay Rate: ${employee.hourly_rate:.2f}/hr"
        hours_display = f"Hours Worked: {hours_worked}"
        hours_csv = hours_worked
    else:
        pay_data = employee.generate_pay()
        rate_display = f"Weekly Salary: ${employee.weekly_salary:.2f}"
        hours_display = "Hours Worked: N/A (Salaried)"
        hours_csv = "Salaried"

    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    pay_stub_history.append({
        "Timestamp": current_time,
        "Employee ID": employee.emp_id,
        "Name": employee.full_name,
        "Hours Worked": hours_csv,
        "Gross Pay": round(pay_data['gross'], 2),
        "401k Ded": round(pay_data['k401'], 2),
        "Health Ded": round(pay_data['health'], 2),
        "Taxable Income": round(pay_data['taxable'], 2),
        "Fed Tax": round(pay_data['fed_tax'], 2),
        "State Tax": round(pay_data['state_tax'], 2),
        "FICA SS": round(pay_data['ss_tax'], 2),
        "FICA Med": round(pay_data['med_tax'], 2),
        "Net Pay": round(pay_data['net'], 2)
    })

    stub_lines = [
        f"{'='*45}",
        f" PAY STUB: {employee.full_name.upper()} | ID: {employee.emp_id}",
        f" GENERATED: {current_time}",
        f"{'='*45}",
        f" {hours_display}",
        f" {rate_display}",
        f"---------------------------------------------",
        f" GROSS PAY:                ${pay_data['gross']:>8.2f}",
        f"",
        f" PRE-TAX DEDUCTIONS:",
        f"   401(k) Contribution:   -${pay_data['k401']:>8.2f}",
        f"   Health Insurance:      -${pay_data['health']:>8.2f}",
        f" TAXABLE INCOME:           ${pay_data['taxable']:>8.2f}",
        f"",
        f" TAXES WITHHELD:",
        f"   Federal Income Tax:    -${pay_data['fed_tax']:>8.2f}",
        f"   State/Local Tax:       -${pay_data['state_tax']:>8.2f}",
        f"   FICA - Social Sec:     -${pay_data['ss_tax']:>8.2f}",
        f"   FICA - Medicare:       -${pay_data['med_tax']:>8.2f}",
        f"---------------------------------------------",
        f" NET PAY:                  ${pay_data['net']:>8.2f}",
        f"{'='*45}\n"
    ]
    return stub_lines, current_time

def generate_pay_stub():
    emp_id = entry_calc_id.get()
    hours_str = entry_hours.get()

    if emp_id not in employee_database:
        messagebox.showerror("Error", "Employee ID not found in database.")
        return
    
    employee = employee_database[emp_id]

    try:
        hours_worked = float(hours_str)
    except ValueError:
        messagebox.showerror("Error", "Please enter a valid number for hours worked.")
        return

    if isinstance(employee, SalariedEmployee) and hours_worked != 0:
        messagebox.showerror("Error", f"Employee {employee.full_name} is Salaried. Please enter 0 for hours.")
        return
        
    if isinstance(employee, HourlyEmployee) and hours_worked == 0:
        messagebox.showerror("Error", f"Employee {employee.full_name} is Hourly. Please enter a number greater than 0 for hours.")
        return

    stub_lines, current_time = core_stub_generation(employee, hours_worked)
    
    text_output.delete(1.0, tk.END)
    for line in stub_lines:
        text_output.insert(tk.END, line + "\n")

    with open(LOG_FILE, "a") as log:
        log.write(f"\n[{current_time}]\n")
        for line in stub_lines:
            log.write(line + "\n")

def import_csv_timesheet():
    filepath = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")])
    if not filepath:
        return
    
    try:
        with open(filepath, 'r') as file:
            reader = csv.reader(file)
            success_count = 0
            errors = []
            
            text_output.delete(1.0, tk.END)
            
            for row_num, row in enumerate(reader, start=1):
                if len(row) < 2:
                    continue
                
                emp_id = row[0].strip()
                hours_str = row[1].strip()

                if emp_id.lower() in ["employee id", "id", "emp_id"]:
                    continue
                
                if emp_id not in employee_database:
                    errors.append(f"Row {row_num}: ID {emp_id} not found.")
                    continue
                
                employee = employee_database[emp_id]
                
                try:
                    hours_worked = float(hours_str)
                except ValueError:
                    errors.append(f"Row {row_num}: Invalid hours '{hours_str}'.")
                    continue
                
                if isinstance(employee, SalariedEmployee) and hours_worked != 0:
                    errors.append(f"Row {row_num}: {employee.full_name} is Salaried. Hours must be 0.")
                    continue
                if isinstance(employee, HourlyEmployee) and hours_worked == 0:
                    errors.append(f"Row {row_num}: {employee.full_name} is Hourly. Hours must be > 0.")
                    continue
                
                stub_lines, current_time = core_stub_generation(employee, hours_worked)
                
                for line in stub_lines:
                    text_output.insert(tk.END, line + "\n")
                    
                with open(LOG_FILE, "a") as log:
                    log.write(f"\n[{current_time}]\n")
                    for line in stub_lines:
                        log.write(line + "\n")
                        
                success_count += 1
                
        msg = f"Successfully generated {success_count} pay stubs."
        if errors:
            msg += f"\n\nEncountered {len(errors)} errors:\n" + "\n".join(errors[:5])
        messagebox.showinfo("Import Complete", msg)
        
    except Exception as e:
        messagebox.showerror("Import Error", f"Failed to read CSV:\n{e}")

def export_to_csv():
    if not pay_stub_history:
        messagebox.showinfo("Export", "No pay stubs generated yet to export.")
        return
        
    keys = pay_stub_history[0].keys()
    with open(CSV_FILE, "w", newline="") as output_file:
        dict_writer = csv.DictWriter(output_file, fieldnames=keys)
        dict_writer.writeheader()
        dict_writer.writerows(pay_stub_history)
        
    messagebox.showinfo("Success", f"Exported {len(pay_stub_history)} pay stubs to {CSV_FILE}")

btn_frame = ttk.Frame(tab_calc)
btn_frame.pack(pady=5)

ttk.Button(btn_frame, text="Generate (Single)", command=generate_pay_stub, width=18).grid(row=0, column=0, padx=5)
ttk.Button(btn_frame, text="Import CSV Timesheet", command=import_csv_timesheet, width=22).grid(row=0, column=1, padx=5)
ttk.Button(btn_frame, text="Export CSV Session", command=export_to_csv, width=18).grid(row=0, column=2, padx=5)


# ==========================================
# --- Tab 2: Manage Employees ---
# ==========================================
tab_manage = ttk.Frame(notebook)
notebook.add(tab_manage, text="Manage Employees")

add_frame = ttk.LabelFrame(tab_manage, text="Add / Edit Employee", padding=(15, 10))
add_frame.pack(pady=10, padx=20, fill="x")

# --- Form Layout adjustments for First/Last Name ---
ttk.Label(add_frame, text="Employee ID:", font=APP_FONT).grid(row=0, column=0, pady=5, sticky="e")
entry_new_id = ttk.Entry(add_frame, font=APP_FONT, width=15)
entry_new_id.grid(row=0, column=1, pady=5, padx=5)

ttk.Label(add_frame, text="First Name:", font=APP_FONT).grid(row=1, column=0, pady=5, sticky="e")
entry_new_first = ttk.Entry(add_frame, font=APP_FONT, width=15)
entry_new_first.grid(row=1, column=1, pady=5, padx=5)

ttk.Label(add_frame, text="Last Name:", font=APP_FONT).grid(row=2, column=0, pady=5, sticky="e")
entry_new_last = ttk.Entry(add_frame, font=APP_FONT, width=15)
entry_new_last.grid(row=2, column=1, pady=5, padx=5)

ttk.Label(add_frame, text="Rate/Salary ($):", font=APP_FONT).grid(row=3, column=0, pady=5, sticky="e")
entry_new_rate = ttk.Entry(add_frame, font=APP_FONT, width=15)
entry_new_rate.grid(row=3, column=1, pady=5, padx=5)

ttk.Label(add_frame, text="State Tax (e.g. 0.05):", font=APP_FONT).grid(row=0, column=2, pady=5, sticky="e")
entry_new_tax = ttk.Entry(add_frame, font=APP_FONT, width=10)
entry_new_tax.grid(row=0, column=3, pady=5, padx=5)
entry_new_tax.insert(0, "0.05")

ttk.Label(add_frame, text="401k % (e.g. 0.03):", font=APP_FONT).grid(row=1, column=2, pady=5, sticky="e")
entry_new_401k = ttk.Entry(add_frame, font=APP_FONT, width=10)
entry_new_401k.grid(row=1, column=3, pady=5, padx=5)
entry_new_401k.insert(0, "0.00")

ttk.Label(add_frame, text="Health Premium ($):", font=APP_FONT).grid(row=2, column=2, pady=5, sticky="e")
entry_new_health = ttk.Entry(add_frame, font=APP_FONT, width=10)
entry_new_health.grid(row=2, column=3, pady=5, padx=5)
entry_new_health.insert(0, "0.00")

emp_type_var = tk.StringVar(value="Hourly")
ttk.Radiobutton(add_frame, text="Hourly", variable=emp_type_var, value="Hourly").grid(row=3, column=2, pady=5)
ttk.Radiobutton(add_frame, text="Salaried", variable=emp_type_var, value="Salaried").grid(row=3, column=3, pady=5)

def add_or_update_employee():
    emp_id = entry_new_id.get()
    f_name = entry_new_first.get()
    l_name = entry_new_last.get()
    rate_str = entry_new_rate.get()
    tax_str = entry_new_tax.get()
    k401_str = entry_new_401k.get()
    health_str = entry_new_health.get()
    emp_type = emp_type_var.get()

    if not emp_id or not f_name or not l_name or not rate_str or not tax_str or not k401_str or not health_str:
        messagebox.showerror("Error", "Please fill in all fields.")
        return

    # --- NEW: Enforce numbers only for Employee ID ---
    if not emp_id.isdigit():
        messagebox.showerror("Error", "Employee ID must contain numbers only (no letters or spaces).")
        return

    try:
        rate = float(rate_str)
        tax_rate = float(tax_str)
        k401_pct = float(k401_str)
        health_prem = float(health_str)
        if not (0.0 <= tax_rate <= 1.0) or not (0.0 <= k401_pct <= 1.0):
            messagebox.showerror("Error", "Percentages must be entered as decimals between 0.0 and 1.0")
            return
    except ValueError:
        messagebox.showerror("Error", "Numeric fields must contain valid numbers.")
        return

    if emp_type == "Hourly":
        employee_database[emp_id] = HourlyEmployee(emp_id, f_name, l_name, rate, tax_rate, k401_pct, health_prem)
    else:
        employee_database[emp_id] = SalariedEmployee(emp_id, f_name, l_name, rate, tax_rate, k401_pct, health_prem)

    save_data()
    refresh_tree()
    messagebox.showinfo("Success", f"Employee {f_name} {l_name} saved successfully!")
    
    for entry in (entry_new_id, entry_new_first, entry_new_last, entry_new_rate, entry_new_tax, entry_new_401k, entry_new_health):
        entry.delete(0, tk.END)
    entry_new_tax.insert(0, "0.05")
    entry_new_401k.insert(0, "0.00")
    entry_new_health.insert(0, "0.00")

ttk.Button(add_frame, text="Save / Update Employee", command=add_or_update_employee, width=25).grid(row=4, column=0, columnspan=4, pady=10)

view_frame = ttk.LabelFrame(tab_manage, text="Current Employees", padding=(10, 10))
view_frame.pack(pady=5, padx=20, fill="both", expand=True)

columns = ("ID", "Name", "Type", "Rate", "401k", "Health")
tree = ttk.Treeview(view_frame, columns=columns, show="headings", height=8)
tree.heading("ID", text="ID")
tree.heading("Name", text="Full Name")
tree.heading("Type", text="Type")
tree.heading("Rate", text="Rate")
tree.heading("401k", text="401k")
tree.heading("Health", text="Health")
tree.column("ID", width=40)
tree.column("Name", width=100)
tree.column("Type", width=60)
tree.column("Rate", width=70)
tree.column("401k", width=50)
tree.column("Health", width=50)
tree.pack(fill="both", expand=True)

def refresh_tree():
    for item in tree.get_children():
        tree.delete(item)
    for emp_id, emp in employee_database.items():
        k401_str = f"{emp.k401_pct * 100:.1f}%"
        health_str = f"${emp.health_premium:.0f}"
        if isinstance(emp, HourlyEmployee):
            tree.insert("", tk.END, values=(emp_id, emp.full_name, "Hourly", f"${emp.hourly_rate:.2f}", k401_str, health_str))
        else:
            tree.insert("", tk.END, values=(emp_id, emp.full_name, "Salaried", f"${emp.weekly_salary:.2f}", k401_str, health_str))

def load_selected_employee():
    selected = tree.focus()
    if not selected:
        messagebox.showerror("Error", "Please select an employee from the table to edit.")
        return
    
    emp_id = tree.item(selected, 'values')[0]
    emp = employee_database[emp_id]

    for entry in (entry_new_id, entry_new_first, entry_new_last, entry_new_rate, entry_new_tax, entry_new_401k, entry_new_health):
        entry.delete(0, tk.END)

    entry_new_id.insert(0, emp.emp_id)
    entry_new_first.insert(0, emp.first_name)
    entry_new_last.insert(0, emp.last_name)
    entry_new_tax.insert(0, str(emp.state_tax_rate))
    entry_new_401k.insert(0, str(emp.k401_pct))
    entry_new_health.insert(0, str(emp.health_premium))

    if isinstance(emp, HourlyEmployee):
        entry_new_rate.insert(0, str(emp.hourly_rate))
        emp_type_var.set("Hourly")
    else:
        entry_new_rate.insert(0, str(emp.weekly_salary))
        emp_type_var.set("Salaried")

def delete_selected_employee():
    selected = tree.focus()
    if not selected:
        messagebox.showerror("Error", "Please select an employee from the table to delete.")
        return
        
    emp_id = tree.item(selected, 'values')[0]
    emp = employee_database[emp_id]

    confirm = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete {emp.full_name} (ID: {emp_id})?")
    if confirm:
        del employee_database[emp_id]
        save_data()
        refresh_tree()
        messagebox.showinfo("Success", f"Employee {emp.full_name} has been deleted.")

manage_btn_frame = ttk.Frame(tab_manage)
manage_btn_frame.pack(pady=5)

ttk.Button(manage_btn_frame, text="Load Selected for Editing", command=load_selected_employee, width=25).grid(row=0, column=0, padx=5)
ttk.Button(manage_btn_frame, text="Delete Selected", command=delete_selected_employee, width=20).grid(row=0, column=1, padx=5)

refresh_tree()

root.mainloop()