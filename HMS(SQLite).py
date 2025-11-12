import sqlite3
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
import tkinter as tk
from tkinter import messagebox
from tkinter.ttk import Treeview
import datetime
from datetime import datetime, timedelta
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt
from PIL import Image, ImageTk

class HospitalManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Hospital Management System - Enhanced")
        self.root.geometry("1400x900")
        
        # Initialize database connection variables
        self.conn = None
        self.cursor = None
        
        # Try to establish database connection
        if not self.connect_db():
            messagebox.showerror("Database Error", "Failed to connect to database. Application will exit.")
            self.root.destroy()
            return
        
        # Create tables if they don't exist
        self.create_tables()
        
        # Initialize selected IDs
        self.selected_patient_id = None
        self.selected_billing_id = None
        self.selected_staff_id = None
        self.selected_schedule_id = None
        self.selected_attendance_id = None
        self.selected_appointment_id = None
        self.selected_inventory_id = None
        self.selected_opd_id = None
        self.selected_ipd_id = None
        self.selected_prescription_id = None
        
        self.setup_gui()
        self.load_initial_data()
    
    def connect_db(self):
        """Connect to SQLite database and create cursor"""
        try:
            self.conn = sqlite3.connect("hospital_db.sqlite", check_same_thread=False)
            self.cursor = self.conn.cursor()
            return True
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to connect to database: {err}")
            return False
    
    def create_tables(self):
        """Create all necessary tables if they don't exist"""
        try:
            # Patients Table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS patients (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    age INTEGER NOT NULL,
                    gender TEXT NOT NULL,
                    address TEXT,
                    phone TEXT,
                    aadhar_number TEXT UNIQUE,
                    admission_date TEXT,
                    emergency_contact TEXT,
                    medical_history TEXT,
                    allergies TEXT
                )
            """)
            
            # Billing Table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS billing (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id INTEGER,
                    service TEXT NOT NULL,
                    amount REAL NOT NULL,
                    payment_method TEXT,
                    due_date TEXT,
                    insurance_details TEXT,
                    tax REAL,
                    discount REAL,
                    total_amount REAL,
                    FOREIGN KEY (patient_id) REFERENCES patients(id)
                )
            """)
            
            # Prescriptions Table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS prescriptions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id INTEGER,
                    medicine TEXT NOT NULL,
                    dosage TEXT NOT NULL,
                    instructions TEXT NOT NULL,
                    doctor_name TEXT,
                    prescription_date TEXT,
                    refill_info TEXT,
                    storage_advice TEXT,
                    FOREIGN KEY (patient_id) REFERENCES patients(id)
                )
            """)
            
            # Staff Table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS staff (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    role TEXT NOT NULL,
                    phone TEXT,
                    email TEXT UNIQUE,
                    department TEXT,
                    hire_date TEXT,
                    status TEXT DEFAULT 'Active'
                )
            """)
            
            # Staff Schedule Table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS staff_schedule (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    staff_id INTEGER NOT NULL,
                    role TEXT NOT NULL,
                    shift TEXT,
                    start_time TEXT NOT NULL,
                    end_time TEXT NOT NULL,
                    FOREIGN KEY (staff_id) REFERENCES staff(id) ON DELETE CASCADE
                )
            """)
            
            # Attendance Table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS attendance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    staff_id INTEGER,
                    date TEXT,
                    status TEXT,
                    FOREIGN KEY (staff_id) REFERENCES staff(id)
                )
            """)
            
            # Bed Management Table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS bed_management (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    bed_number TEXT UNIQUE,
                    room_number TEXT,
                    status TEXT DEFAULT 'Available',
                    patient_id INTEGER NULL,
                    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE SET NULL
                )
            """)
            
            # Appointments Table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS appointments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id INTEGER,
                    doctor_id INTEGER,
                    appointment_date TEXT,
                    appointment_time TEXT,
                    reason TEXT,
                    status TEXT DEFAULT 'Scheduled',
                    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
                    FOREIGN KEY (doctor_id) REFERENCES staff(id) ON DELETE CASCADE
                )
            """)
            
            # OPD Table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS opd (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id INTEGER NOT NULL,
                    doctor_id INTEGER NOT NULL,
                    visit_date TEXT NOT NULL,
                    diagnosis TEXT,
                    follow_up TEXT,
                    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE,
                    FOREIGN KEY (doctor_id) REFERENCES staff(id) ON DELETE CASCADE
                )
            """)
            
            # IPD Table
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS ipd (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    patient_id INTEGER NOT NULL,
                    admission_date TEXT NOT NULL,
                    room_number TEXT,
                    treatment_plan TEXT,
                    discharge_date TEXT,
                    FOREIGN KEY (patient_id) REFERENCES patients(id) ON DELETE CASCADE
                )
            """)
            
            # Inventory Table (New)
            self.cursor.execute("""
                CREATE TABLE IF NOT EXISTS inventory (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item_name TEXT NOT NULL,
                    category TEXT,
                    quantity INTEGER NOT NULL,
                    unit TEXT,
                    expiry_date TEXT,
                    supplier TEXT,
                    reorder_level INTEGER,
                    last_restocked TEXT
                )
            """)
            
            self.conn.commit()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to create tables: {err}")
            self.root.destroy()
    
    def setup_gui(self):
        """Setup the main GUI interface"""
        # Title Label
        title_label = ttk.Label(
            self.root, 
            text="Hospital Management System - Enhanced", 
            font=("Arial", 20, "bold"), 
            bootstyle="inverse-primary"
        )
        title_label.pack(pady=10)
        
        # Main Frame with Tabs
        self.tabs = ttk.Notebook(self.root)
        
        # Create all tabs
        self.create_dashboard_tab()
        self.create_patient_tab()
        self.create_opd_tab()
        self.create_ipd_tab()
        self.create_billing_tab()
        self.create_prescriptions_tab()
        self.create_staff_tab()
        self.create_schedule_tab()
        self.create_attendance_tab()
        self.create_bed_management_tab()
        self.create_appointments_tab()
        self.create_inventory_tab()
        
        self.tabs.pack(fill=BOTH, expand=True)
    
    def create_dashboard_tab(self):
        """Create the Dashboard tab with key metrics"""
        tab_dashboard = ttk.Frame(self.tabs)
        self.tabs.add(tab_dashboard, text="Dashboard")
        
        # Dashboard Title
        ttk.Label(tab_dashboard, text="Hospital Dashboard", font=("Arial", 16, "bold")).pack(pady=10)
        
        # Metrics Frame
        metrics_frame = ttk.Frame(tab_dashboard)
        metrics_frame.pack(fill=X, padx=20, pady=10)
        
        # Key Metrics
        self.patient_count_label = ttk.Label(metrics_frame, text="Patients: 0", font=("Arial", 12))
        self.patient_count_label.grid(row=0, column=0, padx=10, pady=5, sticky=W)
        
        self.staff_count_label = ttk.Label(metrics_frame, text="Staff: 0", font=("Arial", 12))
        self.staff_count_label.grid(row=0, column=1, padx=10, pady=5, sticky=W)
        
        self.appointment_count_label = ttk.Label(metrics_frame, text="Today's Appointments: 0", font=("Arial", 12))
        self.appointment_count_label.grid(row=0, column=2, padx=10, pady=5, sticky=W)
        
        self.bed_availability_label = ttk.Label(metrics_frame, text="Available Beds: 0/0", font=("Arial", 12))
        self.bed_availability_label.grid(row=0, column=3, padx=10, pady=5, sticky=W)
        
        # Search Frame
        search_frame = ttk.Labelframe(tab_dashboard, text="Quick Search", padding=10)
        search_frame.pack(fill=X, padx=20, pady=10)
        
        ttk.Label(search_frame, text="Search Patient:").grid(row=0, column=0, padx=5, pady=5)
        self.patient_search_entry = ttk.Entry(search_frame, width=30)
        self.patient_search_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Button(search_frame, text="Search", command=self.search_patient, bootstyle="primary").grid(row=0, column=2, padx=5, pady=5)
        
        self.search_results_tree = Treeview(search_frame, columns=("ID", "Name", "Phone", "Admission Date"), show="headings", height=5)
        self.search_results_tree.grid(row=1, column=0, columnspan=3, pady=5, sticky=EW)
        
        for col in ("ID", "Name", "Phone", "Admission Date"):
            self.search_results_tree.heading(col, text=col)
            self.search_results_tree.column(col, width=100)
        
        # Charts Frame
        charts_frame = ttk.Frame(tab_dashboard)
        charts_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)
        
        # Left Chart - Bed Status
        bed_chart_frame = ttk.Frame(charts_frame)
        bed_chart_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=5)
        
        ttk.Label(bed_chart_frame, text="Bed Status", font=("Arial", 12)).pack()
        
        self.bed_fig, self.bed_ax = plt.subplots(figsize=(5, 3))
        self.bed_canvas = FigureCanvasTkAgg(self.bed_fig, master=bed_chart_frame)
        self.bed_canvas.get_tk_widget().pack(fill=BOTH, expand=True)
        
        # Right Chart - Staff Distribution
        staff_chart_frame = ttk.Frame(charts_frame)
        staff_chart_frame.pack(side=LEFT, fill=BOTH, expand=True, padx=5)
        
        ttk.Label(staff_chart_frame, text="Staff Distribution", font=("Arial", 12)).pack()
        
        self.staff_fig, self.staff_ax = plt.subplots(figsize=(5, 3))
        self.staff_canvas = FigureCanvasTkAgg(self.staff_fig, master=staff_chart_frame)
        self.staff_canvas.get_tk_widget().pack(fill=BOTH, expand=True)
        
        # Update dashboard data
        self.update_dashboard()
    
    def update_dashboard(self):
        """Update all dashboard metrics and charts"""
        try:
            # Update patient count
            self.cursor.execute("SELECT COUNT(*) FROM patients")
            patient_count = self.cursor.fetchone()[0]
            self.patient_count_label.config(text=f"Patients: {patient_count}")
        
            # Update staff count
            self.cursor.execute("SELECT COUNT(*) FROM staff WHERE status='Active'")
            staff_count = self.cursor.fetchone()[0]
            self.staff_count_label.config(text=f"Staff: {staff_count}")
        
            # Update today's appointments
            today = datetime.now().strftime("%Y-%m-%d")
            self.cursor.execute("SELECT COUNT(*) FROM appointments WHERE appointment_date = ? AND status='Scheduled'", (today,))
            appointment_count = self.cursor.fetchone()[0]
            self.appointment_count_label.config(text=f"Today's Appointments: {appointment_count}")
        
            # Update bed availability
            self.cursor.execute("SELECT COUNT(*) FROM bed_management")
            total_beds = self.cursor.fetchone()[0]
            self.cursor.execute("SELECT COUNT(*) FROM bed_management WHERE status='Available'")
            available_beds = self.cursor.fetchone()[0]
            self.bed_availability_label.config(text=f"Available Beds: {available_beds}/{total_beds}")
        
            # Update bed status chart - only if there are beds
            self.bed_ax.clear()
            if total_beds > 0:
                labels = ['Available', 'Occupied']
                sizes = [available_beds, total_beds - available_beds]
                colors = ['#4CAF50', '#F44336']
                self.bed_ax.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=90)
                self.bed_ax.set_title('Bed Status')
            else:
                self.bed_ax.text(0.5, 0.5, 'No bed data available', 
                               ha='center', va='center', fontsize=12)
                self.bed_ax.set_title('Bed Status (No Data)')
            self.bed_canvas.draw()

            # Update staff distribution chart
            self.staff_ax.clear()
            self.cursor.execute("SELECT role, COUNT(*) FROM staff WHERE status='Active' GROUP BY role")
            roles = []
            counts = []
            for role, count in self.cursor.fetchall():
                roles.append(role)
                counts.append(count)

            if counts:  # Only plot if there is staff data
                colors = ['#2196F3', '#4CAF50', '#FFC107', '#9C27B0', '#607D8B']
                self.staff_ax.bar(roles, counts, color=colors)
                self.staff_ax.set_title('Staff Distribution')
                self.staff_ax.set_ylabel('Count')
                self.staff_fig.autofmt_xdate()
            else:
                self.staff_ax.text(0.5, 0.5, 'No staff data available', 
                                 ha='center', va='center', fontsize=12)
                self.staff_ax.set_title('Staff Distribution (No Data)')
        
            self.staff_canvas.draw()
        
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to update dashboard: {err}")
    
    def search_patient(self):
        """Search for patients by name or ID"""
        search_term = self.patient_search_entry.get()
        if not search_term:
            messagebox.showwarning("Warning", "Please enter a search term")
            return
        
        try:
            # Clear previous results
            for row in self.search_results_tree.get_children():
                self.search_results_tree.delete(row)
            
            # Search by ID if search term is numeric
            if search_term.isdigit():
                self.cursor.execute("""
                    SELECT id, name, phone, admission_date 
                    FROM patients 
                    WHERE id = ?
                """, (search_term,))
            else:
                # Search by name (partial match)
                self.cursor.execute("""
                    SELECT id, name, phone, admission_date 
                    FROM patients 
                    WHERE name LIKE ?
                """, (f"%{search_term}%",))
            
            results = self.cursor.fetchall()
            
            if not results:
                messagebox.showinfo("Info", "No patients found matching your search")
                return
            
            for row in results:
                self.search_results_tree.insert("", "end", values=row)
                
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to search patients: {err}")
    
    def create_inventory_tab(self):
        """Create the Inventory Management tab"""
        tab_inventory = ttk.Frame(self.tabs)
        self.tabs.add(tab_inventory, text="Inventory")
        
        # Inventory Form
        ttk.Label(tab_inventory, text="Inventory Management", font=("Arial", 14, "bold")).pack(pady=5)
        
        form_inventory = ttk.Frame(tab_inventory)
        form_inventory.pack(pady=10)
        
        self.inventory_entries = {}
        inventory_labels = [
            "Item Name", "Category", "Quantity", "Unit", 
            "Expiry Date", "Supplier", "Reorder Level", "Last Restocked"
        ]
        
        for i, label in enumerate(inventory_labels):
            column = 0 if i < 4 else 2
            row = i if i < 4 else i - 4
            
            ttk.Label(form_inventory, text=label + ":").grid(row=row, column=column, padx=5, pady=3, sticky=W)
            entry = ttk.Entry(form_inventory, width=25)
            entry.grid(row=row, column=column + 1, padx=5, pady=3)
            self.inventory_entries[label] = entry
        
        # Buttons
        btn_frame = ttk.Frame(form_inventory)
        btn_frame.grid(row=len(inventory_labels), column=0, columnspan=4, pady=10)
        
        ttk.Button(btn_frame, text="Add Item", bootstyle="success", command=self.add_inventory_item).pack(side=LEFT, padx=5)
        ttk.Button(btn_frame, text="Update Item", bootstyle="primary", command=self.update_inventory_item).pack(side=LEFT, padx=5)
        ttk.Button(btn_frame, text="Delete Item", bootstyle="danger", command=self.delete_inventory_item).pack(side=LEFT, padx=5)
        ttk.Button(btn_frame, text="Check Low Stock", bootstyle="warning", command=self.check_low_stock).pack(side=LEFT, padx=5)
        
        # Inventory Table
        table_frame = ttk.Frame(tab_inventory)
        table_frame.pack(fill=BOTH, expand=True, padx=10, pady=10)
        
        self.table_inventory = Treeview(
            table_frame, 
            columns=["ID"] + inventory_labels, 
            show="headings",
            height=10
        )
        
        for col in ["ID"] + inventory_labels:
            self.table_inventory.heading(col, text=col)
            self.table_inventory.column(col, width=100)
        
        scroll_y = ttk.Scrollbar(table_frame, orient=VERTICAL, command=self.table_inventory.yview)
        scroll_x = ttk.Scrollbar(table_frame, orient=HORIZONTAL, command=self.table_inventory.xview)
        self.table_inventory.configure(yscroll=scroll_y.set, xscroll=scroll_x.set)
        
        scroll_y.pack(side=RIGHT, fill=Y)
        scroll_x.pack(side=BOTTOM, fill=X)
        self.table_inventory.pack(fill=BOTH, expand=True)
        
        self.table_inventory.bind("<ButtonRelease-1>", self.select_inventory_item)
        
        # Load initial inventory data
        self.load_inventory()
    
    def add_inventory_item(self):
        """Add a new inventory item"""
        try:
            values = [entry.get() for entry in self.inventory_entries.values()]
            
            # Validate required fields
            if not values[0] or not values[2]:  # Item Name and Quantity are required
                messagebox.showerror("Error", "Item Name and Quantity are required!")
                return
            
            # Validate quantity and reorder level
            try:
                quantity = int(values[2])
                if values[6]:  # Reorder level
                    reorder_level = int(values[6])
            except ValueError:
                messagebox.showerror("Error", "Quantity and Reorder Level must be numbers!")
                return
            
            # Validate date formats
            date_fields = {"Expiry Date": values[4], "Last Restocked": values[7]}
            for field_name, date_value in date_fields.items():
                if date_value:
                    try:
                        datetime.strptime(date_value, "%Y-%m-%d").date()
                    except ValueError:
                        messagebox.showerror("Error", f"Invalid {field_name} format! Use YYYY-MM-DD")
                        return
            
            # Insert inventory record
            self.cursor.execute("""
                INSERT INTO inventory (
                    item_name, category, quantity, unit, expiry_date, 
                    supplier, reorder_level, last_restocked
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, values)
            
            self.conn.commit()
            messagebox.showinfo("Success", "Inventory item added successfully!")
            self.load_inventory()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to add inventory item: {err}")
    
    def load_inventory(self):
        """Load all inventory items into the table"""
        try:
            for row in self.table_inventory.get_children():
                self.table_inventory.delete(row)
            
            self.cursor.execute("SELECT * FROM inventory")
            for row in self.cursor.fetchall():
                self.table_inventory.insert("", "end", values=row)
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to load inventory: {err}")
    
    def select_inventory_item(self, event):
        """Select an inventory item from the table"""
        selected_item = self.table_inventory.focus()
        
        if not selected_item:
            return
        
        values = self.table_inventory.item(selected_item, "values")
        
        if not values:
            return
        
        self.selected_inventory_id = values[0]
        
        # Fill the form fields with selected inventory item
        for i, key in enumerate(self.inventory_entries.keys()):
            self.inventory_entries[key].delete(0, END)
            self.inventory_entries[key].insert(0, str(values[i + 1]))
    
    def update_inventory_item(self):
        """Update the selected inventory item"""
        if not self.selected_inventory_id:
            messagebox.showerror("Error", "Select an inventory item first!")
            return
        
        try:
            values = [entry.get() for entry in self.inventory_entries.values()]
            
            # Validate required fields
            if not values[0] or not values[2]:  # Item Name and Quantity are required
                messagebox.showerror("Error", "Item Name and Quantity are required!")
                return
            
            # Validate quantity and reorder level
            try:
                quantity = int(values[2])
                if values[6]:  # Reorder level
                    reorder_level = int(values[6])
            except ValueError:
                messagebox.showerror("Error", "Quantity and Reorder Level must be numbers!")
                return
            
            # Validate date formats
            date_fields = {"Expiry Date": values[4], "Last Restocked": values[7]}
            for field_name, date_value in date_fields.items():
                if date_value:
                    try:
                        datetime.strptime(date_value, "%Y-%m-%d").date()
                    except ValueError:
                        messagebox.showerror("Error", f"Invalid {field_name} format! Use YYYY-MM-DD")
                        return
            
            # Update inventory record
            self.cursor.execute("""
                UPDATE inventory 
                SET item_name=?, category=?, quantity=?, unit=?, expiry_date=?, 
                    supplier=?, reorder_level=?, last_restocked=?
                WHERE id=?
            """, values + [self.selected_inventory_id])
            
            self.conn.commit()
            messagebox.showinfo("Success", "Inventory item updated successfully!")
            self.load_inventory()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to update inventory item: {err}")
    
    def delete_inventory_item(self):
        """Delete the selected inventory item"""
        if not self.selected_inventory_id:
            messagebox.showerror("Error", "Select an inventory item first!")
            return
        
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this inventory item?")
        if confirm:
            try:
                self.cursor.execute("DELETE FROM inventory WHERE id = ?", (self.selected_inventory_id,))
                self.conn.commit()
                messagebox.showinfo("Success", "Inventory item deleted successfully!")
                self.load_inventory()
                self.selected_inventory_id = None
            except sqlite3.Error as err:
                messagebox.showerror("Database Error", f"Failed to delete inventory item: {err}")
    
    def check_low_stock(self):
        """Check for items below reorder level"""
        try:
            self.cursor.execute("""
                SELECT item_name, quantity, reorder_level 
                FROM inventory 
                WHERE quantity <= reorder_level AND reorder_level > 0
            """)
            
            low_stock_items = self.cursor.fetchall()
            
            if not low_stock_items:
                messagebox.showinfo("Info", "No items are below reorder level!")
                return
            
            low_stock_window = ttk.Toplevel(self.root)
            low_stock_window.title("Low Stock Items")
            low_stock_window.geometry("500x300")
            
            tree = Treeview(low_stock_window, columns=("Item", "Current Qty", "Reorder Level"), show="headings")
            tree.heading("Item", text="Item")
            tree.heading("Current Qty", text="Current Qty")
            tree.heading("Reorder Level", text="Reorder Level")
            
            for item in low_stock_items:
                tree.insert("", "end", values=item)
            
            tree.pack(fill=BOTH, expand=True, padx=10, pady=10)
            
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to check low stock: {err}")

    def create_patient_tab(self):
        """Create the Patient Management tab"""
        tab_patients = ttk.Frame(self.tabs)
        self.tabs.add(tab_patients, text="Patients")
        
        # Patient Form
        ttk.Label(tab_patients, text="Patient Information", font=("Arial", 14, "bold")).pack(pady=5)
        
        form_patients = ttk.Frame(tab_patients)
        form_patients.pack(pady=10)
        
        self.patient_entries = {}
        labels_patients = [
            "Name", "Age", "Gender", "Address", "Phone", 
            "Aadhar Number", "Admission Date", "Emergency Contact", 
            "Medical History", "Allergies"
        ]
        
        for i, label in enumerate(labels_patients):
            column = 0 if i < 5 else 2
            row = i if i < 5 else i - 5
            
            ttk.Label(form_patients, text=label + ":").grid(row=row, column=column, padx=10, pady=5, sticky=tk.W)
            entry = ttk.Entry(form_patients, width=30)
            entry.grid(row=row, column=column + 1, padx=10, pady=5)
            self.patient_entries[label] = entry
        
        # Buttons
        btn_frame = ttk.Frame(form_patients)
        btn_frame.grid(row=len(labels_patients), column=0, columnspan=4, pady=10)
        
        ttk.Button(btn_frame, text="Add Patient", bootstyle="success", command=self.save_patient).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Update Patient", bootstyle="primary", command=self.update_patient).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Delete Patient", bootstyle="danger", command=self.delete_patient).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Clear Form", bootstyle="warning", command=self.clear_patient_form).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Generate Discharge", bootstyle="info", command=self.generate_discharge_summary).pack(side=tk.LEFT, padx=5)
        
        # Patient Table
        table_frame = ttk.Frame(tab_patients)
        table_frame.pack(fill=BOTH, expand=True)
        
        self.table_patients = Treeview(
            table_frame, 
            columns=("ID", "Name", "Age", "Gender", "Phone", "Aadhar Number", "Admission Date"), 
            show="headings"
        )
        
        for col in ("ID", "Name", "Age", "Gender", "Phone", "Aadhar Number", "Admission Date"):
            self.table_patients.column(col, anchor="center", width=120)
            self.table_patients.heading(col, text=col)
        
        scroll_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.table_patients.yview)
        scroll_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.table_patients.xview)
        self.table_patients.configure(yscroll=scroll_y.set, xscroll=scroll_x.set)
        
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.table_patients.pack(fill=BOTH, expand=True)
        
        self.table_patients.bind("<ButtonRelease-1>", self.select_patient)
    
    def save_patient(self):
        """Save a new patient record"""
        try:
            values = [entry.get() for entry in self.patient_entries.values()]
            
            # Validate required fields
            if not values[0]:  # Name is required
                messagebox.showerror("Error", "Patient Name is required!")
                return
            
            # Validate age
            try:
                values[1] = int(values[1])
            except ValueError:
                messagebox.showerror("Error", "Age must be a number!")
                return
            
            # Validate admission date format if provided
            if values[6]:  # Admission Date
                try:
                    datetime.strptime(values[6], "%Y-%m-%d").date()
                except ValueError:
                    messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
                    return
            
            # Insert patient record
            self.cursor.execute("""
                INSERT INTO patients (name, age, gender, address, phone, aadhar_number, 
                admission_date, emergency_contact, medical_history, allergies)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, values)
            
            self.conn.commit()
            messagebox.showinfo("Success", "Patient added successfully!")
            self.load_patients()
            self.clear_patient_form()
            self.update_dashboard()  # Update dashboard after adding patient
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to add patient: {err}")
    
    def load_patients(self):
        """Load all patients into the table"""
        try:
            # Clear existing rows
            for row in self.table_patients.get_children():
                self.table_patients.delete(row)
            
            # Fetch and display patients
            self.cursor.execute("""
                SELECT id, name, age, gender, phone, aadhar_number, admission_date 
                FROM patients
            """)
            
            for row in self.cursor.fetchall():
                self.table_patients.insert("", "end", values=row)
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to load patients: {err}")
    
    def select_patient(self, event):
        """Select a patient from the table and load into form"""
        selected_item = self.table_patients.focus()
        
        if not selected_item:
            return
        
        values = self.table_patients.item(selected_item, "values")
        
        if not values:
            return
        
        self.selected_patient_id = values[0]  # Store selected patient ID
        
        # Fetch complete patient record
        self.cursor.execute("""
            SELECT name, age, gender, address, phone, aadhar_number, 
                   admission_date, emergency_contact, medical_history, allergies
            FROM patients WHERE id = ?
        """, (self.selected_patient_id,))
        
        patient_data = self.cursor.fetchone()
        
        # Fill form fields with patient data
        for i, key in enumerate(self.patient_entries.keys()):
            self.patient_entries[key].delete(0, tk.END)
            if patient_data[i] is not None:
                self.patient_entries[key].insert(0, str(patient_data[i]))
    
    def update_patient(self):
        """Update the selected patient record"""
        if not self.selected_patient_id:
            messagebox.showerror("Error", "Select a patient first!")
            return
        
        try:
            values = [entry.get() for entry in self.patient_entries.values()]
            values.append(self.selected_patient_id)  # Add ID for WHERE condition
            
            # Validate age
            try:
                values[1] = int(values[1])
            except ValueError:
                messagebox.showerror("Error", "Age must be a number!")
                return
            
            # Validate admission date format if provided
            if values[6]:  # Admission Date
                try:
                    datetime.strptime(values[6], "%Y-%m-%d").date()
                except ValueError:
                    messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
                    return
            
            self.cursor.execute("""
                UPDATE patients 
                SET name=?, age=?, gender=?, address=?, phone=?, aadhar_number=?, 
                admission_date=?, emergency_contact=?, medical_history=?, allergies=? 
                WHERE id=?
            """, values)
            
            self.conn.commit()
            messagebox.showinfo("Success", "Patient updated successfully!")
            self.load_patients()
            self.update_dashboard()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to update patient: {err}")
    
    def delete_patient(self):
        """Delete the selected patient record"""
        if not self.selected_patient_id:
            messagebox.showerror("Error", "Select a patient first!")
            return
        
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this patient?")
        if confirm:
            try:
                self.cursor.execute("DELETE FROM patients WHERE id = ?", (self.selected_patient_id,))
                self.conn.commit()
                messagebox.showinfo("Success", "Patient deleted successfully!")
                self.load_patients()
                self.clear_patient_form()
                self.selected_patient_id = None
                self.update_dashboard()
            except sqlite3.Error as err:
                messagebox.showerror("Database Error", f"Failed to delete patient: {err}")
    
    def clear_patient_form(self):
        """Clear all patient form fields"""
        for entry in self.patient_entries.values():
            entry.delete(0, tk.END)
    
    def generate_discharge_summary(self):
        """Generate a discharge summary for IPD patients"""
        if not self.selected_patient_id:
            messagebox.showerror("Error", "Select a patient first!")
            return
        
        try:
            # Get patient details
            self.cursor.execute("SELECT name, admission_date FROM patients WHERE id = ?", (self.selected_patient_id,))
            patient_data = self.cursor.fetchone()
            
            if not patient_data:
                messagebox.showerror("Error", "Patient not found!")
                return
            
            patient_name, admission_date = patient_data
            
            # Get IPD details
            self.cursor.execute("""
                SELECT admission_date, room_number, treatment_plan, discharge_date 
                FROM ipd 
                WHERE patient_id = ? 
                ORDER BY admission_date DESC LIMIT 1
            """, (self.selected_patient_id,))
            
            ipd_data = self.cursor.fetchone()
            
            if not ipd_data:
                messagebox.showerror("Error", "No IPD record found for this patient!")
                return
            
            ipd_admission_date, room_number, treatment_plan, discharge_date = ipd_data
            
            # Get prescriptions
            self.cursor.execute("""
                SELECT medicine, dosage, instructions 
                FROM prescriptions 
                WHERE patient_id = ?
            """, (self.selected_patient_id,))
            
            prescriptions = self.cursor.fetchall()
            
            # Create discharge summary window
            summary_window = ttk.Toplevel(self.root)
            summary_window.title(f"Discharge Summary - {patient_name}")
            summary_window.geometry("800x600")
            
            # Create text widget for summary
            text_frame = ttk.Frame(summary_window)
            text_frame.pack(fill=BOTH, expand=True, padx=10, pady=10)
            
            text_widget = tk.Text(text_frame, wrap=WORD, font=("Arial", 12))
            scrollbar = ttk.Scrollbar(text_frame, orient=VERTICAL, command=text_widget.yview)
            text_widget.configure(yscrollcommand=scrollbar.set)
            
            scrollbar.pack(side=RIGHT, fill=Y)
            text_widget.pack(fill=BOTH, expand=True)
            
            # Add content to summary
            text_widget.insert(END, f"HOSPITAL DISCHARGE SUMMARY\n\n", "center")
            text_widget.tag_configure("center", justify="center")
            text_widget.tag_configure("bold", font=("Arial", 12, "bold"))
            
            text_widget.insert(END, f"Patient Name: {patient_name}\n", "bold")
            text_widget.insert(END, f"Admission Date: {ipd_admission_date}\n")
            text_widget.insert(END, f"Discharge Date: {discharge_date or 'N/A'}\n")
            text_widget.insert(END, f"Room Number: {room_number or 'N/A'}\n\n")
            
            text_widget.insert(END, "Treatment Plan:\n", "bold")
            text_widget.insert(END, f"{treatment_plan or 'Not specified'}\n\n")
            
            if prescriptions:
                text_widget.insert(END, "Prescriptions:\n", "bold")
                for med, dosage, instructions in prescriptions:
                    text_widget.insert(END, f"- {med} ({dosage}): {instructions}\n")
                text_widget.insert(END, "\n")
            
            text_widget.insert(END, "Follow-up Instructions:\n", "bold")
            text_widget.insert(END, "Please schedule a follow-up appointment with your doctor.\n")
            
            # Add button to print/save
            btn_frame = ttk.Frame(summary_window)
            btn_frame.pack(pady=10)
            
            ttk.Button(btn_frame, text="Print Summary", bootstyle="primary").pack(side=LEFT, padx=5)
            ttk.Button(btn_frame, text="Close", bootstyle="secondary", command=summary_window.destroy).pack(side=LEFT, padx=5)
            
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to generate discharge summary: {err}")

    def create_opd_tab(self):
        """Create the OPD Management tab"""
        tab_opd = ttk.Frame(self.tabs)
        self.tabs.add(tab_opd, text="OPD")
        
        # OPD Form
        ttk.Label(tab_opd, text="OPD Information", font=("Arial", 14, "bold")).pack(pady=5)
        
        form_opd = ttk.Frame(tab_opd)
        form_opd.pack(pady=10)
        
        self.opd_entries = {}
        opd_labels = ["Patient ID", "Doctor ID", "Visit Date", "Diagnosis", "Follow Up"]
        
        for i, label in enumerate(opd_labels):
            ttk.Label(form_opd, text=label + ":").grid(row=i, column=0, padx=5, pady=3, sticky=W)
            entry = ttk.Entry(form_opd, width=30)
            entry.grid(row=i, column=1, padx=5, pady=3)
            self.opd_entries[label] = entry
        
        # Buttons
        btn_frame = ttk.Frame(form_opd)
        btn_frame.grid(row=len(opd_labels), column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="Add OPD", bootstyle="success", command=self.save_opd).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Update OPD", bootstyle="primary", command=self.update_opd).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Delete OPD", bootstyle="danger", command=self.delete_opd).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Clear", bootstyle="warning", command=self.clear_opd_form).pack(side=tk.LEFT, padx=5)
        
        # OPD Table
        table_frame = ttk.Frame(tab_opd)
        table_frame.pack(fill=BOTH, expand=True)
        
        self.table_opd = Treeview(table_frame, columns=["ID"] + opd_labels, show="headings")
        
        for col in ["ID"] + opd_labels:
            self.table_opd.column(col, anchor="center", width=120)
            self.table_opd.heading(col, text=col)
        
        scroll_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.table_opd.yview)
        scroll_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.table_opd.xview)
        self.table_opd.configure(yscroll=scroll_y.set, xscroll=scroll_x.set)
        
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.table_opd.pack(fill=BOTH, expand=True)
        
        self.table_opd.bind("<ButtonRelease-1>", self.select_opd)
    
    def save_opd(self):
        """Save a new OPD record"""
        try:
            values = [entry.get() for entry in self.opd_entries.values()]
            
            # Validate required fields
            if not values[0] or not values[1]:  # Patient ID and Doctor ID are required
                messagebox.showerror("Error", "Patient ID and Doctor ID are required!")
                return
            
            # Validate visit date format
            try:
                datetime.strptime(values[2], "%Y-%m-%d").date()
            except ValueError:
                messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
                return
            
            # Insert OPD record
            self.cursor.execute("""
                INSERT INTO opd (patient_id, doctor_id, visit_date, diagnosis, follow_up)
                VALUES (?, ?, ?, ?, ?)
            """, values)
            
            self.conn.commit()
            messagebox.showinfo("Success", "OPD record added successfully!")
            self.load_opd()
            self.clear_opd_form()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to add OPD record: {err}")
    
    def load_opd(self):
        """Load all OPD records into the table"""
        try:
            for row in self.table_opd.get_children():
                self.table_opd.delete(row)
            
            self.cursor.execute("SELECT * FROM opd")
            for row in self.cursor.fetchall():
                self.table_opd.insert("", "end", values=row)
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to load OPD records: {err}")
    
    def select_opd(self, event):
        """Select an OPD record from the table"""
        selected_item = self.table_opd.focus()
        
        if not selected_item:
            return
        
        values = self.table_opd.item(selected_item, "values")
        
        if not values:
            return
        
        self.selected_opd_id = values[0]
        
        # Fill the form fields with selected OPD record
        for i, key in enumerate(self.opd_entries.keys()):
            self.opd_entries[key].delete(0, tk.END)
            self.opd_entries[key].insert(0, str(values[i + 1]))
    
    def update_opd(self):
        """Update the selected OPD record"""
        if not self.selected_opd_id:
            messagebox.showerror("Error", "Select an OPD record first!")
            return
        
        try:
            values = [entry.get() for entry in self.opd_entries.values()]
            
            # Validate required fields
            if not values[0] or not values[1]:  # Patient ID and Doctor ID are required
                messagebox.showerror("Error", "Patient ID and Doctor ID are required!")
                return
            
            # Validate visit date format
            try:
                datetime.strptime(values[2], "%Y-%m-%d").date()
            except ValueError:
                messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
                return
            
            self.cursor.execute("""
                UPDATE opd 
                SET patient_id=?, doctor_id=?, visit_date=?, diagnosis=?, follow_up=?
                WHERE id=?
            """, values + [self.selected_opd_id])
            
            self.conn.commit()
            messagebox.showinfo("Success", "OPD record updated successfully!")
            self.load_opd()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to update OPD record: {err}")
    
    def delete_opd(self):
        """Delete the selected OPD record"""
        if not self.selected_opd_id:
            messagebox.showerror("Error", "Select an OPD record first!")
            return
        
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this OPD record?")
        if confirm:
            try:
                self.cursor.execute("DELETE FROM opd WHERE id = ?", (self.selected_opd_id,))
                self.conn.commit()
                messagebox.showinfo("Success", "OPD record deleted successfully!")
                self.load_opd()
                self.selected_opd_id = None
                self.clear_opd_form()
            except sqlite3.Error as err:
                messagebox.showerror("Database Error", f"Failed to delete OPD record: {err}")
    
    def clear_opd_form(self):
        """Clear all OPD form fields"""
        for entry in self.opd_entries.values():
            entry.delete(0, tk.END)
        self.selected_opd_id = None

    def create_ipd_tab(self):
        """Create the IPD Management tab"""
        tab_ipd = ttk.Frame(self.tabs)
        self.tabs.add(tab_ipd, text="IPD")
        
        # IPD Form
        ttk.Label(tab_ipd, text="IPD Information", font=("Arial", 14, "bold")).pack(pady=5)
        
        form_ipd = ttk.Frame(tab_ipd)
        form_ipd.pack(pady=10)
        
        self.ipd_entries = {}
        ipd_labels = ["Patient ID", "Admission Date", "Room Number", "Treatment Plan", "Discharge Date"]
        
        for i, label in enumerate(ipd_labels):
            ttk.Label(form_ipd, text=label + ":").grid(row=i, column=0, padx=5, pady=3, sticky=W)
            entry = ttk.Entry(form_ipd, width=30)
            entry.grid(row=i, column=1, padx=5, pady=3)
            self.ipd_entries[label] = entry
        
        # Buttons
        btn_frame = ttk.Frame(form_ipd)
        btn_frame.grid(row=len(ipd_labels), column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="Add IPD", bootstyle="success", command=self.save_ipd).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Update IPD", bootstyle="primary", command=self.update_ipd).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Delete IPD", bootstyle="danger", command=self.delete_ipd).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Clear", bootstyle="warning", command=self.clear_ipd_form).pack(side=tk.LEFT, padx=5)
        
        # IPD Table
        table_frame = ttk.Frame(tab_ipd)
        table_frame.pack(fill=BOTH, expand=True)
        
        self.table_ipd = Treeview(table_frame, columns=["ID"] + ipd_labels, show="headings")
        
        for col in ["ID"] + ipd_labels:
            self.table_ipd.column(col, anchor="center", width=120)
            self.table_ipd.heading(col, text=col)
        
        scroll_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.table_ipd.yview)
        scroll_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.table_ipd.xview)
        self.table_ipd.configure(yscroll=scroll_y.set, xscroll=scroll_x.set)
        
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.table_ipd.pack(fill=BOTH, expand=True)
        
        self.table_ipd.bind("<ButtonRelease-1>", self.select_ipd)
    
    def save_ipd(self):
        """Save a new IPD record"""
        try:
            values = [entry.get() for entry in self.ipd_entries.values()]
            
            # Validate required fields
            if not values[0]:  # Patient ID is required
                messagebox.showerror("Error", "Patient ID is required!")
                return
            
            # Validate admission date format
            try:
                datetime.strptime(values[1], "%Y-%m-%d").date()
            except ValueError:
                messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
                return
            
            # Insert IPD record
            self.cursor.execute("""
                INSERT INTO ipd (patient_id, admission_date, room_number, treatment_plan, discharge_date)
                VALUES (?, ?, ?, ?, ?)
            """, values)
            
            self.conn.commit()
            messagebox.showinfo("Success", "IPD record added successfully!")
            self.load_ipd()
            self.clear_ipd_form()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to add IPD record: {err}")
    
    def load_ipd(self):
        """Load all IPD records into the table"""
        try:
            for row in self.table_ipd.get_children():
                self.table_ipd.delete(row)
            
            self.cursor.execute("SELECT * FROM ipd")
            for row in self.cursor.fetchall():
                self.table_ipd.insert("", "end", values=row)
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to load IPD records: {err}")
    
    def select_ipd(self, event):
        """Select an IPD record from the table"""
        selected_item = self.table_ipd.focus()
        
        if not selected_item:
            return
        
        values = self.table_ipd.item(selected_item, "values")
        
        if not values:
            return
        
        self.selected_ipd_id = values[0]
        
        # Fill the form fields with selected IPD record
        for i, key in enumerate(self.ipd_entries.keys()):
            self.ipd_entries[key].delete(0, tk.END)
            self.ipd_entries[key].insert(0, str(values[i + 1]))
    
    def update_ipd(self):
        """Update the selected IPD record"""
        if not self.selected_ipd_id:
            messagebox.showerror("Error", "Select an IPD record first!")
            return
        
        try:
            values = [entry.get() for entry in self.ipd_entries.values()]
            
            # Validate required fields
            if not values[0]:  # Patient ID is required
                messagebox.showerror("Error", "Patient ID is required!")
                return
            
            # Validate admission date format
            try:
                datetime.strptime(values[1], "%Y-%m-%d").date()
            except ValueError:
                messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
                return
            
            self.cursor.execute("""
                UPDATE ipd 
                SET patient_id=?, admission_date=?, room_number=?, treatment_plan=?, discharge_date=?
                WHERE id=?
            """, values + [self.selected_ipd_id])
            
            self.conn.commit()
            messagebox.showinfo("Success", "IPD record updated successfully!")
            self.load_ipd()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to update IPD record: {err}")
    
    def delete_ipd(self):
        """Delete the selected IPD record"""
        if not self.selected_ipd_id:
            messagebox.showerror("Error", "Select an IPD record first!")
            return
        
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this IPD record?")
        if confirm:
            try:
                self.cursor.execute("DELETE FROM ipd WHERE id = ?", (self.selected_ipd_id,))
                self.conn.commit()
                messagebox.showinfo("Success", "IPD record deleted successfully!")
                self.load_ipd()
                self.selected_ipd_id = None
                self.clear_ipd_form()
            except sqlite3.Error as err:
                messagebox.showerror("Database Error", f"Failed to delete IPD record: {err}")
    
    def clear_ipd_form(self):
        """Clear all IPD form fields"""
        for entry in self.ipd_entries.values():
            entry.delete(0, tk.END)
        self.selected_ipd_id = None

    def create_billing_tab(self):
        """Create the Billing Management tab"""
        tab_billing = ttk.Frame(self.tabs)
        self.tabs.add(tab_billing, text="Billing")
        
        # Billing Form
        ttk.Label(tab_billing, text="Billing Information", font=("Arial", 14, "bold")).pack(pady=5)
        
        form_billing = ttk.Frame(tab_billing)
        form_billing.pack(pady=10)
        
        self.billing_entries = {}
        billing_labels = [
            "Patient ID", "Service", "Amount", "Payment Method", "Due Date", 
            "Insurance Details", "Tax", "Discount", "Total Amount"
        ]
        
        for i, label in enumerate(billing_labels):
            column = 0 if i < 5 else 2
            row = i if i < 5 else i - 5
            
            ttk.Label(form_billing, text=label + ":").grid(row=row, column=column, padx=5, pady=3, sticky=tk.W)
            entry = ttk.Entry(form_billing, width=30)
            entry.grid(row=row, column=column + 1, padx=5, pady=3)
            self.billing_entries[label] = entry
        
        # Buttons
        btn_frame = ttk.Frame(form_billing)
        btn_frame.grid(row=len(billing_labels), column=0, columnspan=4, pady=10)
        
        ttk.Button(btn_frame, text="Add Billing", bootstyle="success", command=self.save_billing).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Update Billing", bootstyle="primary", command=self.update_billing).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Delete Billing", bootstyle="danger", command=self.delete_billing).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Calculate", bootstyle="info", command=self.calculate_bill).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Clear", bootstyle="warning", command=self.clear_billing_form).pack(side=tk.LEFT, padx=5)
        
        # Billing Table
        table_frame = ttk.Frame(tab_billing)
        table_frame.pack(fill=BOTH, expand=True)
        
        self.table_billing = Treeview(table_frame, columns=["ID"] + billing_labels, show="headings")
        
        for col in ["ID"] + billing_labels:
            self.table_billing.column(col, anchor="center", width=120)
            self.table_billing.heading(col, text=col)
        
        scroll_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.table_billing.yview)
        scroll_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.table_billing.xview)
        self.table_billing.configure(yscroll=scroll_y.set, xscroll=scroll_x.set)
        
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.table_billing.pack(fill=BOTH, expand=True)
        
        self.table_billing.bind("<ButtonRelease-1>", self.select_billing)
    
    def calculate_bill(self):
        """Automatically calculate total amount including tax and discount"""
        try:
            amount = float(self.billing_entries["Amount"].get() or 0)
            tax_rate = float(self.billing_entries["Tax"].get() or 0)
            discount = float(self.billing_entries["Discount"].get() or 0)
            
            tax_amount = amount * (tax_rate / 100)
            total_amount = amount + tax_amount - discount
            
            self.billing_entries["Total Amount"].delete(0, END)
            self.billing_entries["Total Amount"].insert(0, f"{total_amount:.2f}")
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers for Amount, Tax, and Discount")
    
    def save_billing(self):
        """Save a new billing record"""
        try:
            patient_id = self.billing_entries["Patient ID"].get()
            service = self.billing_entries["Service"].get()
            amount = self.billing_entries["Amount"].get()
            payment_method = self.billing_entries["Payment Method"].get()
            due_date = self.billing_entries["Due Date"].get()
            insurance_details = self.billing_entries["Insurance Details"].get()
            tax = self.billing_entries["Tax"].get() or "0"
            discount = self.billing_entries["Discount"].get() or "0"
            total_amount = self.billing_entries["Total Amount"].get()
            
            # Validate required fields
            if not patient_id or not service or not amount:
                messagebox.showerror("Error", "Patient ID, Service, and Amount are required!")
                return
            
            # Validate numeric fields
            try:
                amount = float(amount)
                tax = float(tax)
                discount = float(discount)
                total_amount = float(total_amount)
            except ValueError:
                messagebox.showerror("Error", "Amount, Tax, Discount, and Total Amount must be numbers!")
                return
            
            # Validate due date format if provided
            if due_date:
                try:
                    datetime.strptime(due_date, "%Y-%m-%d").date()
                except ValueError:
                    messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
                    return
            
            # Insert billing record
            self.cursor.execute("""
                INSERT INTO billing (
                    patient_id, service, amount, payment_method, due_date, 
                    insurance_details, tax, discount, total_amount
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                patient_id, service, amount, payment_method, due_date, 
                insurance_details, tax, discount, total_amount
            ))
            
            self.conn.commit()
            messagebox.showinfo("Success", "Billing record added successfully!")
            self.load_billing()
            self.clear_billing_form()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to add billing record: {err}")
    
    def load_billing(self):
        """Load all billing records into the table"""
        try:
            for row in self.table_billing.get_children():
                self.table_billing.delete(row)
            
            self.cursor.execute("SELECT * FROM billing")
            for row in self.cursor.fetchall():
                self.table_billing.insert("", "end", values=row)
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to load billing records: {err}")
    
    def select_billing(self, event):
        """Select a billing record from the table"""
        selected_item = self.table_billing.focus()
        
        if not selected_item:
            return
        
        values = self.table_billing.item(selected_item, "values")
        
        if not values:
            return
        
        self.selected_billing_id = values[0]  # Store selected billing ID
        
        # Fill the form fields with selected billing record
        for i, key in enumerate(self.billing_entries.keys()):
            self.billing_entries[key].delete(0, tk.END)
            self.billing_entries[key].insert(0, str(values[i + 1]))
    
    def update_billing(self):
        """Update the selected billing record"""
        if not self.selected_billing_id:
            messagebox.showerror("Error", "Select a billing record first!")
            return
        
        try:
            patient_id = self.billing_entries["Patient ID"].get()
            service = self.billing_entries["Service"].get()
            amount = self.billing_entries["Amount"].get()
            payment_method = self.billing_entries["Payment Method"].get()
            due_date = self.billing_entries["Due Date"].get()
            insurance_details = self.billing_entries["Insurance Details"].get()
            tax = self.billing_entries["Tax"].get() or "0"
            discount = self.billing_entries["Discount"].get() or "0"
            total_amount = self.billing_entries["Total Amount"].get()
            
            # Validate required fields
            if not patient_id or not service or not amount:
                messagebox.showerror("Error", "Patient ID, Service, and Amount are required!")
                return
            
            # Validate numeric fields
            try:
                amount = float(amount)
                tax = float(tax)
                discount = float(discount)
                total_amount = float(total_amount)
            except ValueError:
                messagebox.showerror("Error", "Amount, Tax, Discount, and Total Amount must be numbers!")
                return
            
            # Validate due date format if provided
            if due_date:
                try:
                    datetime.strptime(due_date, "%Y-%m-%d").date()
                except ValueError:
                    messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
                    return
            
            # Update billing record
            self.cursor.execute("""
                UPDATE billing 
                SET patient_id=?, service=?, amount=?, payment_method=?, due_date=?, 
                    insurance_details=?, tax=?, discount=?, total_amount=?
                WHERE id=?
            """, (
                patient_id, service, amount, payment_method, due_date, 
                insurance_details, tax, discount, total_amount, self.selected_billing_id
            ))
            
            self.conn.commit()
            messagebox.showinfo("Success", "Billing record updated successfully!")
            self.load_billing()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to update billing record: {err}")
    
    def delete_billing(self):
        """Delete the selected billing record"""
        if not self.selected_billing_id:
            messagebox.showerror("Error", "Select a billing record first!")
            return
        
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this billing record?")
        if confirm:
            try:
                self.cursor.execute("DELETE FROM billing WHERE id = ?", (self.selected_billing_id,))
                self.conn.commit()
                messagebox.showinfo("Success", "Billing record deleted successfully!")
                self.load_billing()
                self.selected_billing_id = None
                self.clear_billing_form()
            except sqlite3.Error as err:
                messagebox.showerror("Database Error", f"Failed to delete billing record: {err}")
    
    def clear_billing_form(self):
        """Clear all billing form fields"""
        for entry in self.billing_entries.values():
            entry.delete(0, tk.END)
        self.selected_billing_id = None

    def create_prescriptions_tab(self):
        """Create the Prescriptions Management tab"""
        tab_prescriptions = ttk.Frame(self.tabs)
        self.tabs.add(tab_prescriptions, text="Prescriptions")
        
        # Prescriptions Form
        ttk.Label(tab_prescriptions, text="Prescription Information", font=("Arial", 14, "bold")).pack(pady=5)
        
        form_prescriptions = ttk.Frame(tab_prescriptions)
        form_prescriptions.pack(pady=10)
        
        self.prescription_entries = {}
        prescription_labels = [
            "Patient ID", "Medicine", "Dosage", "Instructions", "Doctor Name", 
            "Prescription Date", "Refill Info", "Storage Advice"
        ]
        
        for i, label in enumerate(prescription_labels):
            column = 0 if i < 5 else 2
            row = i if i < 5 else i - 5
            
            ttk.Label(form_prescriptions, text=label + ":").grid(row=row, column=column, padx=5, pady=3, sticky=tk.W)
            entry = ttk.Entry(form_prescriptions, width=30)
            entry.grid(row=row, column=column + 1, padx=5, pady=3)
            self.prescription_entries[label] = entry
        
        # Buttons
        btn_frame = ttk.Frame(form_prescriptions)
        btn_frame.grid(row=len(prescription_labels), column=0, columnspan=4, pady=10)
        
        ttk.Button(btn_frame, text="Add Prescription", bootstyle="success", command=self.save_prescription).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Update Prescription", bootstyle="primary", command=self.update_prescription).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Delete Prescription", bootstyle="danger", command=self.delete_prescription).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Clear", bootstyle="warning", command=self.clear_prescription_form).pack(side=tk.LEFT, padx=5)
        
        # Prescriptions Table
        table_frame = ttk.Frame(tab_prescriptions)
        table_frame.pack(fill=BOTH, expand=True)
        
        self.table_prescriptions = Treeview(table_frame, columns=["ID"] + prescription_labels, show="headings")
        
        for col in ["ID"] + prescription_labels:
            self.table_prescriptions.column(col, anchor="center", width=120)
            self.table_prescriptions.heading(col, text=col)
        
        scroll_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.table_prescriptions.yview)
        scroll_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.table_prescriptions.xview)
        self.table_prescriptions.configure(yscroll=scroll_y.set, xscroll=scroll_x.set)
        
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.table_prescriptions.pack(fill=BOTH, expand=True)
        
        self.table_prescriptions.bind("<ButtonRelease-1>", self.select_prescription)
    
    def save_prescription(self):
        """Save a new prescription record"""
        try:
            values = [entry.get() for entry in self.prescription_entries.values()]
            
            # Validate required fields
            if not values[0] or not values[1] or not values[2] or not values[3]:
                messagebox.showerror("Error", "Patient ID, Medicine, Dosage, and Instructions are required!")
                return
            
            # Validate prescription date format if provided
            if values[5]:
                try:
                    datetime.strptime(values[5], "%Y-%m-%d").date()
                except ValueError:
                    messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
                    return
            
            # Insert prescription record
            self.cursor.execute("""
                INSERT INTO prescriptions (
                    patient_id, medicine, dosage, instructions, doctor_name, 
                    prescription_date, refill_info, storage_advice
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, values)
            
            self.conn.commit()
            messagebox.showinfo("Success", "Prescription added successfully!")
            self.load_prescriptions()
            self.clear_prescription_form()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to add prescription: {err}")
    
    def load_prescriptions(self):
        """Load all prescriptions into the table"""
        try:
            for row in self.table_prescriptions.get_children():
                self.table_prescriptions.delete(row)
            
            self.cursor.execute("SELECT * FROM prescriptions")
            for row in self.cursor.fetchall():
                self.table_prescriptions.insert("", "end", values=row)
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to load prescriptions: {err}")
    
    def select_prescription(self, event):
        """Select a prescription from the table"""
        selected_item = self.table_prescriptions.focus()
        
        if not selected_item:
            return
        
        values = self.table_prescriptions.item(selected_item, "values")
        
        if not values:
            return
        
        self.selected_prescription_id = values[0]
        
        # Fill the form fields with selected prescription
        for i, key in enumerate(self.prescription_entries.keys()):
            self.prescription_entries[key].delete(0, tk.END)
            self.prescription_entries[key].insert(0, str(values[i + 1]))
    
    def update_prescription(self):
        """Update the selected prescription"""
        if not self.selected_prescription_id:
            messagebox.showerror("Error", "Select a prescription first!")
            return
        
        try:
            values = [entry.get() for entry in self.prescription_entries.values()]
            
            # Validate required fields
            if not values[0] or not values[1] or not values[2] or not values[3]:
                messagebox.showerror("Error", "Patient ID, Medicine, Dosage, and Instructions are required!")
                return
            
            # Validate prescription date format if provided
            if values[5]:
                try:
                    datetime.strptime(values[5], "%Y-%m-%d").date()
                except ValueError:
                    messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
                    return
            
            # Update prescription record
            self.cursor.execute("""
                UPDATE prescriptions 
                SET patient_id=?, medicine=?, dosage=?, instructions=?, doctor_name=?, 
                    prescription_date=?, refill_info=?, storage_advice=?
                WHERE id=?
            """, values + [self.selected_prescription_id])
            
            self.conn.commit()
            messagebox.showinfo("Success", "Prescription updated successfully!")
            self.load_prescriptions()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to update prescription: {err}")
    
    def delete_prescription(self):
        """Delete the selected prescription"""
        if not self.selected_prescription_id:
            messagebox.showerror("Error", "Select a prescription first!")
            return
        
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this prescription?")
        if confirm:
            try:
                self.cursor.execute("DELETE FROM prescriptions WHERE id = ?", (self.selected_prescription_id,))
                self.conn.commit()
                messagebox.showinfo("Success", "Prescription deleted successfully!")
                self.load_prescriptions()
                self.selected_prescription_id = None
                self.clear_prescription_form()
            except sqlite3.Error as err:
                messagebox.showerror("Database Error", f"Failed to delete prescription: {err}")
    
    def clear_prescription_form(self):
        """Clear all prescription form fields"""
        for entry in self.prescription_entries.values():
            entry.delete(0, tk.END)
        self.selected_prescription_id = None

    def create_staff_tab(self):
        """Create the Staff Management tab"""
        tab_staff = ttk.Frame(self.tabs)
        self.tabs.add(tab_staff, text="Staff")
        
        # Staff Form
        ttk.Label(tab_staff, text="Staff Information", font=("Arial", 14, "bold")).pack(pady=5)
        
        form_staff = ttk.Frame(tab_staff)
        form_staff.pack(pady=10)
        
        self.staff_entries = {}
        staff_labels = ["Name", "Role", "Phone", "Email", "Department", "Hire Date", "Status"]
        
        for i, label in enumerate(staff_labels):
            column = 0 if i < 4 else 2
            row = i if i < 4 else i - 4
            
            ttk.Label(form_staff, text=label + ":").grid(row=row, column=column, padx=5, pady=3, sticky=tk.W)
            
            if label == "Role":
                entry = ttk.Combobox(form_staff, width=27, values=["Doctor", "Nurse", "Admin", "Receptionist", "Other"])
            elif label == "Status":
                entry = ttk.Combobox(form_staff, width=27, values=["Active", "Inactive"])
            else:
                entry = ttk.Entry(form_staff, width=30)
            
            entry.grid(row=row, column=column + 1, padx=5, pady=3)
            self.staff_entries[label] = entry
        
        # Buttons
        btn_frame = ttk.Frame(form_staff)
        btn_frame.grid(row=len(staff_labels), column=0, columnspan=4, pady=10)
        
        ttk.Button(btn_frame, text="Add Staff", bootstyle="success", command=self.save_staff).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Update Staff", bootstyle="primary", command=self.update_staff).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Delete Staff", bootstyle="danger", command=self.delete_staff).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Clear", bootstyle="warning", command=self.clear_staff_form).pack(side=tk.LEFT, padx=5)
        
        # Staff Table
        table_frame = ttk.Frame(tab_staff)
        table_frame.pack(fill=BOTH, expand=True)
        
        self.table_staff = Treeview(table_frame, columns=["ID"] + staff_labels, show="headings")
        
        for col in ["ID"] + staff_labels:
            self.table_staff.column(col, anchor="center", width=120)
            self.table_staff.heading(col, text=col)
        
        scroll_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.table_staff.yview)
        scroll_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.table_staff.xview)
        self.table_staff.configure(yscroll=scroll_y.set, xscroll=scroll_x.set)
        
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.table_staff.pack(fill=BOTH, expand=True)
        
        self.table_staff.bind("<ButtonRelease-1>", self.select_staff)
    
    def save_staff(self):
        """Save a new staff record"""
        try:
            values = [entry.get() for entry in self.staff_entries.values()]
            
            # Validate required fields
            if not values[0] or not values[1]:  # Name and Role are required
                messagebox.showerror("Error", "Name and Role are required!")
                return
            
            # Validate hire date format if provided
            if values[5]:
                try:
                    datetime.strptime(values[5], "%Y-%m-%d").date()
                except ValueError:
                    messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
                    return
            
            # Insert staff record
            self.cursor.execute("""
                INSERT INTO staff (
                    name, role, phone, email, department, hire_date, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, values)
            
            self.conn.commit()
            messagebox.showinfo("Success", "Staff member added successfully!")
            self.load_staff()
            self.clear_staff_form()
            self.update_dashboard()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to add staff member: {err}")
    
    def load_staff(self):
        """Load all staff members into the table"""
        try:
            for row in self.table_staff.get_children():
                self.table_staff.delete(row)
            
            self.cursor.execute("SELECT * FROM staff")
            for row in self.cursor.fetchall():
                self.table_staff.insert("", "end", values=row)
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to load staff members: {err}")
    
    def select_staff(self, event):
        """Select a staff member from the table"""
        selected_item = self.table_staff.focus()
        
        if not selected_item:
            return
        
        values = self.table_staff.item(selected_item, "values")
        
        if not values:
            return
        
        self.selected_staff_id = values[0]  # Store selected staff ID
        
        # Fill the form fields with selected staff member
        for i, key in enumerate(self.staff_entries.keys()):
            self.staff_entries[key].delete(0, tk.END)
            self.staff_entries[key].insert(0, str(values[i + 1]))
    
    def update_staff(self):
        """Update the selected staff member"""
        if not self.selected_staff_id:
            messagebox.showerror("Error", "Select a staff member first!")
            return
        
        try:
            values = [entry.get() for entry in self.staff_entries.values()]
            values.append(self.selected_staff_id)  # Add ID for WHERE condition
            
            # Validate required fields
            if not values[0] or not values[1]:  # Name and Role are required
                messagebox.showerror("Error", "Name and Role are required!")
                return
            
            # Validate hire date format if provided
            if values[5]:
                try:
                    datetime.strptime(values[5], "%Y-%m-%d").date()
                except ValueError:
                    messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
                    return
            
            # Update staff record
            self.cursor.execute("""
                UPDATE staff 
                SET name=?, role=?, phone=?, email=?, department=?, hire_date=?, status=?
                WHERE id=?
            """, values)
            
            self.conn.commit()
            messagebox.showinfo("Success", "Staff member updated successfully!")
            self.load_staff()
            self.update_dashboard()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to update staff member: {err}")
    
    def delete_staff(self):
        """Delete the selected staff member"""
        if not self.selected_staff_id:
            messagebox.showerror("Error", "Select a staff member first!")
            return
        
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this staff member?")
        if confirm:
            try:
                self.cursor.execute("DELETE FROM staff WHERE id = ?", (self.selected_staff_id,))
                self.conn.commit()
                messagebox.showinfo("Success", "Staff member deleted successfully!")
                self.load_staff()
                self.selected_staff_id = None
                self.clear_staff_form()
                self.update_dashboard()
            except sqlite3.Error as err:
                messagebox.showerror("Database Error", f"Failed to delete staff member: {err}")
    
    def clear_staff_form(self):
        """Clear all staff form fields"""
        for entry in self.staff_entries.values():
            entry.delete(0, tk.END)
        self.selected_staff_id = None

    def create_schedule_tab(self):
        """Create the Staff Scheduling tab"""
        tab_schedule = ttk.Frame(self.tabs)
        self.tabs.add(tab_schedule, text="Scheduling")
        
        # Schedule Form
        ttk.Label(tab_schedule, text="Staff Schedule", font=("Arial", 14, "bold")).pack(pady=5)
        
        form_schedule = ttk.Frame(tab_schedule)
        form_schedule.pack(pady=10)
        
        self.schedule_entries = {}
        schedule_labels = ["Staff ID", "Role", "Shift", "Start Time", "End Time"]
        
        for i, label in enumerate(schedule_labels):
            ttk.Label(form_schedule, text=label + ":").grid(row=i, column=0, padx=5, pady=3, sticky=W)
            
            if label == "Shift":
                entry = ttk.Combobox(form_schedule, width=27, values=["Morning", "Afternoon", "Night"])
            else:
                entry = ttk.Entry(form_schedule, width=30)
            
            entry.grid(row=i, column=1, padx=5, pady=3)
            self.schedule_entries[label] = entry
        
        # Buttons
        btn_frame = ttk.Frame(form_schedule)
        btn_frame.grid(row=len(schedule_labels), column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="Add Schedule", bootstyle="success", command=self.save_schedule).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Update Schedule", bootstyle="primary", command=self.update_schedule).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Delete Schedule", bootstyle="danger", command=self.delete_schedule).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Clear", bootstyle="warning", command=self.clear_schedule_form).pack(side=tk.LEFT, padx=5)
        
        # Schedule Table
        table_frame = ttk.Frame(tab_schedule)
        table_frame.pack(fill=BOTH, expand=True)
        
        self.table_schedule = Treeview(table_frame, columns=["ID"] + schedule_labels, show="headings")
        
        for col in ["ID"] + schedule_labels:
            self.table_schedule.column(col, anchor="center", width=120)
            self.table_schedule.heading(col, text=col)
        
        scroll_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.table_schedule.yview)
        scroll_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.table_schedule.xview)
        self.table_schedule.configure(yscroll=scroll_y.set, xscroll=scroll_x.set)
        
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.table_schedule.pack(fill=BOTH, expand=True)
        
        self.table_schedule.bind("<ButtonRelease-1>", self.select_schedule)
    
    def save_schedule(self):
        """Save a new schedule record"""
        try:
            staff_id = self.schedule_entries["Staff ID"].get()
            role = self.schedule_entries["Role"].get()
            shift = self.schedule_entries["Shift"].get()
            start_time = self.schedule_entries["Start Time"].get()
            end_time = self.schedule_entries["End Time"].get()
            
            # Validate required fields
            if not staff_id or not role or not start_time or not end_time:
                messagebox.showerror("Error", "Staff ID, Role, Start Time, and End Time are required!")
                return
            
            # Validate time formats
            try:
                datetime.strptime(start_time, "%H:%M").time()
                datetime.strptime(end_time, "%H:%M").time()
            except ValueError:
                messagebox.showerror("Error", "Invalid time format! Use HH:MM")
                return
            
            # Insert schedule record
            self.cursor.execute("""
                INSERT INTO staff_schedule (
                    staff_id, role, shift, start_time, end_time
                ) VALUES (?, ?, ?, ?, ?)
            """, (staff_id, role, shift, start_time, end_time))
            
            self.conn.commit()
            messagebox.showinfo("Success", "Schedule added successfully!")
            self.load_schedule()
            self.clear_schedule_form()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to add schedule: {err}")
    
    def load_schedule(self):
        """Load all schedule records into the table"""
        try:
            for row in self.table_schedule.get_children():
                self.table_schedule.delete(row)
            
            self.cursor.execute("SELECT * FROM staff_schedule")
            for row in self.cursor.fetchall():
                self.table_schedule.insert("", "end", values=row)
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to load schedules: {err}")
    
    def select_schedule(self, event):
        """Select a schedule record from the table"""
        selected_item = self.table_schedule.focus()
        
        if not selected_item:
            return
        
        values = self.table_schedule.item(selected_item, "values")
        
        if not values:
            return
        
        self.selected_schedule_id = values[0]  # Store selected schedule ID
        
        # Fill the form fields with selected schedule
        for i, key in enumerate(self.schedule_entries.keys()):
            self.schedule_entries[key].delete(0, tk.END)
            self.schedule_entries[key].insert(0, str(values[i + 1]))
    
    def update_schedule(self):
        """Update the selected schedule record"""
        if not self.selected_schedule_id:
            messagebox.showerror("Error", "Select a schedule first!")
            return
        
        try:
            staff_id = self.schedule_entries["Staff ID"].get()
            role = self.schedule_entries["Role"].get()
            shift = self.schedule_entries["Shift"].get()
            start_time = self.schedule_entries["Start Time"].get()
            end_time = self.schedule_entries["End Time"].get()
            
            # Validate required fields
            if not staff_id or not role or not start_time or not end_time:
                messagebox.showerror("Error", "Staff ID, Role, Start Time, and End Time are required!")
                return
            
            # Validate time formats
            try:
                datetime.strptime(start_time, "%H:%M").time()
                datetime.strptime(end_time, "%H:%M").time()
            except ValueError:
                messagebox.showerror("Error", "Invalid time format! Use HH:MM")
                return
            
            # Update schedule record
            self.cursor.execute("""
                UPDATE staff_schedule 
                SET staff_id=?, role=?, shift=?, start_time=?, end_time=?
                WHERE id=?
            """, (staff_id, role, shift, start_time, end_time, self.selected_schedule_id))
            
            self.conn.commit()
            messagebox.showinfo("Success", "Schedule updated successfully!")
            self.load_schedule()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to update schedule: {err}")
    
    def delete_schedule(self):
        """Delete the selected schedule record"""
        if not self.selected_schedule_id:
            messagebox.showerror("Error", "Select a schedule first!")
            return
        
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this schedule?")
        if confirm:
            try:
                self.cursor.execute("DELETE FROM staff_schedule WHERE id = ?", (self.selected_schedule_id,))
                self.conn.commit()
                messagebox.showinfo("Success", "Schedule deleted successfully!")
                self.load_schedule()
                self.selected_schedule_id = None
                self.clear_schedule_form()
            except sqlite3.Error as err:
                messagebox.showerror("Database Error", f"Failed to delete schedule: {err}")
    
    def clear_schedule_form(self):
        """Clear all schedule form fields"""
        for entry in self.schedule_entries.values():
            entry.delete(0, tk.END)
        self.selected_schedule_id = None

    def create_attendance_tab(self):
        """Create the Attendance Tracking tab"""
        tab_attendance = ttk.Frame(self.tabs)
        self.tabs.add(tab_attendance, text="Attendance")
        
        # Attendance Form
        ttk.Label(tab_attendance, text="Attendance Tracking", font=("Arial", 14, "bold")).pack(pady=5)
        
        form_attendance = ttk.Frame(tab_attendance)
        form_attendance.pack(pady=10)
        
        self.attendance_entries = {}
        attendance_labels = ["Staff ID", "Date", "Status"]
        
        for i, label in enumerate(attendance_labels):
            ttk.Label(form_attendance, text=label + ":").grid(row=i, column=0, padx=5, pady=3, sticky=W)
            
            if label == "Status":
                entry = ttk.Combobox(form_attendance, width=27, values=["Present", "Absent", "Late", "On Leave"])
            else:
                entry = ttk.Entry(form_attendance, width=30)
            
            entry.grid(row=i, column=1, padx=5, pady=3)
            self.attendance_entries[label] = entry
        
        # Buttons
        btn_frame = ttk.Frame(form_attendance)
        btn_frame.grid(row=len(attendance_labels), column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="Mark Attendance", bootstyle="success", command=self.save_attendance).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Update Attendance", bootstyle="primary", command=self.update_attendance).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Delete Attendance", bootstyle="danger", command=self.delete_attendance).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Clear", bootstyle="warning", command=self.clear_attendance_form).pack(side=tk.LEFT, padx=5)
        
        # Attendance Table
        table_frame = ttk.Frame(tab_attendance)
        table_frame.pack(fill=BOTH, expand=True)
        
        self.table_attendance = Treeview(table_frame, columns=["ID"] + attendance_labels, show="headings")
        
        for col in ["ID"] + attendance_labels:
            self.table_attendance.column(col, anchor="center", width=120)
            self.table_attendance.heading(col, text=col)
        
        scroll_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.table_attendance.yview)
        scroll_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.table_attendance.xview)
        self.table_attendance.configure(yscroll=scroll_y.set, xscroll=scroll_x.set)
        
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.table_attendance.pack(fill=BOTH, expand=True)
        
        self.table_attendance.bind("<ButtonRelease-1>", self.select_attendance)
    
    def save_attendance(self):
        """Save a new attendance record"""
        try:
            staff_id = self.attendance_entries["Staff ID"].get()
            date = self.attendance_entries["Date"].get()
            status = self.attendance_entries["Status"].get()
            
            # Validate required fields
            if not staff_id or not date or not status:
                messagebox.showerror("Error", "Staff ID, Date, and Status are required!")
                return
            
            # Validate date format
            try:
                datetime.strptime(date, "%Y-%m-%d").date()
            except ValueError:
                messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
                return
            
            # Insert attendance record
            self.cursor.execute("""
                INSERT INTO attendance (
                    staff_id, date, status
                ) VALUES (?, ?, ?)
            """, (staff_id, date, status))
            
            self.conn.commit()
            messagebox.showinfo("Success", "Attendance marked successfully!")
            self.load_attendance()
            self.clear_attendance_form()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to mark attendance: {err}")
    
    def load_attendance(self):
        """Load all attendance records into the table"""
        try:
            for row in self.table_attendance.get_children():
                self.table_attendance.delete(row)
            
            self.cursor.execute("SELECT * FROM attendance")
            for row in self.cursor.fetchall():
                self.table_attendance.insert("", "end", values=row)
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to load attendance records: {err}")
    
    def select_attendance(self, event):
        """Select an attendance record from the table"""
        selected_item = self.table_attendance.focus()
        
        if not selected_item:
            return
        
        values = self.table_attendance.item(selected_item, "values")
        
        if not values:
            return
        
        self.selected_attendance_id = values[0]  # Store selected attendance ID
        
        # Fill the form fields with selected attendance
        for i, key in enumerate(self.attendance_entries.keys()):
            self.attendance_entries[key].delete(0, tk.END)
            self.attendance_entries[key].insert(0, str(values[i + 1]))
    
    def update_attendance(self):
        """Update the selected attendance record"""
        if not self.selected_attendance_id:
            messagebox.showerror("Error", "Select an attendance record first!")
            return
        
        try:
            staff_id = self.attendance_entries["Staff ID"].get()
            date = self.attendance_entries["Date"].get()
            status = self.attendance_entries["Status"].get()
            
            # Validate required fields
            if not staff_id or not date or not status:
                messagebox.showerror("Error", "Staff ID, Date, and Status are required!")
                return
            
            # Validate date format
            try:
                datetime.strptime(date, "%Y-%m-%d").date()
            except ValueError:
                messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
                return
            
            # Update attendance record
            self.cursor.execute("""
                UPDATE attendance 
                SET staff_id=?, date=?, status=?
                WHERE id=?
            """, (staff_id, date, status, self.selected_attendance_id))
            
            self.conn.commit()
            messagebox.showinfo("Success", "Attendance updated successfully!")
            self.load_attendance()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to update attendance: {err}")
    
    def delete_attendance(self):
        """Delete the selected attendance record"""
        if not self.selected_attendance_id:
            messagebox.showerror("Error", "Select an attendance record first!")
            return
        
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this attendance record?")
        if confirm:
            try:
                self.cursor.execute("DELETE FROM attendance WHERE id = ?", (self.selected_attendance_id,))
                self.conn.commit()
                messagebox.showinfo("Success", "Attendance record deleted successfully!")
                self.load_attendance()
                self.selected_attendance_id = None
                self.clear_attendance_form()
            except sqlite3.Error as err:
                messagebox.showerror("Database Error", f"Failed to delete attendance record: {err}")
    
    def clear_attendance_form(self):
        """Clear all attendance form fields"""
        for entry in self.attendance_entries.values():
            entry.delete(0, tk.END)
        self.selected_attendance_id = None

    def create_bed_management_tab(self):
        """Create the Bed Management tab"""
        tab_bed = ttk.Frame(self.tabs)
        self.tabs.add(tab_bed, text="Bed Management")
        
        # Bed Management Form
        ttk.Label(tab_bed, text="Bed Management", font=("Arial", 14, "bold")).pack(pady=5)
        
        form_bed = ttk.Frame(tab_bed)
        form_bed.pack(pady=10)
        
        self.bed_entries = {}
        bed_labels = ["Bed Number", "Room Number", "Patient ID"]
        
        for i, label in enumerate(bed_labels):
            ttk.Label(form_bed, text=label + ":").grid(row=i, column=0, padx=5, pady=3, sticky=W)
            entry = ttk.Entry(form_bed, width=30)
            entry.grid(row=i, column=1, padx=5, pady=3)
            self.bed_entries[label] = entry
        
        # Buttons
        btn_frame = ttk.Frame(form_bed)
        btn_frame.grid(row=len(bed_labels), column=0, columnspan=2, pady=10)
        
        ttk.Button(btn_frame, text="Add Bed", bootstyle="success", command=self.add_bed).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Assign Bed", bootstyle="primary", command=self.assign_bed).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Release Bed", bootstyle="danger", command=self.release_bed).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Clear", bootstyle="warning", command=self.clear_bed_form).pack(side=tk.LEFT, padx=5)
        
        # Bed Table
        table_frame = ttk.Frame(tab_bed)
        table_frame.pack(fill=BOTH, expand=True)
        
        self.table_bed = Treeview(table_frame, columns=["ID", "Bed Number", "Room Number", "Status", "Patient ID"], show="headings")
        
        for col in ["ID", "Bed Number", "Room Number", "Status", "Patient ID"]:
            self.table_bed.column(col, anchor="center", width=120)
            self.table_bed.heading(col, text=col)
        
        scroll_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.table_bed.yview)
        scroll_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.table_bed.xview)
        self.table_bed.configure(yscroll=scroll_y.set, xscroll=scroll_x.set)
        
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.table_bed.pack(fill=BOTH, expand=True)
        
        self.load_beds()
    
    def add_bed(self):
        """Add a new bed to the system"""
        try:
            bed_number = self.bed_entries["Bed Number"].get()
            room_number = self.bed_entries["Room Number"].get()
            
            # Validate required fields
            if not bed_number:
                messagebox.showerror("Error", "Bed Number is required!")
                return
            
            # Insert bed record
            self.cursor.execute("""
                INSERT INTO bed_management (
                    bed_number, room_number, status
                ) VALUES (?, ?, 'Available')
            """, (bed_number, room_number))
            
            self.conn.commit()
            messagebox.showinfo("Success", "Bed added successfully!")
            self.load_beds()
            self.clear_bed_form()
            self.update_dashboard()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to add bed: {err}")
    
    def assign_bed(self):
        """Assign a bed to a patient"""
        selected_item = self.table_bed.selection()
        
        if not selected_item:
            messagebox.showerror("Error", "Select a bed first!")
            return
        
        try:
            bed_id = self.table_bed.item(selected_item, "values")[0]
            patient_id = self.bed_entries["Patient ID"].get()
            
            # Validate required fields
            if not patient_id:
                messagebox.showerror("Error", "Patient ID is required!")
                return
            
            # Assign bed to patient
            self.cursor.execute("""
                UPDATE bed_management 
                SET status='Occupied', patient_id=?
                WHERE id=?
            """, (patient_id, bed_id))
            
            self.conn.commit()
            messagebox.showinfo("Success", "Bed assigned successfully!")
            self.load_beds()
            self.clear_bed_form()
            self.update_dashboard()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to assign bed: {err}")
    
    def release_bed(self):
        """Release a bed from a patient"""
        selected_item = self.table_bed.selection()
        
        if not selected_item:
            messagebox.showerror("Error", "Select a bed first!")
            return
        
        try:
            bed_id = self.table_bed.item(selected_item, "values")[0]
            
            # Release bed
            self.cursor.execute("""
                UPDATE bed_management 
                SET status='Available', patient_id=NULL
                WHERE id=?
            """, (bed_id,))
            
            self.conn.commit()
            messagebox.showinfo("Success", "Bed released successfully!")
            self.load_beds()
            self.update_dashboard()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to release bed: {err}")
    
    def load_beds(self):
        """Load all beds into the table"""
        try:
            for row in self.table_bed.get_children():
                self.table_bed.delete(row)
            
            self.cursor.execute("SELECT * FROM bed_management")
            for row in self.cursor.fetchall():
                self.table_bed.insert("", "end", values=row)
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to load beds: {err}")
    
    def clear_bed_form(self):
        """Clear all bed form fields"""
        for entry in self.bed_entries.values():
            entry.delete(0, tk.END)

    def create_appointments_tab(self):
        """Create the Appointments Management tab"""
        tab_appointments = ttk.Frame(self.tabs)
        self.tabs.add(tab_appointments, text="Appointments")
        
        # Appointments Form
        ttk.Label(tab_appointments, text="Appointment Information", font=("Arial", 14, "bold")).pack(pady=5)
        
        form_appointments = ttk.Frame(tab_appointments)
        form_appointments.pack(pady=10)
        
        self.appointment_entries = {}
        appointment_labels = ["Patient ID", "Doctor ID", "Appointment Date", "Appointment Time", "Reason", "Status"]
        
        for i, label in enumerate(appointment_labels):
            column = 0 if i < 3 else 2
            row = i if i < 3 else i - 3
            
            ttk.Label(form_appointments, text=label + ":").grid(row=row, column=column, padx=5, pady=3, sticky=W)
            
            if label == "Status":
                entry = ttk.Combobox(form_appointments, width=27, values=["Scheduled", "Completed", "Canceled"])
            else:
                entry = ttk.Entry(form_appointments, width=30)
            
            entry.grid(row=row, column=column + 1, padx=5, pady=3)
            self.appointment_entries[label] = entry
        
        # Buttons
        btn_frame = ttk.Frame(form_appointments)
        btn_frame.grid(row=len(appointment_labels), column=0, columnspan=4, pady=10)
        
        ttk.Button(btn_frame, text="Add Appointment", bootstyle="success", command=self.save_appointment).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Update Appointment", bootstyle="primary", command=self.update_appointment).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Delete Appointment", bootstyle="danger", command=self.delete_appointment).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Clear", bootstyle="warning", command=self.clear_appointment_form).pack(side=tk.LEFT, padx=5)
        
        # Appointments Table
        table_frame = ttk.Frame(tab_appointments)
        table_frame.pack(fill=BOTH, expand=True)
        
        self.table_appointments = Treeview(table_frame, columns=["ID"] + appointment_labels, show="headings")
        
        for col in ["ID"] + appointment_labels:
            self.table_appointments.column(col, anchor="center", width=120)
            self.table_appointments.heading(col, text=col)
        
        scroll_y = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.table_appointments.yview)
        scroll_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.table_appointments.xview)
        self.table_appointments.configure(yscroll=scroll_y.set, xscroll=scroll_x.set)
        
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        self.table_appointments.pack(fill=BOTH, expand=True)
        
        self.table_appointments.bind("<ButtonRelease-1>", self.select_appointment)
    
    def save_appointment(self):
        """Save a new appointment record"""
        try:
            values = [entry.get() for entry in self.appointment_entries.values()]
            
            # Validate required fields
            if not values[0] or not values[1] or not values[2] or not values[3]:
                messagebox.showerror("Error", "Patient ID, Doctor ID, Appointment Date, and Appointment Time are required!")
                return
            
            # Validate date format
            try:
                datetime.strptime(values[2], "%Y-%m-%d").date()
            except ValueError:
                messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
                return
            
            # Validate time format
            try:
                datetime.strptime(values[3], "%H:%M").time()
            except ValueError:
                messagebox.showerror("Error", "Invalid time format! Use HH:MM")
                return
            
            # Insert appointment record
            self.cursor.execute("""
                INSERT INTO appointments (
                    patient_id, doctor_id, appointment_date, appointment_time, reason, status
                ) VALUES (?, ?, ?, ?, ?, ?)
            """, values)
            
            self.conn.commit()
            messagebox.showinfo("Success", "Appointment added successfully!")
            self.load_appointments()
            self.clear_appointment_form()
            self.update_dashboard()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to add appointment: {err}")
    
    def load_appointments(self):
        """Load all appointments into the table"""
        try:
            for row in self.table_appointments.get_children():
                self.table_appointments.delete(row)
            
            self.cursor.execute("SELECT * FROM appointments")
            for row in self.cursor.fetchall():
                self.table_appointments.insert("", "end", values=row)
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to load appointments: {err}")
    
    def select_appointment(self, event):
        """Select an appointment from the table"""
        selected_item = self.table_appointments.focus()
        
        if not selected_item:
            return
        
        values = self.table_appointments.item(selected_item, "values")
        
        if not values:
            return
        
        self.selected_appointment_id = values[0]  # Store selected appointment ID
        
        # Fill the form fields with selected appointment
        for i, key in enumerate(self.appointment_entries.keys()):
            self.appointment_entries[key].delete(0, tk.END)
            self.appointment_entries[key].insert(0, str(values[i + 1]))
    
    def update_appointment(self):
        """Update the selected appointment"""
        if not self.selected_appointment_id:
            messagebox.showerror("Error", "Select an appointment first!")
            return
        
        try:
            values = [entry.get() for entry in self.appointment_entries.values()]
            
            # Validate required fields
            if not values[0] or not values[1] or not values[2] or not values[3]:
                messagebox.showerror("Error", "Patient ID, Doctor ID, Appointment Date, and Appointment Time are required!")
                return
            
            # Validate date format
            try:
                datetime.strptime(values[2], "%Y-%m-%d").date()
            except ValueError:
                messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
                return
            
            # Validate time format
            try:
                datetime.strptime(values[3], "%H:%M").time()
            except ValueError:
                messagebox.showerror("Error", "Invalid time format! Use HH:MM")
                return
            
            # Update appointment record
            self.cursor.execute("""
                UPDATE appointments 
                SET patient_id=?, doctor_id=?, appointment_date=?, appointment_time=?, reason=?, status=?
                WHERE id=?
            """, values + [self.selected_appointment_id])
            
            self.conn.commit()
            messagebox.showinfo("Success", "Appointment updated successfully!")
            self.load_appointments()
            self.update_dashboard()
        except sqlite3.Error as err:
            messagebox.showerror("Database Error", f"Failed to update appointment: {err}")
    
    def delete_appointment(self):
        """Delete the selected appointment"""
        if not self.selected_appointment_id:
            messagebox.showerror("Error", "Select an appointment first!")
            return
        
        confirm = messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this appointment?")
        if confirm:
            try:
                self.cursor.execute("DELETE FROM appointments WHERE id = ?", (self.selected_appointment_id,))
                self.conn.commit()
                messagebox.showinfo("Success", "Appointment deleted successfully!")
                self.load_appointments()
                self.selected_appointment_id = None
                self.clear_appointment_form()
                self.update_dashboard()
            except sqlite3.Error as err:
                messagebox.showerror("Database Error", f"Failed to delete appointment: {err}")
    
    def clear_appointment_form(self):
        """Clear all appointment form fields"""
        for entry in self.appointment_entries.values():
            entry.delete(0, tk.END)
        self.selected_appointment_id = None

    def load_initial_data(self):
        """Load initial data into all tables"""
        self.load_patients()
        self.load_opd()
        self.load_ipd()
        self.load_billing()
        self.load_prescriptions()
        self.load_staff()
        self.load_schedule()
        self.load_attendance()
        self.load_beds()
        self.load_appointments()
        self.load_inventory()
        self.update_dashboard()

# Main application
if __name__ == "__main__":
    root = ttk.Window(themename="superhero")
    app = HospitalManagementSystem(root)
    root.mainloop()