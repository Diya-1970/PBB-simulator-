
# ==========================================
# PCA SIMULATOR CONFIGURATION
# ==========================================

PCA_ID = "PCA-01"

# Modbus TCP Server
SERVER_HOST = "0.0.0.0"
SERVER_PORT = 5021
DEVICE_ID = 1

# Simulation timing
SIMULATION_INTERVAL = 5
EBO_POLL_INTERVAL = 2

# Function Codes
FC_READ_COILS = 1
FC_READ_DISCRETE_INPUTS = 2
FC_READ_INPUT_REGISTERS = 4

# ==========================================
# ICD REGISTER ADDRESSES
# ==========================================

# FC01 - Read Coils
SYSTEM_ONLINE_REGISTER = 262

# FC02 - Read Discrete Inputs
PCA_MODE_REGISTER = 532
AIRCRAFT_TYPE_REGISTER = 533

# FC04 - Read Input Registers
SYSTEM_STATUS_REGISTER = 1027
FAULT_WARNING_REGISTER = 1028

DISCHARGE_PRESSURE_REGISTER = 1060
DISCHARGE_TEMPERATURE_REGISTER = 1063

CUMULATIVE_ENERGY_LOW_REGISTER = 1042
CUMULATIVE_ENERGY_HIGH_REGISTER = 1043

INSTANTANEOUS_POWER_REGISTER = 1052
FAN_FREQUENCY_REGISTER = 1082

# ==========================================
# DEMO EXTENSION REGISTERS
# ==========================================
# These are NOT claimed as ICD registers.
# They expose numeric mode/type values through FC04
# because FC02 can only return Boolean values.

DEMO_PCA_MODE_REGISTER = 1100
DEMO_AIRCRAFT_TYPE_REGISTER = 1101

# FC04 range: 1027 through 1101
INPUT_START_REGISTER = SYSTEM_STATUS_REGISTER
INPUT_END_REGISTER = DEMO_AIRCRAFT_TYPE_REGISTER
INPUT_REGISTER_COUNT = INPUT_END_REGISTER - INPUT_START_REGISTER + 1

# ==========================================
# SCALING FACTORS FROM THE PROVIDED REFERENCE
# ==========================================

TEMPERATURE_DIVISOR = 9.75
PRESSURE_DIVISOR = 0.162
ENERGY_DIVISOR = 10.0
INSTANTANEOUS_POWER_DIVISOR = 22.915
FAN_FREQUENCY_DIVISOR = 17.5

# ==========================================
# SIMULATION RANGES
# ==========================================

MIN_DISCHARGE_TEMPERATURE = 4.0
MAX_DISCHARGE_TEMPERATURE = 12.0

MIN_DISCHARGE_PRESSURE = 1.0
MAX_DISCHARGE_PRESSURE = 5.0

MIN_POWER_KW = 5.0
MAX_POWER_KW = 15.0

MIN_FAN_FREQUENCY = 20.0
MAX_FAN_FREQUENCY = 50.0

# Probability per simulation update
FAULT_PROBABILITY = 0.03
FAULT_CLEAR_PROBABILITY = 0.20

# Demo aircraft type codes.
# These are illustrative numeric selections.
AIRCRAFT_TYPES = {
    "A320": 1,
    "A321": 2,
    "A330": 3,
    "A350": 4,
    "B737": 5,
    "B777": 6,
    "B787": 7
}

# Demo mode codes for FC04 extension register.
PCA_MODE_CODES = {
    "OFF": 0,
    "MANUAL": 1,
    "AUTOMATIC": 2
}

# Demo status word bit assignments.
# These are simulation assumptions, not verified supplier bit definitions.
STATUS_BITS = {
    "SYSTEM_FAILURE": 0,
    "INTERFACE_COMM_FAILURE": 1,
    "SIGNAL_PROCESSOR_FAILURE": 2,
    "PCA_ON": 3,
    "PCA_AUTOMATIC": 4,
    "PCA_MANUAL": 5
}

# Demo fault warning word bit assignments.
FAULT_BITS = {
    "SYSTEM_FAILURE": 0,
    "INTERFACE_COMM_FAILURE": 1,
    "SIGNAL_PROCESSOR_FAILURE": 2
}
