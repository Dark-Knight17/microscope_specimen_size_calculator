import sys
import os

# Add project root to sys.path to allow imports from core
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.microscopes import get_microscope_names
from core.units import get_supported_units
from core.validators import validate_username, validate_measured_size
from core.calculator import calculate_real_size
from core.database import save_calculation, get_all_calculations, delete_calculation

def perform_calculation():
    print("\n--- New Calculation ---")
    # 1. Username
    while True:
        username = input("Enter your username: ").strip()
        error = validate_username(username)
        if error:
            print(f"Error: {error}")
        else:
            break
            
    # 2. Measured Size
    while True:
        size_input = input("Enter measured size (in mm): ").strip()
        error = validate_measured_size(size_input)
        if error:
            print(f"Error: {error}")
        else:
            measured_size = float(size_input)
            break
            
    # 3. Microscope Type
    microscopes = get_microscope_names()
    print("\nAvailable Microscopes:")
    for i, name in enumerate(microscopes, 1):
        print(f"{i}. {name}")
    
    while True:
        try:
            choice = int(input(f"Select microscope (1-{len(microscopes)}): "))
            if 1 <= choice <= len(microscopes):
                microscope_type = microscopes[choice - 1]
                break
            else:
                print(f"Please select a number between 1 and {len(microscopes)}.")
        except ValueError:
            print("Invalid input. Please enter a number.")
            
    # 4. Output Unit
    units = get_supported_units()
    print("\nSupported Output Units:")
    for i, unit in enumerate(units, 1):
        print(f"{i}. {unit}")
        
    while True:
        try:
            choice = int(input(f"Select output unit (1-{len(units)}): "))
            if 1 <= choice <= len(units):
                output_unit = units[choice - 1]
                break
            else:
                print(f"Please select a number between 1 and {len(units)}.")
        except ValueError:
            print("Invalid input. Please enter a number.")
            
    # 5. Calculation
    calc_data = calculate_real_size(measured_size, microscope_type, output_unit)
    
    # Display Result
    print("\n" + "="*40)
    print("RESULTS")
    print("="*40)
    print(f"User: {username}")
    print(f"Microscope: {microscope_type}")
    print(f"Magnification: {calc_data['magnification_factor']}x")
    print(f"Measured Size: {calc_data['measured_size_mm']} mm")
    print("-" * 20)
    print(f"Formula Breakdown: {calc_data['formula']}")
    print(f"Real Size (Base): {calc_data['real_size_mm']} mm")
    print(f"Real Size (Converted): {calc_data['real_size_converted']} {calc_data['output_unit']}")
    print("="*40)

    # 6. Save to Database
    save_choice = input("\nSave this calculation? (y/n): ").lower().strip()
    if save_choice == 'y':
        db_data = {
            'username': username,
            'measured_size': measured_size,
            'microscope_type': microscope_type,
            'magnification_factor': calc_data['magnification_factor'],
            'real_size': calc_data['real_size_converted'],
            'output_unit': output_unit,
            'image_path': None # CLI doesn't support image upload yet
        }
        save_calculation(db_data)
        print("Calculation saved to history.")

def view_history():
    print("\n--- Calculation History ---")
    history = get_all_calculations()
    if not history:
        print("No records found.")
        return

    print(f"{'ID':<4} | {'User':<15} | {'Size':<10} | {'Microscope':<25} | {'Real Size':<15}")
    print("-" * 80)
    for record in history:
        print(f"{record['id']:<4} | {record['username']:<15} | {record['measured_size']:<10} | {record['microscope_type'][:25]:<25} | {record['real_size']:.6f} {record['output_unit']}")

def delete_record():
    view_history()
    while True:
        try:
            record_id = input("\nEnter ID to delete (or press Enter to cancel): ").strip()
            if not record_id:
                break
            if delete_calculation(int(record_id)):
                print(f"Record {record_id} deleted successfully.")
                break
            else:
                print(f"Record {record_id} not found.")
        except ValueError:
            print("Invalid ID. Please enter a number.")

def run_cli():
    while True:
        print("\n=== Microscope Specimen Size Calculator ===")
        print("1. New Calculation")
        print("2. View History")
        print("3. Delete Record")
        print("4. Exit")
        
        choice = input("Select an option: ").strip()
        
        if choice == '1':
            perform_calculation()
        elif choice == '2':
            view_history()
        elif choice == '3':
            delete_record()
        elif choice == '4':
            print("Goodbye!")
            break
        else:
            print("Invalid option. Please try again.")

if __name__ == "__main__":
    try:
        run_cli()
    except KeyboardInterrupt:
        print("\nOperation cancelled by user.")
        sys.exit(0)
