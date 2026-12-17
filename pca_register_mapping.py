
import pca_config as config


def encode_unsigned_16(value):
    value = int(value)

    if not 0 <= value <= 65535:
        raise ValueError("Value outside UINT16 range")

    return value


def split_32bit_value(value):
    value = int(value)

    if not 0 <= value <= 0xFFFFFFFF:
        raise ValueError("Value outside UINT32 range")

    low_word = value & 0xFFFF
    high_word = (value >> 16) & 0xFFFF

    return low_word, high_word


def create_fc01_values(data):
    # FC01: Read Coils
    return {
        config.SYSTEM_ONLINE_REGISTER:
            bool(data["system_online"])
    }


def create_fc02_values(data):
    # FC02 can return Boolean values only.
    # These two points are demo interpretations.
    return {
        config.PCA_MODE_REGISTER:
            data["pca_mode"] == "AUTOMATIC",

        config.AIRCRAFT_TYPE_REGISTER:
            bool(data["aircraft_type"])
    }


def create_fc04_values(data):
    # Status word uses documented demo bit assumptions.
    status_word = data["status_word"]

    temperature_raw = round(
        data["discharge_temperature"]
        * config.TEMPERATURE_DIVISOR
    )

    pressure_raw = round(
        data["discharge_pressure"]
        * config.PRESSURE_DIVISOR
    )

    energy_raw = round(
        data["energy_kwh"] * config.ENERGY_DIVISOR
    )

    power_raw = round(
        data["instantaneous_power_kw"]
        * config.INSTANTANEOUS_POWER_DIVISOR
    )

    fan_raw = round(
        data["fan_frequency"]
        * config.FAN_FREQUENCY_DIVISOR
    )

    energy_low, energy_high = split_32bit_value(energy_raw)

    mode_code = config.PCA_MODE_CODES[data["pca_mode"]]
    aircraft_code = config.AIRCRAFT_TYPES[data["aircraft_type"]]

    return {
        config.SYSTEM_STATUS_REGISTER:
            encode_unsigned_16(status_word),

        config.FAULT_WARNING_REGISTER:
            encode_unsigned_16(data["fault_warning_word"]),

        config.DISCHARGE_PRESSURE_REGISTER:
            encode_unsigned_16(pressure_raw),

        config.DISCHARGE_TEMPERATURE_REGISTER:
            encode_unsigned_16(temperature_raw),

        config.CUMULATIVE_ENERGY_LOW_REGISTER:
            energy_low,

        config.CUMULATIVE_ENERGY_HIGH_REGISTER:
            energy_high,

        config.INSTANTANEOUS_POWER_REGISTER:
            encode_unsigned_16(power_raw),

        config.FAN_FREQUENCY_REGISTER:
            encode_unsigned_16(fan_raw),

        # Demo extensions: numeric values through FC04
        config.DEMO_PCA_MODE_REGISTER:
            encode_unsigned_16(mode_code),

        config.DEMO_AIRCRAFT_TYPE_REGISTER:
            encode_unsigned_16(aircraft_code)
    }
