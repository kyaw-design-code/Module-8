# Warehouse Payroll Management System

A Python-based Graphical User Interface (GUI) application designed to manage employee data, calculate payroll, and generate pay stubs. 

Managing payroll in a fast-paced warehouse environment often involves tracking diverse employee types such as hourly associates, contract drivers, and salaried managers. Relying on manual spreadsheet entry for varying hours, mandatory overtime, and tax deductions is prone to human error, which can lead to delayed payouts and inaccurate financial tracking.

This **Python-based Payroll Management System** provides a centralized desktop application to solve these challenges. Designed for HR personnel, it streamlines the payroll process by allowing users to manage employee profiles, input weekly hours, and automatically compute gross and net pay. By standardizing calculations, the system ensures that overtime and tax deductions are applied consistently and accurately across the entire workforce. Additionally, the built-in CSV import feature makes it effortless to integrate with external time-tracking software by simply exporting the tracked hours as a CSV from your existing timekeeping system or manual creation and import them directly to process bulk payroll instantly without manual data entry.

## Features

* **Employee Management:** Add, store, update, and delete Hourly and Salaried employees using structured First and Last name fields.
* **Data Persistence:** Automatically saves and loads employee data using a local `employees.json` file.
* **Comprehensive Payroll Calculation:**
  * Calculates Gross Pay (including overtime for hourly workers).
  * Processes Pre-Tax Deductions: 401(k) contributions and Health Insurance premiums.
  * Calculates Taxes: Graduated Federal Income Tax, flat-rate State/Local Tax, and standard FICA (Social Security & Medicare).
* **Batch CSV Import:** Upload a timesheet (CSV) to automatically calculate and generate pay stubs for multiple employees simultaneously.
* **Pay Stub Generation:** Displays a detailed, timestamped pay stub in the application.
* **Audit Logging:** Automatically appends all generated pay stubs to a local `pay_stubs_log.txt` file for record-keeping.
* **CSV Export:** Export the current session's generated pay stubs into a clean, formatted CSV spreadsheet.
* **Modern GUI:** Built with `tkinter.ttk` for a clean, tabbed interface featuring a live, sortable data table (Treeview).
* **Strict Input Validation:** Prevents common errors by enforcing numeric-only Employee IDs, blocking invalid text in numerical fields, and stopping users from entering hours for salaried employees.

## How to Run


1. Clone or download this repository to your local machine.
2. Open your terminal or command prompt.
3. Navigate to the directory containing the script.
4. Run the application:

   ```bash
   python "PayrollSystem.py"
   ```

## Usage Guide

#### 1. Managing Employees

*This section covers adding, updating, and removing employees from your database.*

- **To Add a New Employee:** 1. Navigate to the Employee Management tab. 2. Enter a unique **Employee ID** (must be numbers only). 3. Fill in the **First Name**, **Last Name**, and **Pay Rate** (or salary amount). 4. Enter the required deductions: **State Tax** (e.g., `0.05` for 5%), **401(k)** (e.g., `0.03` for 3%), and a flat-dollar **Health Premium**. 5. Select the employee type (**Hourly** or **Salaried**). 6. Click the **Save / Update** button. The employee will now appear in the data table.
- **To Update an Existing Employee:**
    1. Select the employee from the data table (Treeview).
    2. Click **Load Selected** to populate the form with their current data.
    3. Make your desired changes to their fields.
    4. Click **Save / Update** to overwrite their existing record.
- **To Delete an Employee:**
    1. Select the employee from the data table.
    2. Click **Delete**. You will be prompted to confirm the deletion to prevent accidental data loss.

#### 2. Generating Pay Stubs

*This section covers calculating payroll and generating stubs for individual employees.*

- **Manual Generation:**
    1. Navigate to the Pay Stub Generation tab.
    2. Enter the **Employee ID** of an existing worker.
    3. Enter the **Hours Worked**. *(Note: You must enter `0` if the employee is Salaried. The system will block invalid entries).*
    4. Click **Generate Pay Stub**. The detailed pay stub will appear in the application window and will automatically be saved to `pay_stubs_log.txt`.

#### 3. Batch Operations & Exporting

*This section covers handling multiple employees at once and exporting your data.*

- **Batch CSV Import (Timesheets):**
    1. Go to the Pay Stub Generation tab and click **Import CSV**.
    2. Select a `.csv` timesheet file from your computer. *(Format requirement: Column 1 must be Employee ID, Column 2 must be Hours Worked).*
    3. The system will automatically calculate and generate pay stubs for all valid rows in the spreadsheet.
- **Exporting to CSV:**
    1. After generating one or more pay stubs (either manually or via batch import), click **Export to CSV**.
    2. The application will compile the current session's pay stubs into a clean spreadsheet and save it to your local directory.

