import random
import time
import threading
import config


class PBBSimulator:
    """One shared PBB simulation model for GUI monitoring and Modbus data."""

    PBB_FAULTS = [
        "Cabin Access Door Fault",
        "Vertical Drive Fault",
        "Horizontal Drive Fault",
        "Auto-Leveler Fault",
        "Main Power Supply Fault",
        "Air Conditioning Fault",
        "PBB PLC / Control Console Fault",
    ]

    SAFETY_FAULTS = [
        "Emergency Stop Activated",
        "Operational Limit Switch Trip",
    ]

    def __init__(self, manual_mode=False):
        # Automatic/random mode is the default, preserving the old behaviour.
        self.manual_mode = bool(manual_mode)
        self.lock = threading.RLock()

        self.pbb_state = random.choices(
            config.PBB_STATES, weights=config.STATE_WEIGHTS, k=1
        )[0]
        self.state_duration = random.uniform(
            config.STATE_MIN_DURATION, config.STATE_MAX_DURATION
        )
        self.last_state_change_time = time.monotonic()

        self.pbb_faults = {fault: False for fault in self.PBB_FAULTS}
        self.safety_faults = {fault: False for fault in self.SAFETY_FAULTS}

        self.ac_breaker_status = True
        self.ups_status = True
        self.ac_status = False

        self.energy_kwh = 0.0
        self.running_seconds = 0.0
        self.power_kw = 0.0
        self.last_update_time = time.monotonic()
        self.last_power_change_time = time.monotonic()
        self.update_count = 0

    @property
    def pbb_alarm(self):
        return any(self.pbb_faults.values())

    @property
    def safety_alarm(self):
        return any(self.safety_faults.values())

    def set_manual_mode(self, enabled):
        with self.lock:
            self.update_counters()
            self.manual_mode = bool(enabled)
            # Reset state timer so AUTO mode resumes with a fresh duration.
            self.last_state_change_time = time.monotonic()
            self.state_duration = random.uniform(
                config.STATE_MIN_DURATION, config.STATE_MAX_DURATION
            )
            print("Simulation mode:", "MANUAL" if self.manual_mode else "AUTOMATIC")

    def set_operating_state(self, state):
        state = str(state).upper().strip()
        if state not in ("OFF", "ON", "AUTO"):
            raise ValueError("State must be OFF, ON, or AUTO.")
        with self.lock:
            self.update_counters()
            previous = self.pbb_state
            self.pbb_state = state
            self.last_state_change_time = time.monotonic()
            self.update_power()
            print(f"GUI state change: {previous} -> {state}")

    def set_ac_status(self, enabled):
        with self.lock:
            self.ac_status = bool(enabled)

    def set_ac_breaker_status(self, enabled):
        with self.lock:
            self.ac_breaker_status = bool(enabled)

    def set_ups_status(self, enabled):
        with self.lock:
            self.ups_status = bool(enabled)

    def trigger_pbb_fault(self, fault_name):
        with self.lock:
            if fault_name not in self.pbb_faults:
                raise ValueError("Unknown PBB fault: " + fault_name)
            self.pbb_faults[fault_name] = True

    def clear_pbb_fault(self, fault_name):
        with self.lock:
            if fault_name not in self.pbb_faults:
                raise ValueError("Unknown PBB fault: " + fault_name)
            self.pbb_faults[fault_name] = False

    def trigger_safety_fault(self, fault_name):
        with self.lock:
            if fault_name not in self.safety_faults:
                raise ValueError("Unknown safety fault: " + fault_name)
            self.safety_faults[fault_name] = True

    def clear_safety_fault(self, fault_name):
        with self.lock:
            if fault_name not in self.safety_faults:
                raise ValueError("Unknown safety fault: " + fault_name)
            self.safety_faults[fault_name] = False

    def update_counters(self):
        current_time = time.monotonic()
        elapsed = max(0.0, current_time - self.last_update_time)
        if self.pbb_state in ("ON", "AUTO"):
            self.running_seconds += elapsed
            self.energy_kwh += self.power_kw * elapsed / 3600.0
        self.last_update_time = current_time

    def update_state(self):
        # Random state changes are paused only while GUI Manual Mode is selected.
        if self.manual_mode:
            return
        current_time = time.monotonic()
        if current_time - self.last_state_change_time >= self.state_duration:
            previous = self.pbb_state
            self.pbb_state = random.choices(
                config.PBB_STATES, weights=config.STATE_WEIGHTS, k=1
            )[0]
            self.last_state_change_time = current_time
            self.state_duration = random.uniform(
                config.STATE_MIN_DURATION, config.STATE_MAX_DURATION
            )
            print(f"STATE CHANGE: {previous} -> {self.pbb_state}")

    def update_alarms(self):
        # Keep the existing fault-generation/clearing logic intact.
        if self.manual_mode:
            return

        for fault, active in self.pbb_faults.items():
            if active and random.random() < config.ALARM_CLEAR_PROBABILITY:
                self.pbb_faults[fault] = False
                print("PBB FAULT CLEARED:", fault)

        if not self.pbb_alarm and random.random() < config.PBB_ALARM_PROBABILITY:
            inactive = [f for f, active in self.pbb_faults.items() if not active]
            if inactive:
                selected = random.choice(inactive)
                self.pbb_faults[selected] = True
                print("PBB FAULT ACTIVATED:", selected)

        for fault, active in self.safety_faults.items():
            if active and random.random() < config.ALARM_CLEAR_PROBABILITY:
                self.safety_faults[fault] = False
                print("SAFETY FAULT CLEARED:", fault)

        if not self.safety_alarm and random.random() < config.SAFETY_ALARM_PROBABILITY:
            inactive = [f for f, active in self.safety_faults.items() if not active]
            if inactive:
                selected = random.choice(inactive)
                self.safety_faults[selected] = True
                print("SAFETY FAULT ACTIVATED:", selected)

    def update_power(self):
        current_time = time.monotonic()
        if self.pbb_state in ("ON", "AUTO"):
            if self.power_kw == 0.0 or current_time - self.last_power_change_time >= 10:
                self.power_kw = random.uniform(
                    config.MIN_POWER_KW, config.MAX_POWER_KW
                )
                self.last_power_change_time = current_time
        else:
            self.power_kw = 0.0

    def get_simulation_data(self):
        with self.lock:
            running_minutes = int(self.running_seconds // 60)
            energy_raw = int(round(
                self.energy_kwh * config.ENERGY_REGISTER_SCALE
            ))
            return {
                "pbb_state": self.pbb_state,
                "pbb_alarm": self.pbb_alarm,
                "safety_alarm": self.safety_alarm,
                "pbb_faults": self.pbb_faults.copy(),
                "safety_faults": self.safety_faults.copy(),
                "ac_breaker_status": self.ac_breaker_status,
                "ups_status": self.ups_status,
                "ac_status": self.ac_status,
                "energy_raw": energy_raw,
                "running_seconds": self.running_seconds,
                "running_minutes": running_minutes,
                "manual_mode": self.manual_mode,
                "power_kw": self.power_kw,
                "energy_kwh": self.energy_kwh,
                "update_count": self.update_count,
            }

    def run_simulation_step(self):
        with self.lock:
            self.update_counters()
            self.update_state()
            self.update_alarms()
            self.update_power()
            self.update_count += 1
            return self.get_simulation_data()
