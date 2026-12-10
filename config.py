
# ==========================================
# PBB SIMULATOR CONFIGURATION
# ==========================================

PBB_ID = "PBB-01"

# Modbus TCP Server
SERVER_HOST = "0.0.0.0"
SERVER_PORT = 5020

# Timing
EBO_POLL_INTERVAL = 2
SIMULATION_INTERVAL = 5

# Random PBB operating states
PBB_STATES = ["OFF", "ON", "AUTO"]
STATE_WEIGHTS = [30, 40, 30]

# How long a selected state remains active
STATE_MIN_DURATION = 15
STATE_MAX_DURATION = 30

# Simulated power range (illustrative only)
MIN_POWER_KW = 3.0
MAX_POWER_KW = 5.0

# Random common alarm probabilities per simulation update
PBB_ALARM_PROBABILITY = 0.02
SAFETY_ALARM_PROBABILITY = 0.05

# Probability of clearing an active alarm per update
ALARM_CLEAR_PROBABILITY = 0.20

# Temporary energy scaling; confirm with TKAS
ENERGY_REGISTER_SCALE = 1000

# ICD register mapping
STATUS_REGISTER = 42001

ENERGY_LOW_REGISTER = 42002
ENERGY_HIGH_REGISTER = 42003

RUNNING_LOW_REGISTER = 42004
RUNNING_HIGH_REGISTER = 42005

AC_STATUS_REGISTER = 42101
