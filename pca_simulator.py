
import random
import time
import threading

import pca_config as config


class PCASimulator:

    def __init__(self):
        self.lock = threading.RLock()

        # General system status
        self.system_online = True
        self.system_failure = False
        self.interface_communication_failure = False
        self.signal_processor_failure = False

        # Operating status
        self.pca_status = "ON"
        self.pca_mode = "AUTOMATIC"

        # Aircraft information
        self.aircraft_type = "A320"

        # PCA measurements
        self.discharge_temperature = 7.0
        self.discharge_pressure = 2.5
        self.instantaneous_power_kw = 8.0
        self.fan_frequency = 35.0

        # Energy
        self.energy_kwh = 0.0

        # Fault state
        self.faults = {
            "SYSTEM_FAILURE": False,
            "INTERFACE_COMM_FAILURE": False,
            "SIGNAL_PROCESSOR_FAILURE": False
        }

        self.last_update_time = time.monotonic()
        self.update_count = 0

    # --------------------------------------
    # OPERATING CONTROLS
    # --------------------------------------

    def set_status(self, status):
        with self.lock:
            if status not in ("ON", "OFF"):
                raise ValueError("Status must be ON or OFF")

            self.pca_status = status

    def set_mode(self, mode):
        with self.lock:
            if mode not in ("AUTOMATIC", "MANUAL"):
                raise ValueError("Mode must be AUTOMATIC or MANUAL")

            self.pca_mode = mode

    def set_aircraft_type(self, aircraft):
        with self.lock:
            if aircraft not in config.AIRCRAFT_TYPES:
                raise ValueError("Unsupported aircraft type")

            self.aircraft_type = aircraft

    def set_system_online(self, value):
        with self.lock:
            self.system_online = bool(value)

    # --------------------------------------
    # FAULT CONTROLS
    # --------------------------------------

    def set_fault(self, fault_name, active):
        with self.lock:
            if fault_name not in self.faults:
                raise ValueError("Unknown fault")

            self.faults[fault_name] = bool(active)

            if fault_name == "SYSTEM_FAILURE":
                self.system_failure = bool(active)

            elif fault_name == "INTERFACE_COMM_FAILURE":
                self.interface_communication_failure = bool(active)

            elif fault_name == "SIGNAL_PROCESSOR_FAILURE":
                self.signal_processor_failure = bool(active)

    def clear_all_faults(self):
        with self.lock:
            for fault in self.faults:
                self.faults[fault] = False

            self.system_failure = False
            self.interface_communication_failure = False
            self.signal_processor_failure = False

    def _update_random_faults(self):
        active_faults = [
            name for name, active in self.faults.items() if active
        ]

        if active_faults:
            if random.random() < config.FAULT_CLEAR_PROBABILITY:
                fault = random.choice(active_faults)
                self.set_fault(fault, False)
        elif random.random() < config.FAULT_PROBABILITY:
            fault = random.choice(list(self.faults))
            self.set_fault(fault, True)

    # --------------------------------------
    # SIMULATION UPDATE
    # --------------------------------------

    def update(self):
        with self.lock:
            now = time.monotonic()
            elapsed_seconds = max(0.0, now - self.last_update_time)
            self.last_update_time = now

            self._update_random_faults()

            if self.pca_status == "ON" and self.system_online:

                self.discharge_temperature = round(
                    random.uniform(
                        config.MIN_DISCHARGE_TEMPERATURE,
                        config.MAX_DISCHARGE_TEMPERATURE
                    ), 2
                )

                self.discharge_pressure = round(
                    random.uniform(
                        config.MIN_DISCHARGE_PRESSURE,
                        config.MAX_DISCHARGE_PRESSURE
                    ), 2
                )

                self.instantaneous_power_kw = round(
                    random.uniform(
                        config.MIN_POWER_KW,
                        config.MAX_POWER_KW
                    ), 2
                )

                self.fan_frequency = round(
                    random.uniform(
                        config.MIN_FAN_FREQUENCY,
                        config.MAX_FAN_FREQUENCY
                    ), 2
                )

                # Energy (kWh) = Power (kW) x Time (hours)
                self.energy_kwh += (
                    self.instantaneous_power_kw
                    * elapsed_seconds / 3600
                )

            else:
                self.instantaneous_power_kw = 0.0
                self.fan_frequency = 0.0

            self.update_count += 1

    # --------------------------------------
    # STATUS AND FAULT WORDS
    # --------------------------------------

    def create_status_word(self):
        status = 0

        if self.system_failure:
            status |= (1 << config.STATUS_BITS["SYSTEM_FAILURE"])

        if self.interface_communication_failure:
            status |= (
                1 << config.STATUS_BITS["INTERFACE_COMM_FAILURE"]
            )

        if self.signal_processor_failure:
            status |= (
                1 << config.STATUS_BITS["SIGNAL_PROCESSOR_FAILURE"]
            )

        if self.pca_status == "ON":
            status |= (1 << config.STATUS_BITS["PCA_ON"])

        if self.pca_mode == "AUTOMATIC":
            status |= (1 << config.STATUS_BITS["PCA_AUTOMATIC"])

        elif self.pca_mode == "MANUAL":
            status |= (1 << config.STATUS_BITS["PCA_MANUAL"])

        return status

    def create_fault_warning_word(self):
        word = 0

        for fault_name, bit in config.FAULT_BITS.items():
            if self.faults[fault_name]:
                word |= (1 << bit)

        return word

    # --------------------------------------
    # DATA FOR GUI AND MODBUS
    # --------------------------------------

    def get_simulation_data(self):
        with self.lock:
            return {
                "pca_id": config.PCA_ID,
                "system_online": self.system_online,
                "system_failure": self.system_failure,
                "interface_communication_failure":
                    self.interface_communication_failure,
                "signal_processor_failure":
                    self.signal_processor_failure,
                "pca_status": self.pca_status,
                "pca_mode": self.pca_mode,
                "aircraft_type": self.aircraft_type,
                "discharge_temperature":
                    self.discharge_temperature,
                "discharge_pressure":
                    self.discharge_pressure,
                "energy_kwh": round(self.energy_kwh, 4),
                "instantaneous_power_kw":
                    self.instantaneous_power_kw,
                "fan_frequency": self.fan_frequency,
                "fault_warning_word": self.create_fault_warning_word(),
                "status_word": self.create_status_word(),
                "update_count": self.update_count,
                "faults": dict(self.faults)
            }
