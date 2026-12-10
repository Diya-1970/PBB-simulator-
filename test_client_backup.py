
import time
from pymodbus.client import ModbusTcpClient

# Server configuration
HOST = "127.0.0.1"
PORT = 5020
DEVICE_ID = 1

# Create Modbus TCP Client
client = ModbusTcpClient(HOST, port=PORT)

try:
    # Connect to Python Modbus Server
    if client.connect():

        print("Connected to PBB Modbus Server")

        while True:

            # Send FC04 request
            result = client.read_input_registers(
                address=2000,
                count=5,
                device_id=DEVICE_ID
            )

            if not result.isError():

                registers = result.registers
                status = registers[0]

                print("\n========== PBB DATA ==========")

                print("Status Word:", status)

                print("PBB OFF:", bool(status & (1 << 0)))
                print("PBB ON:", bool(status & (1 << 1)))
                print("PBB AUTO:", bool(status & (1 << 2)))

                print("PBB ALARM:", bool(status & (1 << 3)))
                print("SAFETY ALARM:", bool(status & (1 << 4)))

                print("AC Breaker:", bool(status & (1 << 5)))
                print("UPS Status:", bool(status & (1 << 6)))

                print("Energy Low:", registers[1])
                print("Energy High:", registers[2])

                print("Running Low:", registers[3])
                print("Running High:", registers[4])

                print("==============================")

            else:
                print("Modbus Read Error:", result)

            # Wait 2 seconds before next request
            time.sleep(2)

except KeyboardInterrupt:
    print("\nClient stopped")

finally:
    client.close()
