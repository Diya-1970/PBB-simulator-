
import time
from pymodbus.client import ModbusTcpClient

import pca_config as config


def main():
    client = ModbusTcpClient(
        host="127.0.0.1",
        port=config.SERVER_PORT,
        timeout=5
    )

    try:
        while not client.connected:
            if client.connect():
                print("Connected to PCA Modbus Server.")
                break

            print("Waiting for PCA server...")
            time.sleep(2)

        if not client.connected:
            print("Could not connect to PCA server.")
            return

        while True:
            print("\n========== PCA MODBUS DATA ==========")

            # FC01 - System Online
            coils = client.read_coils(
                address=config.SYSTEM_ONLINE_REGISTER,
                count=1,
                device_id=config.DEVICE_ID
            )

            if coils.isError():
                print("FC01 error:", coils)
            else:
                print("FC01 System Online:", coils.bits[0])

            # FC02 - Boolean discrete inputs
            discrete = client.read_discrete_inputs(
                address=config.PCA_MODE_REGISTER,
                count=2,
                device_id=config.DEVICE_ID
            )

            if discrete.isError():
                print("FC02 error:", discrete)
            else:
                print("FC02 Automatic Mode:", discrete.bits[0])
                print("FC02 Aircraft Selected:", discrete.bits[1])

            # FC04 - ICD and demo extension registers
            response = client.read_input_registers(
                address=config.INPUT_START_REGISTER,
                count=config.INPUT_REGISTER_COUNT,
                device_id=config.DEVICE_ID
            )

            if response.isError():
                print("FC04 error:", response)

            else:
                def value_at(address):
                    index = address - config.INPUT_START_REGISTER
                    return response.registers[index]

                energy_low = value_at(
                    config.CUMULATIVE_ENERGY_LOW_REGISTER
                )

                energy_high = value_at(
                    config.CUMULATIVE_ENERGY_HIGH_REGISTER
                )

                energy_raw = (energy_high << 16) | energy_low

                print("\n--- FC04 REGISTER VALUES ---")

                for address in [
                    1027, 1028, 1042, 1043, 1052,
                    1060, 1063, 1082, 1100, 1101
                ]:
                    print(
                        f"Register {address}: {value_at(address)}"
                    )

                print("\n--- DECODED DEMO VALUES ---")

                print(
                    "Discharge Temperature:",
                    value_at(config.DISCHARGE_TEMPERATURE_REGISTER)
                    / config.TEMPERATURE_DIVISOR,
                    "°C"
                )

                print(
                    "Discharge Pressure:",
                    value_at(config.DISCHARGE_PRESSURE_REGISTER)
                    / config.PRESSURE_DIVISOR
                )

                print(
                    "Instantaneous Power:",
                    value_at(config.INSTANTANEOUS_POWER_REGISTER)
                    / config.INSTANTANEOUS_POWER_DIVISOR,
                    "kW"
                )

                print(
                    "Fan Frequency:",
                    value_at(config.FAN_FREQUENCY_REGISTER)
                    / config.FAN_FREQUENCY_DIVISOR,
                    "Hz"
                )

                print(
                    "Cumulative Energy Raw:",
                    energy_raw
                )

                print(
                    "Cumulative Energy:",
                    energy_raw / config.ENERGY_DIVISOR,
                    "kWh"
                )

                print(
                    "Demo PCA Mode Code:",
                    value_at(config.DEMO_PCA_MODE_REGISTER)
                )

                print(
                    "Demo Aircraft Type Code:",
                    value_at(config.DEMO_AIRCRAFT_TYPE_REGISTER)
                )

            print("\nNext read in 2 seconds...")
            time.sleep(config.EBO_POLL_INTERVAL)

    except KeyboardInterrupt:
        print("\nPCA test client stopped.")

    finally:
        client.close()


if __name__ == "__main__":
    main()
