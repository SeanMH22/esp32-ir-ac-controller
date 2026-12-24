from esphome.components import button
import esphome.config_validation as cv
from esphome.types import ConfigType

from .. import fujitsu_jw_ns
from ..climate import FujitsuJWClimate

CONF_FUJITSU_JW_ID = "fujitsu_jw_id"
CONF_STEP_VERTICAL = "step_vertical"

# Config key, the command byte the button sends, icon
# AR-JW / AR-DB remotes have vertical louvres only, so only the vertical step ("jog") button.
BUTTONS = (
    (
        CONF_STEP_VERTICAL,
        fujitsu_jw_ns.FUJITSU_GENERAL_MESSAGE_TYPE_NUDGE_VERTICAL,
        "mdi:arrow-up-down-bold",
    ),
)

CONFIG_SCHEMA = cv.Schema(
    {
        cv.Required(CONF_FUJITSU_JW_ID): cv.use_id(FujitsuJWClimate),
        **{
            cv.Optional(key): button.button_schema(button.ApplyButton, icon=icon)
            for key, _, icon in BUTTONS
        },
    }
)


async def to_code(config: ConfigType) -> None:
    buttons = button.sub_buttons(config, parent=config[CONF_FUJITSU_JW_ID])
    for key, command, _ in BUTTONS:
        await buttons(key, None, apply=f"transmit_util({command})")
