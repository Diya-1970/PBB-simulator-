import tkinter as tk
from tkinter import ttk, messagebox
import time
import config
from register_mapping import create_register_values


class PBBControlPanel:
    """Tkinter dashboard. Reads and controls the same PBBSimulator used by Modbus."""

    BG = "#eef2f7"
    CARD = "#ffffff"
    TEXT = "#172033"
    MUTED = "#64748b"
    GREEN = "#15803d"
    RED = "#b91c1c"
    BLUE = "#1d4ed8"
    AMBER = "#b45309"

    def __init__(self, root, simulator):
        self.root = root
        self.simulator = simulator
        self.root.title("PBB Simulator | YIAPL - BMS Interface")
        self.root.geometry("1180x850")
        self.root.minsize(1000, 720)
        self.root.configure(bg=self.BG)
        self._build_ui()
        self._refresh()

    def _build_ui(self):
        header = tk.Frame(self.root, bg="#14213d", padx=22, pady=15)
        header.pack(fill="x")
        tk.Label(
            header, text="PBB SIMULATOR CONTROL PANEL",
            bg="#14213d", fg="white", font=("Segoe UI", 19, "bold")
        ).pack(side="left")
        self.mode_badge = tk.Label(
            header, text="AUTOMATIC MODE", bg="#166534", fg="white",
            font=("Segoe UI", 10, "bold"), padx=12, pady=7
        )
        self.mode_badge.pack(side="right")

        info = tk.Frame(self.root, bg=self.BG, padx=20, pady=10)
        info.pack(fill="x")
        tk.Label(
            info, text=f"PBB ID: {config.PBB_ID}     |     "
                       f"Modbus TCP: {config.SERVER_HOST}:{config.SERVER_PORT}     |     "
                       f"EBO polling: {config.EBO_POLL_INTERVAL} sec",
            bg=self.BG, fg=self.MUTED, font=("Segoe UI", 10)
        ).pack(anchor="w")

        content = tk.Frame(self.root, bg=self.BG, padx=16, pady=4)
        content.pack(fill="both", expand=True)

        top = tk.Frame(content, bg=self.BG)
        top.pack(fill="x")
        self.state_value = self._metric_card(top, "OPERATING STATE", "—", self.BLUE)
        self.pbb_alarm_value = self._metric_card(top, "PBB ALARM", "—", self.GREEN)
        self.safety_alarm_value = self._metric_card(top, "SAFETY ALARM", "—", self.GREEN)
        self.power_value = self._metric_card(top, "POWER", "—", self.BLUE)

        middle = tk.Frame(content, bg=self.BG)
        middle.pack(fill="both", expand=True, pady=(12, 0))

        left = tk.Frame(middle, bg=self.CARD, padx=14, pady=12,
                        highlightthickness=1, highlightbackground="#dbe2ea")
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        right = tk.Frame(middle, bg=self.CARD, padx=14, pady=12,
                         highlightthickness=1, highlightbackground="#dbe2ea")
        right.pack(side="left", fill="both", expand=True, padx=(8, 0))

        self._section_title(left, "LIVE PBB PARAMETERS")
        self.parameter_vars = {}
        for label in ["AC Breaker", "24V DC UPS", "AC Status",
                      "Energy (kWh)", "Running Time (minutes)"]:
            self._value_row(left, label, self.parameter_vars)

        self._section_title(left, "MODBUS INPUT REGISTERS")
        self.register_tree = ttk.Treeview(
            left, columns=("address", "value", "hex"), show="headings", height=7
        )
        for col, heading, width in [
            ("address", "ICD Register", 130),
            ("value", "Decimal Value", 130),
            ("hex", "Hex", 100),
        ]:
            self.register_tree.heading(col, text=heading)
            self.register_tree.column(col, width=width, anchor="center")
        self.register_tree.pack(fill="x", pady=(6, 2))

        self._section_title(right, "PBB FAULTS")
        self.pbb_fault_vars = {}
        self._fault_rows(right, self.simulator.PBB_FAULTS, "pbb", self.pbb_fault_vars)

        self._section_title(right, "SAFETY FAULTS")
        self.safety_fault_vars = {}
        self._fault_rows(right, self.simulator.SAFETY_FAULTS, "safety", self.safety_fault_vars)

        controls = tk.Frame(content, bg=self.CARD, padx=14, pady=12,
                            highlightthickness=1, highlightbackground="#dbe2ea")
        controls.pack(fill="x", pady=(12, 0))
        self._section_title(controls, "CONTROL & TESTING")

        row1 = tk.Frame(controls, bg=self.CARD)
        row1.pack(fill="x", pady=3)
        tk.Label(row1, text="Simulation mode:", bg=self.CARD, fg=self.TEXT,
                 font=("Segoe UI", 10, "bold")).pack(side="left")
        self.mode_var = tk.StringVar(value="AUTOMATIC")
        ttk.Radiobutton(row1, text="Automatic (random)", variable=self.mode_var,
                        value="AUTOMATIC", command=self._change_mode).pack(side="left", padx=10)
        ttk.Radiobutton(row1, text="Manual testing", variable=self.mode_var,
                        value="MANUAL", command=self._change_mode).pack(side="left", padx=10)

        row2 = tk.Frame(controls, bg=self.CARD)
        row2.pack(fill="x", pady=5)
        tk.Label(row2, text="Manual PBB state:", bg=self.CARD,
                 font=("Segoe UI", 10, "bold")).pack(side="left")
        self.state_choice = tk.StringVar(value="ON")
        ttk.Combobox(row2, textvariable=self.state_choice,
                     values=["OFF", "ON", "AUTO"], state="readonly",
                     width=10).pack(side="left", padx=8)
        ttk.Button(row2, text="Apply State", command=self._apply_state).pack(side="left")
        ttk.Button(row2, text="AC ON", command=lambda: self._set_ac(True)).pack(side="left", padx=(18, 4))
        ttk.Button(row2, text="AC OFF", command=lambda: self._set_ac(False)).pack(side="left", padx=4)
        ttk.Button(row2, text="AC Breaker ON", command=lambda: self._set_breaker(True)).pack(side="left", padx=(18, 4))
        ttk.Button(row2, text="AC Breaker OFF", command=lambda: self._set_breaker(False)).pack(side="left", padx=4)
        ttk.Button(row2, text="UPS ON", command=lambda: self._set_ups(True)).pack(side="left", padx=(18, 4))
        ttk.Button(row2, text="UPS OFF", command=lambda: self._set_ups(False)).pack(side="left", padx=4)

        self.status_line = tk.StringVar(value="Starting simulator...")
        tk.Label(self.root, textvariable=self.status_line, bg="#14213d",
                 fg="#e2e8f0", anchor="w", padx=16, pady=8,
                 font=("Segoe UI", 9)).pack(fill="x")

    def _metric_card(self, parent, title, initial, color):
        card = tk.Frame(parent, bg=self.CARD, padx=14, pady=12,
                        highlightthickness=1, highlightbackground="#dbe2ea")
        card.pack(side="left", fill="both", expand=True, padx=5)
        tk.Label(card, text=title, bg=self.CARD, fg=self.MUTED,
                 font=("Segoe UI", 9, "bold")).pack(anchor="w")
        value = tk.Label(card, text=initial, bg=self.CARD, fg=color,
                         font=("Segoe UI", 17, "bold"))
        value.pack(anchor="w", pady=(5, 0))
        return value

    def _section_title(self, parent, title):
        tk.Label(parent, text=title, bg=self.CARD, fg=self.TEXT,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(0, 7))

    def _value_row(self, parent, label, variables):
        row = tk.Frame(parent, bg=self.CARD)
        row.pack(fill="x", pady=2)
        tk.Label(row, text=label, bg=self.CARD, fg=self.MUTED,
                 font=("Segoe UI", 9)).pack(side="left")
        var = tk.StringVar(value="—")
        variables[label] = var
        tk.Label(row, textvariable=var, bg=self.CARD, fg=self.TEXT,
                 font=("Segoe UI", 9, "bold")).pack(side="right")

    def _fault_rows(self, parent, faults, kind, variables):
        for fault in faults:
            row = tk.Frame(parent, bg=self.CARD)
            row.pack(fill="x", pady=2)
            status = tk.Label(row, text="NORMAL", bg="#dcfce7", fg=self.GREEN,
                              width=9, font=("Segoe UI", 8, "bold"))
            status.pack(side="left", padx=(0, 7))
            tk.Label(row, text=fault, bg=self.CARD, fg=self.TEXT,
                     font=("Segoe UI", 9), anchor="w").pack(side="left", fill="x", expand=True)
            variables[fault] = status
            if kind == "pbb":
                activate = lambda f=fault: self._fault_action("pbb", f, True)
                clear = lambda f=fault: self._fault_action("pbb", f, False)
            else:
                activate = lambda f=fault: self._fault_action("safety", f, True)
                clear = lambda f=fault: self._fault_action("safety", f, False)
            ttk.Button(row, text="Activate", width=8, command=activate).pack(side="left", padx=2)
            ttk.Button(row, text="Clear", width=7, command=clear).pack(side="left", padx=2)

    def _require_manual(self):
        if not self.simulator.manual_mode:
            messagebox.showinfo(
                "Switch to Manual Mode",
                "For safety of the test workflow, switch to Manual testing mode before using manual controls."
            )
            return False
        return True

    def _change_mode(self):
        manual = self.mode_var.get() == "MANUAL"
        with self.simulator.lock:
            self.simulator.set_manual_mode(manual)
        self.status_line.set(
            "Manual testing enabled." if manual
            else "Automatic simulation enabled: state and faults change randomly."
        )
        self._refresh()

    def _apply_state(self):
        if not self._require_manual():
            return
        try:
            with self.simulator.lock:
                self.simulator.set_operating_state(self.state_choice.get())
            self.status_line.set("Manual operating state applied.")
        except Exception as exc:
            messagebox.showerror("State update failed", str(exc))
        self._refresh()

    def _set_ac(self, enabled):
        if not self._require_manual():
            return
        with self.simulator.lock:
            self.simulator.set_ac_status(enabled)
        self._refresh()

    def _set_breaker(self, enabled):
        if not self._require_manual():
            return
        with self.simulator.lock:
            self.simulator.set_ac_breaker_status(enabled)
        self._refresh()

    def _set_ups(self, enabled):
        if not self._require_manual():
            return
        with self.simulator.lock:
            self.simulator.set_ups_status(enabled)
        self._refresh()

    def _fault_action(self, kind, fault, activate):
        if not self._require_manual():
            return
        with self.simulator.lock:
            if kind == "pbb":
                method = self.simulator.trigger_pbb_fault if activate else self.simulator.clear_pbb_fault
            else:
                method = self.simulator.trigger_safety_fault if activate else self.simulator.clear_safety_fault
            method(fault)
        self.status_line.set(("Activated: " if activate else "Cleared: ") + fault)
        self._refresh()

    def _refresh(self):
        with self.simulator.lock:
            data = self.simulator.get_simulation_data()
            registers = create_register_values(data)

        mode = "MANUAL MODE" if data["manual_mode"] else "AUTOMATIC MODE"
        self.mode_badge.config(
            text=mode,
            bg="#92400e" if data["manual_mode"] else "#166534"
        )
        self.mode_var.set("MANUAL" if data["manual_mode"] else "AUTOMATIC")

        self.state_value.config(text=data["pbb_state"])
        self.pbb_alarm_value.config(
            text="ACTIVE" if data["pbb_alarm"] else "NORMAL",
            fg=self.RED if data["pbb_alarm"] else self.GREEN
        )
        self.safety_alarm_value.config(
            text="ACTIVE" if data["safety_alarm"] else "NORMAL",
            fg=self.RED if data["safety_alarm"] else self.GREEN
        )
        self.power_value.config(text=f"{data['power_kw']:.2f} kW")

        self.parameter_vars["AC Breaker"].set("ON" if data["ac_breaker_status"] else "OFF")
        self.parameter_vars["24V DC UPS"].set("ON" if data["ups_status"] else "OFF")
        self.parameter_vars["AC Status"].set("ON" if data["ac_status"] else "OFF")
        self.parameter_vars["Energy (kWh)"].set(f"{data['energy_kwh']:.4f}")
        self.parameter_vars["Running Time (minutes)"].set(str(data["running_minutes"]))

        for fault, widget in self.pbb_fault_vars.items():
            active = data["pbb_faults"][fault]
            widget.config(
                text="ACTIVE" if active else "NORMAL",
                bg="#fee2e2" if active else "#dcfce7",
                fg=self.RED if active else self.GREEN
            )
        for fault, widget in self.safety_fault_vars.items():
            active = data["safety_faults"][fault]
            widget.config(
                text="ACTIVE" if active else "NORMAL",
                bg="#fee2e2" if active else "#dcfce7",
                fg=self.RED if active else self.GREEN
            )

        for item in self.register_tree.get_children():
            self.register_tree.delete(item)
        for address, value in registers.items():
            self.register_tree.insert(
                "", "end",
                values=(address, value, f"0x{value:04X}")
            )

        self.status_line.set(
            f"Simulator update #{data['update_count']}  |  "
            f"GUI refresh: 1 second  |  "
            f"Mode: {mode}  |  "
            f"Modbus values are generated from this same simulator instance."
        )
        self.root.after(1000, self._refresh)
