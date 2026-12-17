import asyncio
import threading
import tkinter as tk
from tkinter import messagebox

from simulator import PBBSimulator
from modbus_server import PBBModbusServer, run_backend
from control_panel import PBBControlPanel


def start_backend(server):
    """Run asyncio/Modbus in a background thread; Tkinter stays on main thread."""
    asyncio.run(run_backend(server))


def main():
    # One and only one simulator instance is shared by GUI and Modbus.
    simulator = PBBSimulator(manual_mode=False)  # Automatic mode on startup
    server = PBBModbusServer(simulator=simulator)

    backend_thread = threading.Thread(
        target=start_backend, args=(server,), daemon=True
    )
    backend_thread.start()

    root = tk.Tk()
    PBBControlPanel(root, simulator)
    root.mainloop()


if __name__ == "__main__":
    main()
