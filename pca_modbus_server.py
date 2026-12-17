
import asyncio

from pymodbus.server import StartAsyncTcpServer
from pymodbus.simulator import SimData, SimDevice, DataType

import pca_config as config
from pca_register_mapping import (
    create_fc01_values,
    create_fc02_values,
    create_fc04_values
)


class PCAModbusServer:

    def __init__(self, simulator):
        self.simulator = simulator

        # FC01: One coil at address 262
        coils = [
            SimData(
                address=config.SYSTEM_ONLINE_REGISTER,
                count=1,
                values=[False],
                datatype=DataType.BITS,
                readonly=True
            )
        ]

        # FC02: Two discrete inputs at 532 and 533
        discrete_inputs = [
            SimData(
                address=config.PCA_MODE_REGISTER,
                count=2,
                values=[False, False],
                datatype=DataType.BITS,
                readonly=True
            )
        ]

        # FC03 is not used by this PCA demo.
        holding_registers = [
            SimData(
                address=0,
                values=0,
                datatype=DataType.UINT16,
                readonly=True
            )
        ]

        # FC04: Address range 1027 to 1101
        input_registers = [
            SimData(
                address=config.INPUT_START_REGISTER,
                count=config.INPUT_REGISTER_COUNT,
                values=[0] * config.INPUT_REGISTER_COUNT,
                datatype=DataType.UINT16,
                readonly=True
            )
        ]

        self.device = SimDevice(
            id=config.DEVICE_ID,
            simdata=(
                coils,
                discrete_inputs,
                holding_registers,
                input_registers
            ),
            action=self.update_registers
        )

    async def update_registers(
        self,
        function_code,
        start_address,
        address,
        count,
        current_registers,
        set_values
    ):
        # Get one consistent snapshot of simulator data.
        with self.simulator.lock:
            data = self.simulator.get_simulation_data()

        if function_code == config.FC_READ_COILS:
            values = create_fc01_values(data)

        elif function_code == config.FC_READ_DISCRETE_INPUTS:
            values = create_fc02_values(data)

        elif function_code == config.FC_READ_INPUT_REGISTERS:
            values = create_fc04_values(data)

        else:
            return None

        for register_address, value in values.items():
            index = register_address - start_address

            if 0 <= index < len(current_registers):
                current_registers[index] = value

        return None

    async def run(self):
        print("\n===================================")
        print("       PCA MODBUS TCP SERVER")
        print("===================================")
        print("PCA ID:", config.PCA_ID)
        print("Host:", config.SERVER_HOST)
        print("Port:", config.SERVER_PORT)
        print("Device ID:", config.DEVICE_ID)
        print("Supported Function Codes: 01, 02, 04")
        print("Simulation interval:", config.SIMULATION_INTERVAL)
        print("===================================\n")

        await StartAsyncTcpServer(
            context=self.device,
            address=(config.SERVER_HOST, config.SERVER_PORT)
        )


async def simulation_loop(simulator):
    while True:
        simulator.update()

        data = simulator.get_simulation_data()

        print(
            f"{data['pca_id']} | "
            f"Status: {data['pca_status']} | "
            f"Mode: {data['pca_mode']} | "
            f"Temperature: {data['discharge_temperature']:.2f} | "
            f"Pressure: {data['discharge_pressure']:.2f} | "
            f"Power: {data['instantaneous_power_kw']:.2f} kW | "
            f"Energy: {data['energy_kwh']:.4f} kWh | "
            f"Fan: {data['fan_frequency']:.2f} Hz"
        )

        await asyncio.sleep(config.SIMULATION_INTERVAL)


async def run_backend(server):
    await asyncio.gather(
        server.run(),
        simulation_loop(server.simulator)
    )
