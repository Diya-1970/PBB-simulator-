
import asyncio
import threading
import tkinter as tk

from pca_simulator import PCASimulator
from pca_modbus_server import PCAModbusServer, run_backend
from pca_control_panel import PCAControlPanel


def start_backend(server):
    asyncio.run(run_backend(server))


def main():
    # One shared simulator instance for GUI and Modbus.
    simulator = PCASimulator()

    server = PCAModbusServer(simulator)

    backend_thread = threading.Thread(
        target=start_backend,
        args=(server,),
        daemon=True
    )
    backend_thread.start()

    root = tk.Tk()
    PCAControlPanel(root, simulator)
    root.mainloop()


if __name__ == "__main__":
    main()
