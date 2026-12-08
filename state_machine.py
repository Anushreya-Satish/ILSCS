from db_logger import log_event
from sensor_fusion import sensor_fusion


class ElevatorStateMachine:

  def __init__(self):
    self.current_floor = 1
    self.queue = []
    self.state = "IDLE"
    self.last_call_status = "NONE"
    self.last_fusion_score = 0.0

  def process_call(
      self, floor, camera_confidence, distance_cm, crowd_count=1, latency=1200.0
  ):
    print(f"\n[CALL REGISTERED] Floor {floor} | Running Verification Window...")
    score, status = sensor_fusion(camera_confidence, distance_cm)
    self.last_fusion_score = round(score, 4)

    if status == "OCCUPIED":
      is_verified = True
      action = "DISPATCHED"
      self.last_call_status = "OCCUPIED"
      if floor not in self.queue:
        self.queue.append(floor)
      self.state = "MOVING"
      print(
          f" -> Decision: OCCUPIED (score={score:.2f}, {crowd_count}"
          f" passenger(s)). Added Floor {floor} to queue."
      )
    elif status == "UNOCCUPIED":
      is_verified = False
      action = "SKIPPED"
      self.last_call_status = "UNOCCUPIED"
      if not self.queue:
        self.state = "IDLE"
      print(
          f" -> Decision: UNOCCUPIED (score={score:.2f}). Skipped empty call on"
          f" Floor {floor}."
      )
    else:
      is_verified = False
      action = "UNCERTAIN"
      self.last_call_status = "UNCERTAIN"
      if not self.queue:
        self.state = "IDLE"
      print(
          f" -> Decision: UNCERTAIN (score={score:.2f}). Holding call on Floor"
          f" {floor} for re-check."
      )

    log_event(floor, is_verified, crowd_count, latency, action)
    return action, score


if __name__ == "__main__":
  fsm = ElevatorStateMachine()
  # Case 1: High camera confidence + close ultrasonic -> OCCUPIED -> DISPATCHED
  fsm.process_call(
      floor=2, camera_confidence=0.95, distance_cm=40, crowd_count=1, latency=1150.0
  )
  # Case 2: Low camera confidence + far ultrasonic -> UNOCCUPIED -> SKIPPED
  fsm.process_call(
      floor=3, camera_confidence=0.10, distance_cm=140, crowd_count=0, latency=850.0
  )
  # Case 3: Mid-range sensor readings -> UNCERTAIN -> UNCERTAIN
  fsm.process_call(
      floor=4, camera_confidence=0.60, distance_cm=90, crowd_count=1, latency=1020.0
  )
