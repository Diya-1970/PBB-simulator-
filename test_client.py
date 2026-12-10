
import time
from pymodbus.client import ModbusTcpClient

HOST = "127.0.0.1"
PORT = 5020
DEVICE_ID = 1
POLL_INTERVAL = 2

def main():
    client = ModbusTcpClient(HOST, port=PORT, timeout=5)

    try:
        while True:
            if not client.connected:
                if not client.connect():
                    print("Unable to connect to Modbus server.")
                    time.sleep(POLL_INTERVAL)
                    continue

            response_1 = client.read_input_registers(
                address=2000, count=5, device_id=DEVICE_ID
            )

            response_2 = client.read_input_registers(
                address=2100, count=1, device_id=DEVICE_ID
            )

            if response_1.isError() or response_2.isError():
                print("Register reading failed.")
                time.sleep(POLL_INTERVAL)
                continue

            values = response_1.registers
            ac_status = response_2.registers[0]

            print("\n========== PBB DATA ==========")
            print(f"42001 Status Word : {values[0]}")
            print(f"42002 Energy Low  : {values[1]}")
            print(f"42003 Energy High : {values[2]}")
            print(f"42004 Running Low : {values[3]}")
            print(f"42005 Running High: {values[4]}")
            print(f"42101 AC Status   : {ac_status}")

            print("\n--- AC Status Interpretation ---")
            print("AC ON" if ac_status & 1 else "AC OFF")

            print("==============================")

            time.sleep(POLL_INTERVAL)

    except KeyboardInterrupt:
        print("\nClient stopped.")

    finally:
        client.close()


if __name__ == "__main__":
    main()
