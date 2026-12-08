import asyncio
import json
from db_logger import get_latest_event
from state_machine import ElevatorStateMachine
import websockets

fsm = ElevatorStateMachine()


def build_telemetry_payload():
  latest = get_latest_event()
  return {
      "system_status": "ONLINE",
      "current_floor": fsm.current_floor,
      "queue": fsm.queue,
      "state": fsm.state,
      "last_fusion_score": fsm.last_fusion_score,
      "latest_db_event": latest,
  }


async def stream_telemetry(websocket):
  print("Dashboard UI client connected.")
  try:
    while True:
      payload = build_telemetry_payload()
      await websocket.send(json.dumps(payload))
      await asyncio.sleep(2)
  except websockets.exceptions.ConnectionClosed:
    print("Dashboard UI client disconnected.")
  except Exception as exc:
    print(f"WebSocket stream error: {exc}")


async def main():
  print("Starting WebSocket Server on ws://localhost:8765...")
  async with websockets.serve(stream_telemetry, "localhost", 8765):
    await asyncio.Future()


if __name__ == "__main__":
  asyncio.run(main())
