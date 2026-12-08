def get_ultrasonic_confidence(distance):
    near = 25
    far = 150

    confidence = (far - distance) / (far - near)
    return max(0, min(1, confidence))


def sensor_fusion(camera_confidence, distance):
    ultrasonic_confidence = get_ultrasonic_confidence(distance)

    final_score = (
        0.65 * camera_confidence
        + 0.35 * ultrasonic_confidence
    )

    if final_score >= 0.60:
        status = "OCCUPIED"
    elif final_score <= 0.35:
        status = "UNOCCUPIED"
    else:
        status = "UNCERTAIN"

    return final_score, status


def main():
    test_cases = [
        (0.95, 40),
        (0.10, 140),
        (0.60, 90),
        (0.85, 145),
        (0.20, 35)
    ]

    print("SENSOR FUSION RESULTS")
    print("-" * 45)

    for camera_confidence, distance in test_cases:
        score, status = sensor_fusion(camera_confidence, distance)

        print(f"Camera confidence: {camera_confidence:.2f}")
        print(f"Ultrasonic distance: {distance} cm")
        print(f"Fusion score: {score:.2f}")
        print(f"Final decision: {status}")
        print("-" * 45)


if __name__ == "__main__":
    main()
