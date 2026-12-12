
import asyncio
from pathlib import Path

import httpx

BASE_URL = "http://127.0.0.1:8002"
DATA_DIR = Path(__file__).parent / "data"


async def main():
    async with httpx.AsyncClient(timeout=60) as client:
        for number in range(1, 4):
            transcript = (
                DATA_DIR / f"meeting_{number}.txt"
            ).read_text(encoding="utf-8")

            response = await client.post(
                f"{BASE_URL}/meetings/analyze",
                json={
                    "client_name": f"Demo Client {number}",
                    "project_name": f"Demo Project {number}",
                    "transcript": transcript
                }
            )

            response.raise_for_status()
            result = response.json()

            print(f"\n{'=' * 45}")
            print(f"MEETING {number}")
            print(f"Project ID: {result['project_id']}")
            print("Goals:", result["analysis"]["goals"])
            print("Requirements:", len(result["analysis"]["requirements"]))
            print("Clarifications:", result["analysis"]["clarification_questions"])
            print("Estimated hours:", result["sow"]["total_hours"])

            if number == 3:
                followup = await client.post(
                    f"{BASE_URL}/projects/{result['project_id']}/follow-up",
                    json={
                        "transcript": (
                            "We also want a mobile application, "
                            "loyalty points, live delivery tracking "
                            "and integration with an external accounting platform."
                        )
                    }
                )
                followup.raise_for_status()
                print("FOLLOW-UP COMPARISON:", followup.json())


if __name__ == "__main__":
    asyncio.run(main())
