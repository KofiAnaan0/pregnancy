from typing import Any

from livekit import rtc
from livekit.agents import (
    Agent,
)

from .anc_prompt import AGENT_INSTRUCTIONS
from .tools import end_call, transfer_call, detected_answering_machine


class OutboundCaller(Agent):
    def __init__(
        self,
        *,
        name: str,
        clinic_name: str,
        appointment_date: str,
        appointment_time: str,
        missed_date: str,
        visit_details: str,
        emergency_number: str,
        dial_info: dict[str, Any],
    ):
        super().__init__(
            instructions=AGENT_INSTRUCTIONS.format(
                name=name, clinic_name=clinic_name, appointment_date=appointment_date, visit_details=visit_details, emergency_number=emergency_number, appointment_time=appointment_time, missed_date=missed_date
            ),
            tools=[
                end_call,
                transfer_call,
                detected_answering_machine
            ]
        )
        # keep reference to the participant for transfers
        self.participant: rtc.RemoteParticipant | None = None

        self.dial_info = dial_info

    def set_participant(self, participant: rtc.RemoteParticipant):
        self.participant = participant