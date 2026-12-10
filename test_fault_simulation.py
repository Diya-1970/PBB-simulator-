
from simulator import PBBSimulator
from register_mapping import create_register_values


def main():

    simulator = PBBSimulator()

    print("\n========== INDIVIDUAL FAULT TEST ==========")

    # Test 1: No faults
    data = simulator.get_simulation_data()
    registers = create_register_values(data)

    print("\nTEST 1: Normal condition")
    print("PBB Alarm:", data["pbb_alarm"])
    print("Safety Alarm:", data["safety_alarm"])
    print("Register 42001:", registers[42001])

    assert data["pbb_alarm"] is False
    assert data["safety_alarm"] is False

    # Test 2: Activate one PBB fault
    simulator.trigger_pbb_fault(
        "Vertical Drive Fault"
    )

    data = simulator.get_simulation_data()
    registers = create_register_values(data)

    print("\nTEST 2: Vertical Drive Fault")
    print("PBB Alarm:", data["pbb_alarm"])
    print("Safety Alarm:", data["safety_alarm"])
    print("Register 42001:", registers[42001])

    assert data["pbb_alarm"] is True
    assert data["safety_alarm"] is False
    assert registers[42001] & (1 << 3)

    # Test 3: Clear PBB fault
    simulator.clear_pbb_fault(
        "Vertical Drive Fault"
    )

    data = simulator.get_simulation_data()

    print("\nTEST 3: Clear PBB Fault")
    print("PBB Alarm:", data["pbb_alarm"])

    assert data["pbb_alarm"] is False

    # Test 4: Activate safety fault
    simulator.trigger_safety_fault(
        "Emergency Stop Activated"
    )

    data = simulator.get_simulation_data()
    registers = create_register_values(data)

    print("\nTEST 4: Emergency Stop")
    print("PBB Alarm:", data["pbb_alarm"])
    print("Safety Alarm:", data["safety_alarm"])
    print("Register 42001:", registers[42001])

    assert data["safety_alarm"] is True
    assert registers[42001] & (1 << 4)

    # Test 5: Activate another safety fault
    simulator.trigger_safety_fault(
        "Operational Limit Switch Trip"
    )

    # Clear only the first safety fault
    simulator.clear_safety_fault(
        "Emergency Stop Activated"
    )

    data = simulator.get_simulation_data()

    print("\nTEST 5: Second Safety Fault Still Active")
    print("Safety Alarm:", data["safety_alarm"])

    assert data["safety_alarm"] is True

    # Test 6: Clear all safety faults
    simulator.clear_safety_fault(
        "Operational Limit Switch Trip"
    )

    data = simulator.get_simulation_data()

    print("\nTEST 6: All Safety Faults Cleared")
    print("Safety Alarm:", data["safety_alarm"])

    assert data["safety_alarm"] is False

    print("\n==========================================")
    print("ALL FAULT TESTS PASSED!")
    print("==========================================")


if __name__ == "__main__":
    main()
