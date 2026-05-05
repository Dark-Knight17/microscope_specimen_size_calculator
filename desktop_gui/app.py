import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import sys
import os
from datetime import datetime

# Add project root to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from core.microscopes import get_microscope_names, get_magnification
from core.units import get_supported_units
from core.validators import validate_username, validate_measured_size
from core.calculator import calculate_real_size
from core.database import save_calculation, get_all_calculations, delete_calculation

class MicroscopeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Microscope Specimen Size Calculator")
        self.root.geometry("900x700")
        self.root.minsize(800, 600)
        
        self.image_path = tk.StringVar()
        self.result_var = tk.StringVar(value="Result will appear here")
        self.formula_var = tk.StringVar(value="Formula breakdown will appear here")
        
        self.setup_ui()
        self.load_history()

    def setup_ui(self):
        # Main container with padding
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title_label = ttk.Label(main_frame, text="Microscope Specimen Size Calculator", font=("Helvetica", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))

        # --- Input Section ---
        input_frame = ttk.LabelFrame(main_frame, text="Input Data", padding="10")
        input_frame.grid(row=1, column=0, sticky="nsew", padx=(0, 10))

        ttk.Label(input_frame, text="Username:").grid(row=0, column=0, sticky="w", pady=5)
        self.username_entry = ttk.Entry(input_frame, width=30)
        self.username_entry.grid(row=0, column=1, sticky="w", pady=5)

        ttk.Label(input_frame, text="Measured Size (mm):").grid(row=1, column=0, sticky="w", pady=5)
        self.size_entry = ttk.Entry(input_frame, width=30)
        self.size_entry.grid(row=1, column=1, sticky="w", pady=5)

        ttk.Label(input_frame, text="Microscope Type:").grid(row=2, column=0, sticky="w", pady=5)
        self.microscope_cb = ttk.Combobox(input_frame, values=get_microscope_names(), width=27, state="readonly")
        self.microscope_cb.grid(row=2, column=1, sticky="w", pady=5)
        self.microscope_cb.set(get_microscope_names()[0])

        ttk.Label(input_frame, text="Output Unit:").grid(row=3, column=0, sticky="w", pady=5)
        self.unit_cb = ttk.Combobox(input_frame, values=get_supported_units(), width=27, state="readonly")
        self.unit_cb.grid(row=3, column=1, sticky="w", pady=5)
        self.unit_cb.set("mm")

        # Image Upload
        ttk.Label(input_frame, text="Specimen Image:").grid(row=4, column=0, sticky="w", pady=5)
        upload_btn = ttk.Button(input_frame, text="Upload Image", command=self.upload_image)
        upload_btn.grid(row=4, column=1, sticky="w", pady=5)
        self.img_label = ttk.Label(input_frame, text="No image selected", font=("Helvetica", 8, "italic"))
        self.img_label.grid(row=5, column=1, sticky="w")

        # Calculate Button
        calc_btn = ttk.Button(input_frame, text="CALCULATE", command=self.calculate)
        calc_btn.grid(row=6, column=0, columnspan=2, pady=20)

        # --- Result Section ---
        result_frame = ttk.LabelFrame(main_frame, text="Result", padding="10")
        result_frame.grid(row=1, column=1, sticky="nsew")

        ttk.Label(result_frame, textvariable=self.result_var, font=("Helvetica", 12, "bold"), foreground="blue").pack(pady=10)
        ttk.Label(result_frame, text="Formula Breakdown:", font=("Helvetica", 10, "italic")).pack(pady=(10, 0))
        ttk.Label(result_frame, textvariable=self.formula_var, font=("Courier", 10)).pack(pady=5)

        # Image Preview Placeholder (since we don't have Pillow for complex images, we'll show path or placeholder)
        self.preview_canvas = tk.Canvas(result_frame, width=200, height=150, bg="lightgrey")
        self.preview_canvas.pack(pady=10)
        self.preview_canvas.create_text(100, 75, text="Image Preview")

        # --- History Section ---
        history_frame = ttk.LabelFrame(main_frame, text="Calculation History", padding="10")
        history_frame.grid(row=2, column=0, columnspan=2, sticky="nsew", pady=(20, 0))

        # Table
        columns = ("id", "username", "size", "microscope", "real_size", "unit", "timestamp")
        self.tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=8)
        
        self.tree.heading("id", text="ID")
        self.tree.heading("username", text="User")
        self.tree.heading("size", text="Meas. Size (mm)")
        self.tree.heading("microscope", text="Microscope")
        self.tree.heading("real_size", text="Real Size")
        self.tree.heading("unit", text="Unit")
        self.tree.heading("timestamp", text="Date")

        self.tree.column("id", width=40)
        self.tree.column("username", width=100)
        self.tree.column("size", width=100)
        self.tree.column("microscope", width=200)
        self.tree.column("real_size", width=100)
        self.tree.column("unit", width=50)
        self.tree.column("timestamp", width=150)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(history_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Action Buttons for history
        history_btns = ttk.Frame(history_frame)
        history_btns.pack(fill=tk.X, pady=5)
        ttk.Button(history_btns, text="Delete Selected", command=self.delete_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(history_btns, text="Refresh", command=self.load_history).pack(side=tk.LEFT, padx=5)

        # Configure weight
        main_frame.rowconfigure(2, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)

    def upload_image(self):
        file_types = [("Image files", "*.png *.jpg *.jpeg"), ("All files", "*.*")]
        path = filedialog.askopenfilename(title="Select Specimen Image", filetypes=file_types)
        if path:
            self.image_path.set(path)
            self.img_label.config(text=os.path.basename(path))
            # In a real app with Pillow, we would update the canvas here
            messagebox.showinfo("Image Upload", f"Image uploaded: {os.path.basename(path)}")

    def calculate(self):
        # Validate inputs
        username = self.username_entry.get().strip()
        size_str = self.size_entry.get().strip()
        microscope = self.microscope_cb.get()
        unit = self.unit_cb.get()

        user_error = validate_username(username)
        if user_error:
            messagebox.showerror("Validation Error", user_error)
            return

        size_error = validate_measured_size(size_str)
        if size_error:
            messagebox.showerror("Validation Error", size_error)
            return

        measured_size = float(size_str)
        
        # Calculate
        try:
            results = calculate_real_size(measured_size, microscope, unit)
            
            # Update UI
            res_text = f"Real Size: {results['real_size_converted']:.6f} {unit}"
            self.result_var.set(res_text)
            self.formula_var.set(results['formula'])

            # Save to Database
            db_data = {
                'username': username,
                'measured_size': measured_size,
                'microscope_type': microscope,
                'magnification_factor': results['magnification_factor'],
                'real_size': results['real_size_converted'],
                'output_unit': unit,
                'image_path': self.image_path.get() if self.image_path.get() else None
            }
            save_calculation(db_data)
            
            # Refresh History
            self.load_history()
            messagebox.showinfo("Success", "Calculation completed and saved.")
            
        except Exception as e:
            messagebox.showerror("Error", f"An unexpected error occurred: {str(e)}")

    def load_history(self):
        # Clear existing rows
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Load from DB
        try:
            history = get_all_calculations()
            for record in history:
                self.tree.insert("", tk.END, values=(
                    record['id'],
                    record['username'],
                    record['measured_size'],
                    record['microscope_type'],
                    f"{record['real_size']:.6f}",
                    record['output_unit'],
                    record['timestamp']
                ))
        except Exception as e:
            print(f"Error loading history: {e}")

    def delete_selected(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("Selection Required", "Please select a record to delete.")
            return
        
        item_data = self.tree.item(selected_item)
        record_id = item_data['values'][0]
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete record {record_id}?"):
            if delete_calculation(record_id):
                self.tree.delete(selected_item)
                messagebox.showinfo("Deleted", "Record deleted successfully.")
            else:
                messagebox.showerror("Error", "Could not delete record.")

if __name__ == "__main__":
    root = tk.Tk()
    app = MicroscopeApp(root)
    root.mainloop()
