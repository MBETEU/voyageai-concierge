#!/usr/bin/env python
from planif_voyage.crew import PlanifVoyage


def run() -> None:
    inputs = {
        "destination": "Lisbon",
        "pays": "Portugal",
        "duree": 4,
        "budget": 900,
    }
    PlanifVoyage().crew().kickoff(inputs=inputs)


if __name__ == "__main__":
    run()