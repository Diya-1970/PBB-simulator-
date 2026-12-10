
from register_mapping import create_status_word, split_32bit_value


def test_status_word():
    test_cases = [
        {
            "name": "PBB OFF, AC Breaker ON, UPS ON",
            "state": "OFF",
            "alarm": False,
            "safety": False,
            "ac": True,
            "ups": True,
            "expected": 97
        },
        {
            "name": "PBB ON, AC Breaker ON, UPS ON",
            "state": "ON",
            "alarm": False,
            "safety": False,
            "ac": True,
            "ups": True,
            "expected": 98
        },
        {
            "name": "PBB AUTO, AC Breaker ON, UPS ON",
            "state": "AUTO",
            "alarm": False,
            "safety": False,
            "ac": True,
            "ups": True,
            "expected": 100
        },
        {
            "name": "PBB ON with PBB Alarm",
            "state": "ON",
            "alarm": True,
            "safety": False,
            "ac": True,
            "ups": True,
            "expected": 106
        },
        {
            "name": "PBB ON with Safety Alarm",
            "state": "ON",
            "alarm": False,
            "safety": True,
            "ac": True,
            "ups": True,
            "expected": 114
        },
        {
            "name": "PBB ON with both alarms",
            "state": "ON",
            "alarm": True,
            "safety": True,
            "ac": True,
            "ups": True,
            "expected": 122
        }
    ]

    print("\n========== STATUS WORD TEST ==========")

    passed = 0

    for test in test_cases:
        actual = create_status_word(
            test["state"],
            test["alarm"],
            test["safety"],
            test["ac"],
            test["ups"]
        )

        if actual == test["expected"]:
            result = "PASS"
            passed += 1
        else:
            result = "FAIL"

        print(f"\nTest: {test['name']}")
        print(f"Expected: {test['expected']}")
        print(f"Actual:   {actual}")
        print(f"Result:   {result}")

    print("\n======================================")
    print(f"Passed: {passed}/{len(test_cases)}")
    print("======================================")


def test_32bit_split():
    print("\n========== 32-BIT REGISTER TEST ==========")

    test_value = 70000

    low, high = split_32bit_value(test_value)

    reconstructed = (high << 16) | low

    print("Original value:", test_value)
    print("Low Word:", low)
    print("High Word:", high)
    print("Reconstructed:", reconstructed)

    if reconstructed == test_value:
        print("32-bit Test: PASS")
    else:
        print("32-bit Test: FAIL")

    print("==========================================")


if __name__ == "__main__":
    test_status_word()
    test_32bit_split()
