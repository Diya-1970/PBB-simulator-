
from register_mapping import create_register_values


def run_test(name, actual, expected):
    result = "PASS" if actual == expected else "FAIL"

    print(f"\n{name}")
    print("Expected:", expected)
    print("Actual:  ", actual)
    print("Result:  ", result)

    return actual == expected


def main():

    print("\n========== COMPLETE REGISTER TEST ==========")

    # Sample data representing a PBB operating condition
    simulation_data = {
        "pbb_state": "ON",
        "pbb_alarm": True,
        "safety_alarm": False,
        "ac_breaker_status": True,
        "ups_status": True,
        "ac_status": False,
        "energy_raw": 70000,
        "running_seconds": 3600,
        "running_minutes": 70000
    }

    registers = create_register_values(simulation_data)

    # Expected register values
    expected_values = {
        42001: 106,
        42002: 4464,
        42003: 1,
        42004: 4464,
        42005: 1,
        42101: 0
    }

    passed = 0
    total = len(expected_values)

    for address, expected in expected_values.items():
        actual = registers[address]

        if run_test(
            f"Register {address}",
            actual,
            expected
        ):
            passed += 1

    # Test AC status ON
    simulation_data["ac_status"] = True

    registers = create_register_values(simulation_data)

    if run_test(
        "Register 42101 - AC ON",
        registers[42101],
        1
    ):
        passed += 1

    total += 1

    print("\n============================================")
    print(f"Tests Passed: {passed}/{total}")

    if passed == total:
        print("ALL REGISTER TESTS PASSED!")
    else:
        print("SOME TESTS FAILED!")

    print("============================================")


if __name__ == "__main__":
    main()
