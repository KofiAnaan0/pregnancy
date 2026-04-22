import logging
from typing import Any, TYPE_CHECKING

from livekit import api
from livekit.agents import RunContext, function_tool, get_job_context

if TYPE_CHECKING:
    from .agent import OutboundCaller

logger = logging.getLogger("outbound-caller")
logger.setLevel(logging.INFO)


async def hangup() -> None:
    job_ctx = get_job_context()
    await job_ctx.api.room.delete_room(
        api.DeleteRoomRequest(room=job_ctx.room.name)
    )


@function_tool()
async def end_call(ctx: RunContext[Any]) -> None:
    """Called when the user wants to end the call."""
    from .agent import OutboundCaller  # local import, runs after both modules are loaded
    agent: OutboundCaller = ctx.userdata
    logger.info("Ending call for %s", agent.participant.identity)
    if current_speech := ctx.session.current_speech:
        await current_speech.wait_for_playout()
    await hangup()


@function_tool()
async def transfer_call(ctx: RunContext[Any]) -> str:
    """Transfer the call to a human agent, called after confirming with the user."""
    from .agent import OutboundCaller
    agent: OutboundCaller = ctx.userdata
    transfer_to = agent.dial_info.get("transfer_to")
    if not transfer_to:
        return "Cannot transfer call: no transfer number configured."
    logger.info("Transferring call to %s", transfer_to)
    await ctx.session.generate_reply(
        instructions="Let the user know you'll be transferring them."
    )
    job_ctx = get_job_context()
    try:
        await job_ctx.api.sip.transfer_sip_participant(
            api.TransferSIPParticipantRequest(
                room_name=job_ctx.room.name,
                participant_identity=agent.participant.identity,
                transfer_to=f"tel:{transfer_to}",
            )
        )
        logger.info("Call transferred to %s", transfer_to)
    except Exception as e:
        logger.error("Transfer failed: %s", e)
        await ctx.session.generate_reply(
            instructions="There was an error transferring the call."
        )
        await hangup()


@function_tool()
async def detected_answering_machine(ctx: RunContext[Any]) -> None:
    """Called when voicemail is detected. Use AFTER hearing the voicemail greeting."""
    from .agent import OutboundCaller
    agent: OutboundCaller = ctx.userdata
    logger.info("Answering machine detected for %s", agent.participant.identity)
    await hangup()