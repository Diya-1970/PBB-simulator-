from pymodbus.client import ModbusTcpClient

client = ModbusTcpClient(
    host="127.0.0.1",
    port=502
)

if client.connect():

    print("Connected to PBB Simulator!")

    result = client.read_input_registers(
        address=2000,
        count=1,
        device_id=255
    )

    if not result.isError():
        print("Status Register Value:", result.registers[0])
    else:
        print("Modbus Error:", result)

    client.close()

else:
    print("Connection Failed!")