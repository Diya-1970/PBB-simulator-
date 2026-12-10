
# ==========================================
# PBB SIMULATOR - REGISTER MAPPING
# ==========================================

import config


def create_status_word(pbb_state, pbb_alarm, safety_alarm,
                       ac_breaker_status, ups_status):

    status = 0

    # Bit 0: PBB OFF
    if pbb_state == "OFF":
        status |= (1 << 0)

    # Bit 1: PBB ON
    elif pbb_state == "ON":
        status |= (1 << 1)

    # Bit 2: PBB AUTO
    elif pbb_state == "AUTO":
        status |= (1 << 2)

    # Bit 3: PBB ALARM
    if pbb_alarm:
        status |= (1 << 3)

    # Bit 4: PBB SAFETY ALARM
    if safety_alarm:
        status |= (1 << 4)

    # Bit 5: AC Breaker Status
    if ac_breaker_status:
        status |= (1 << 5)

    # Bit 6: 24VDC UPS Status
    if ups_status:
        status |= (1 << 6)

    return status


def split_32bit_value(value):

    low_word = value & 0xFFFF
    high_word = (value >> 16) & 0xFFFF

    return low_word, high_word


def create_register_values(simulation_data):

    status_word = create_status_word(
        simulation_data["pbb_state"],
        simulation_data["pbb_alarm"],
        simulation_data["safety_alarm"],
        simulation_data["ac_breaker_status"],
        simulation_data["ups_status"]
    )

    energy_low, energy_high = split_32bit_value(
        simulation_data["energy_raw"]
    )

    running_low, running_high = split_32bit_value(
        simulation_data["running_minutes"]
    )

    registers = {
        config.STATUS_REGISTER: status_word,
        config.ENERGY_LOW_REGISTER: energy_low,
        config.ENERGY_HIGH_REGISTER: energy_high,
        config.RUNNING_LOW_REGISTER: running_low,
        config.RUNNING_HIGH_REGISTER: running_high,
        config.AC_STATUS_REGISTER: int(
            simulation_data["ac_status"]
        )
    }

    return registers
