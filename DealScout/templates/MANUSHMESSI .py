# 1. Create a list storing multiple employee tuples (ID, Name, Department)
employees = [
    (101, "Alice Smith", "Engineering"),
    (102, "Bob Jones", "HR"),
    (103, "Charlie Brown", "Engineering"),
    (104, "Diana Prince", "Marketing"),
    (105, "Evan Wright", "HR")
]

# 2. Display all employee records
print("--- All Employee Records ---")
for emp in employees:
    print(f"ID: {emp[0]} | Name: {emp[1]} | Department: {emp[2]}")

# 3. Filter employees by department
print("\n--- Filter by Department ---")
dept_to_filter = input("Enter department name to filter (e.g., Engineering, HR): ").strip()

# Using list comprehension to filter tuples matching the department
filtered_employees = [emp for emp in employees if emp[2].lower() == dept_to_filter.lower()]

if filtered_employees:
    print(f"\nEmployees in '{dept_to_filter}':")
    for emp in filtered_employees:
        print(f"- ID: {emp[0]}, Name: {emp[1]}")
else:
    print(f"No employees found in the department '{dept_to_filter}'.")

# 4. Search for a specific employee by name
print("\n--- Search Employee by Name ---")
search_name = input("Enter employee name to search: ").strip()

found = False
for emp in employees:
    if search_name.lower() in emp[1].lower():
        print(f"Match Found -> ID: {emp[0]}, Name: {emp[1]}, Department: {emp[2]}")
        found = True

if not found:
    print(f"No employee found matching '{search_name}'.")