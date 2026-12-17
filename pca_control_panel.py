
import tkinter as tk
from tkinter import ttk, messagebox

import pca_config as config


class PCAControlPanel:

    def __init__(self, root, simulator):
        self.root = root
        self.simulator = simulator

        self.root.title("PCA Simulator - Control Panel")
        self.root.geometry("950x720")
        self.root.minsize(800, 600)

        self.value_labels = {}

        self.build_gui()
        self.refresh()

    def build_gui(self):
        title = ttk.Label(
            self.root,
            text="PCA SIMULATOR CONTROL PANEL",
            font=("Arial", 18, "bold")
        )
        title.pack(pady=12)

        # ----------------------------------
        # LIVE STATUS
        # ----------------------------------

        status_frame = ttk.LabelFrame(
            self.root, text="Live PCA Status", padding=12
        )
        status_frame.pack(fill="x", padx=15, pady=8)

        fields = [
            ("PCA ID", "pca_id"),
            ("System Online", "system_online"),
            ("PCA Status", "pca_status"),
            ("PCA Mode", "pca_mode"),
            ("Aircraft Type", "aircraft_type"),
            ("Discharge Temperature", "discharge_temperature"),
            ("Discharge Pressure", "discharge_pressure"),
            ("Instantaneous Power (kW)", "instantaneous_power_kw"),
            ("Cumulative Energy (kWh)", "energy_kwh"),
            ("Fan Frequency (Hz)", "fan_frequency"),
            ("Fault Warning Word", "fault_warning_word"),
            ("Update Count", "update_count")
        ]

        for index, (label, key) in enumerate(fields):
            row = index // 2
            column = (index % 2) * 2

            ttk.Label(
                status_frame,
                text=label + ":",
                font=("Arial", 10, "bold")
            ).grid(row=row, column=column, sticky="w", padx=8, pady=6)

            value_label = ttk.Label(
                status_frame,
                text="--",
                font=("Arial", 10)
            )
            value_label.grid(
                row=row, column=column + 1,
                sticky="w", padx=8, pady=6
            )

            self.value_labels[key] = value_label

        # ----------------------------------
        # OPERATING CONTROLS
        # ----------------------------------

        controls = ttk.LabelFrame(
            self.root, text="Operating Controls", padding=12
        )
        controls.pack(fill="x", padx=15, pady=8)

        ttk.Button(
            controls,
            text="PCA ON",
            command=lambda: self.simulator.set_status("ON")
        ).grid(row=0, column=0, padx=8, pady=8)

        ttk.Button(
            controls,
            text="PCA OFF",
            command=lambda: self.simulator.set_status("OFF")
        ).grid(row=0, column=1, padx=8, pady=8)

        ttk.Label(controls, text="Mode:").grid(
            row=0, column=2, padx=8
        )

        self.mode_var = tk.StringVar(value="AUTOMATIC")

        mode_box = ttk.Combobox(
            controls,
            textvariable=self.mode_var,
            values=["AUTOMATIC", "MANUAL"],
            state="readonly",
            width=14
        )
        mode_box.grid(row=0, column=3, padx=8)

        ttk.Button(
            controls,
            text="Apply Mode",
            command=self.apply_mode
        ).grid(row=0, column=4, padx=8)

        ttk.Label(controls, text="Aircraft:").grid(
            row=1, column=0, padx=8
        )

        self.aircraft_var = tk.StringVar(value="A320")

        aircraft_box = ttk.Combobox(
            controls,
            textvariable=self.aircraft_var,
            values=list(config.AIRCRAFT_TYPES.keys()),
            state="readonly",
            width=14
        )
        aircraft_box.grid(row=1, column=1, padx=8)

        ttk.Button(
            controls,
            text="Apply Aircraft",
            command=self.apply_aircraft
        ).grid(row=1, column=2, padx=8)

        ttk.Button(
            controls,
            text="System Online",
            command=lambda: self.simulator.set_system_online(True)
        ).grid(row=1, column=3, padx=8)

        ttk.Button(
            controls,
            text="System Offline",
            command=lambda: self.simulator.set_system_online(False)
        ).grid(row=1, column=4, padx=8)

        # ----------------------------------
        # FAULT CONTROLS
        # ----------------------------------

        fault_frame = ttk.LabelFrame(
            self.root, text="Fault Injection Controls", padding=12
        )
        fault_frame.pack(fill="x", padx=15, pady=8)

        fault_names = [
            ("SYSTEM_FAILURE", "System Failure"),
            ("INTERFACE_COMM_FAILURE", "Interface Communication Failure"),
            ("SIGNAL_PROCESSOR_FAILURE", "Signal Processor Failure")
        ]

        for index, (fault_code, label) in enumerate(fault_names):
            ttk.Button(
                fault_frame,
                text="Activate " + label,
                command=lambda name=fault_code:
                    self.simulator.set_fault(name, True)
            ).grid(row=index, column=0, padx=8, pady=5, sticky="w")

            ttk.Button(
                fault_frame,
                text="Clear " + label,
                command=lambda name=fault_code:
                    self.simulator.set_fault(name, False)
            ).grid(row=index, column=1, padx=8, pady=5, sticky="w")

        ttk.Button(
            fault_frame,
            text="Clear All Faults",
            command=self.simulator.clear_all_faults
        ).grid(row=3, column=0, padx=8, pady=8)

        # ----------------------------------
        # REGISTER VIEW
        # ----------------------------------

        register_frame = ttk.LabelFrame(
            self.root, text="Modbus Register Values", padding=10
        )
        register_frame.pack(fill="both", expand=True, padx=15, pady=8)

        columns = ("function", "address", "description", "value")

        self.register_table = ttk.Treeview(
            register_frame,
            columns=columns,
            show="headings",
            height=9
        )

        headings = {
            "function": "Function Code",
            "address": "Address",
            "description": "Description",
            "value": "Current Value"
        }

        for column, heading in headings.items():
            self.register_table.heading(column, text=heading)

        self.register_table.column("function", width=110)
        self.register_table.column("address", width=100)
        self.register_table.column("description", width=280)
        self.register_table.column("value", width=120)

        self.register_table.pack(fill="both", expand=True)

        self.register_rows = {}

        register_definitions = [
            ("FC01", 262, "System Online"),
            ("FC02", 532, "PCA Automatic Mode"),
            ("FC02", 533, "Aircraft Selected"),
            ("FC04", 1027, "System Status Word"),
            ("FC04", 1028, "Fault Warning Word"),
            ("FC04", 1042, "Energy Low Word"),
            ("FC04", 1043, "Energy High Word"),
            ("FC04", 1052, "Instantaneous Power"),
            ("FC04", 1060, "Discharge Pressure"),
            ("FC04", 1063, "Discharge Temperature"),
            ("FC04", 1082, "Fan Frequency"),
            ("FC04", 1100, "Demo PCA Mode Code"),
            ("FC04", 1101, "Demo Aircraft Type Code")
        ]

        for function, address, description in register_definitions:
            item = self.register_table.insert(
                "",
                "end",
                values=(function, address, description, "--")
            )
            self.register_rows[address] = item

    def apply_mode(self):
        try:
            self.simulator.set_mode(self.mode_var.get())
        except ValueError as error:
            messagebox.showerror("Invalid Mode", str(error))

    def apply_aircraft(self):
        try:
            self.simulator.set_aircraft_type(self.aircraft_var.get())
        except ValueError as error:
            messagebox.showerror("Invalid Aircraft", str(error))

    def refresh(self):
        data = self.simulator.get_simulation_data()

        for key, label in self.value_labels.items():
            value = data[key]

            if isinstance(value, float):
                value = f"{value:.2f}"

            label.config(text=str(value))

        # Import here to use the same mapping as the Modbus server.
        from pca_register_mapping import (
            create_fc01_values,
            create_fc02_values,
            create_fc04_values
        )

        register_values = {}
        register_values.update(create_fc01_values(data))
        register_values.update(create_fc02_values(data))
        register_values.update(create_fc04_values(data))

        for address, item in self.register_rows.items():
            value = register_values.get(address, "--")

            self.register_table.item(
                item,
                values=(
                    self.register_table.set(item, "function"),
                    address,
                    self.register_table.set(item, "description"),
                    value
                )
            )

        self.mode_var.set(data["pca_mode"])
        self.aircraft_var.set(data["aircraft_type"])

        self.root.after(1000, self.refresh)
