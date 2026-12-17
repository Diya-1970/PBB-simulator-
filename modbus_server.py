import asyncio
 
from pymodbus.server import StartAsyncTcpServer
from pymodbus.simulator import SimData, SimDevice, DataType
 
import config
from simulator import PBBSimulator
from register_mapping import create_register_values
 
# Provisional ICD-reference to zero-based Modbus address conversion.
# Confirm this convention with TKAS/EBO before site integration.
ICD_REFERENCE_BASE = 40001
 
 
def convert_address(icd_address):
    return icd_address - ICD_REFERENCE_BASE
 
 
INPUT_START = convert_address(config.STATUS_REGISTER)
INPUT_END = convert_address(config.AC_STATUS_REGISTER)
INPUT_COUNT = INPUT_END - INPUT_START + 1
 
 
class PBBModbusServer:
    def __init__(self, simulator=None):
        # The GUI and Modbus server must use this exact same simulator object.
        self.simulator = simulator if simulator is not None else PBBSimulator()
 
        initial_values = [0] * INPUT_COUNT
        coils = [SimData(address=0, values=False, datatype=DataType.BITS, readonly=True)]
        discrete_inputs = [SimData(address=0, values=False, datatype=DataType.BITS, readonly=True)]
        holding_registers = [SimData(address=0, values=0, datatype=DataType.UINT16, readonly=True)]
        input_registers = [
            SimData(
                address=INPUT_START,
                count=INPUT_COUNT,
                values=initial_values,
                datatype=DataType.UINT16,
                readonly=True,
            )
        ]
        self.device = SimDevice(
            id=1,
            simdata=(coils, discrete_inputs, holding_registers, input_registers),
            action=self.update_registers,
        )
 
    async def update_registers(
        self, function_code, start_address, address, count,
        current_registers, set_values
    ):
        if function_code != 4:
            return None
 
        with self.simulator.lock:
            data = self.simulator.get_simulation_data()
            values = create_register_values(data)
 
        for icd_address, value in values.items():
            protocol_address = convert_address(icd_address)
            index = protocol_address - start_address
            if 0 <= index < len(current_registers):
                current_registers[index] = int(value) & 0xFFFF
        return None
 
    async def run(self):
        print("\nStarting PBB Modbus TCP Server...")
        print("PBB ID:", config.PBB_ID)
        print("Host:", config.SERVER_HOST)
        print("Port:", config.SERVER_PORT)
        print("Function Code: 04 - Read Input Registers")
        print("EBO polling interval:", config.EBO_POLL_INTERVAL, "seconds")
        await StartAsyncTcpServer(
            context=self.device,
            address=(config.SERVER_HOST, config.SERVER_PORT),
        )
 
 
async def simulation_loop(simulator):
    while True:
        with simulator.lock:
            simulator.update_counters()
            simulator.update_state()
            simulator.update_alarms()
            simulator.update_power()
            simulator.update_count += 1
            data = simulator.get_simulation_data()
 
        print(
            f"PBB: {config.PBB_ID} | "
            f"Mode: {'MANUAL' if data['manual_mode'] else 'AUTOMATIC'} | "
            f"State: {data['pbb_state']} | "
            f"PBB Alarm: {data['pbb_alarm']} | "
            f"Safety Alarm: {data['safety_alarm']} | "
            f"Power: {data['power_kw']:.2f} kW | "
            f"Energy: {data['energy_kwh']:.4f} kWh | "
            f"Running: {data['running_seconds']:.1f} sec"
        )
        await asyncio.sleep(config.SIMULATION_INTERVAL)
 
 
async def run_backend(server):
    await asyncio.gather(
        server.run(),
        simulation_loop(server.simulator),
    )
 