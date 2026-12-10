
# ==========================================
# PBB SIMULATOR - SIMULATION LOGIC
# ==========================================

import random
import time

import config


class PBBSimulator:

    def __init__(self):

        # Initial PBB operating state
        self.pbb_state = "OFF"

        # Seven individual PBB fault conditions
        self.pbb_faults = {
            "cabin_access_door_fault": False,
            "vertical_drive_fault": False,
            "horizontal_drive_fault": False,
            "auto_leveler_fault": False,
            "main_power_supply_fault": False,
            "air_conditioning_fault": False,
            "plc_control_console_fault": False
        }

        # Two individual safety fault conditions
        self.safety_faults = {
            "emergency_stop": False,
            "operational_limit_switch": False
        }

        # Electrical status
        self.ac_breaker_status = True
        self.ups_status = True
        self.ac_status = False

        # Energy and running-time counters
        self.energy_kwh = 0.0
        self.running_seconds = 0.0

        # Simulated power consumption
        self.power_kw = 0.0

        # Time tracking
        self.last_update_time = time.monotonic()
        self.last_power_change_time = time.monotonic()

        # Simulation update counter
        self.update_count = 0

    def update_faults(self):

        # Individual fault probabilities are provisional.
        # They are derived from the configured common alarm probabilities.

        pbb_fault_probability = (
            config.PBB_ALARM_PROBABILITY / len(self.pbb_faults)
        )

        safety_fault_probability = (
            config.SAFETY_ALARM_PROBABILITY / len(self.safety_faults)
        )

        # Generate or clear individual PBB faults
        for fault in self.pbb_faults:

            if not self.pbb_faults[fault]:
                if random.random() < pbb_fault_probability:
                    self.pbb_faults[fault] = True

            else:
                if random.random() < 0.20:
                    self.pbb_faults[fault] = False

        # Generate or clear individual safety faults
        for fault in self.safety_faults:

            if not self.safety_faults[fault]:
                if random.random() < safety_fault_probability:
                    self.safety_faults[fault] = True

            else:
                if random.random() < 0.20:
                    self.safety_faults[fault] = False

    def update_state(self):

        # Randomly select an operating state.
        # These weights are illustrative configuration values.

        self.pbb_state = random.choices(
            config.PBB_STATES,
            weights=config.STATE_WEIGHTS,
            k=1
        )[0]

    def update_power(self):

        current_time = time.monotonic()

        if self.pbb_state in ("ON", "AUTO"):

            # Change simulated power periodically,
            # instead of changing it on every update.

            if current_time - self.last_power_change_time >= 10:

                self.power_kw = random.uniform(
                    config.MIN_POWER_KW,
                    config.MAX_POWER_KW
                )

                self.last_power_change_time = current_time

        else:
            self.power_kw = 0.0

    def update_counters(self):

        current_time = time.monotonic()

        elapsed_seconds = current_time - self.last_update_time

        # Running time increases only in ON or AUTO state.
        if self.pbb_state in ("ON", "AUTO"):

            self.running_seconds += elapsed_seconds

            # Energy calculation:
            # Energy (kWh) = Power (kW) x Time (hours)

            self.energy_kwh += (
                self.power_kw * elapsed_seconds / 3600
            )

        self.last_update_time = current_time

    def get_simulation_data(self):

        # Combine individual PBB faults into one common alarm.
        pbb_alarm = any(self.pbb_faults.values())

        # Combine individual safety faults into one common alarm.
        safety_alarm = any(self.safety_faults.values())

        running_minutes = int(self.running_seconds // 60)

        # Convert energy into a provisional integer representation.
        # Actual ICD scaling/precision must be confirmed with TKAS.
        energy_raw = int(self.energy_kwh)

        return {
            "pbb_state": self.pbb_state,
            "pbb_alarm": pbb_alarm,
            "safety_alarm": safety_alarm,
            "ac_breaker_status": self.ac_breaker_status,
            "ups_status": self.ups_status,
            "ac_status": self.ac_status,
            "energy_raw": energy_raw,
            "running_minutes": running_minutes
        }

    def run_simulation_step(self):

        self.update_counters()
        self.update_faults()
        self.update_state()
        self.update_power()

        self.update_count += 1

        data = self.get_simulation_data()

        print("\n========== PBB SIMULATOR ==========")
        print("PBB ID:", config.PBB_ID)
        print("Operating State:", data["pbb_state"])
        print("PBB Alarm:", data["pbb_alarm"])
        print("Safety Alarm:", data["safety_alarm"])

        print("Individual PBB Faults:")
        for fault, status in self.pbb_faults.items():
            print(f"  {fault}: {status}")

        print("Individual Safety Faults:")
        for fault, status in self.safety_faults.items():
            print(f"  {fault}: {status}")

        print("AC Breaker Status:", self.ac_breaker_status)
        print("24VDC UPS Status:", self.ups_status)
        print("AC Status:", self.ac_status)

        print("Power Consumption (kW):", round(self.power_kw, 3))
        print("Energy (kWh):", round(self.energy_kwh, 4))
        print("Running Minutes:", data["running_minutes"])

        print("===================================")

        return data
