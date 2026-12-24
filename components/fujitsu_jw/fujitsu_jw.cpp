#include "fujitsu_jw.h"
#include "esphome/components/climate_ir/climate_ir.h"

namespace esphome::fujitsu_jw {

ESPHOME_LOG_TAG(TAG, "fujitsu_jw.climate");

// Common header
constexpr uint8_t FUJITSU_GENERAL_COMMON_LENGTH = 6;
constexpr uint8_t FUJITSU_GENERAL_COMMON_BYTE0 = 0x14;
constexpr uint8_t FUJITSU_GENERAL_COMMON_BYTE1 = 0x63;
constexpr uint8_t FUJITSU_GENERAL_COMMON_BYTE2 = 0x00;
constexpr uint8_t FUJITSU_GENERAL_COMMON_BYTE3 = 0x10;
constexpr uint8_t FUJITSU_GENERAL_COMMON_BYTE4 = 0x10;
constexpr uint8_t FUJITSU_GENERAL_MESSAGE_TYPE_BYTE = 5;

// State message - temp & fan etc.
// AR-JW / AR-DB style remotes send a 15-byte state frame with type 0xFC (the AR-RAH2E family sends
// 16 bytes with type 0xFE). Captured from an AR-JW17 handset.
constexpr uint8_t FUJITSU_GENERAL_STATE_MESSAGE_LENGTH = 15;
constexpr uint8_t FUJITSU_GENERAL_MESSAGE_TYPE_STATE = 0xFC;

// Util messages - off & eco etc.
// AR-JW remotes send util messages (off) as 6 bytes with no checksum byte; AR-RAH2E remotes add
// a 7th checksum byte, which these units ignore.
constexpr uint8_t FUJITSU_GENERAL_UTIL_MESSAGE_LENGTH = 6;
// Turns the unit off; a util message, but transmit_state() owns it because it changes the climate state
constexpr uint8_t FUJITSU_GENERAL_MESSAGE_TYPE_OFF = 0x02;

// Mode
// Bit 3 is the clean flag, which is also 10 degree heat on the ARRAH2E and ARREW4E remotes.
constexpr uint8_t FUJITSU_GENERAL_MODE_MASK = 0b0111;
constexpr uint8_t FUJITSU_GENERAL_CLEAN_BIT = 0b1000;
constexpr uint8_t FUJITSU_GENERAL_MODE_AUTO = 0x00;
constexpr uint8_t FUJITSU_GENERAL_MODE_COOL = 0x01;
constexpr uint8_t FUJITSU_GENERAL_MODE_DRY = 0x02;
constexpr uint8_t FUJITSU_GENERAL_MODE_FAN = 0x03;
constexpr uint8_t FUJITSU_GENERAL_MODE_HEAT = 0x04;

// Swing
constexpr uint8_t FUJITSU_GENERAL_SWING_MASK = 0b0011;
constexpr uint8_t FUJITSU_GENERAL_SWING_NONE = 0x00;
constexpr uint8_t FUJITSU_GENERAL_SWING_VERTICAL = 0x01;
constexpr uint8_t FUJITSU_GENERAL_SWING_HORIZONTAL = 0x02;
constexpr uint8_t FUJITSU_GENERAL_SWING_BOTH = 0x03;

// Fan
constexpr uint8_t FUJITSU_GENERAL_FAN_MASK = 0b0111;
constexpr uint8_t FUJITSU_GENERAL_FAN_AUTO = 0x00;
constexpr uint8_t FUJITSU_GENERAL_FAN_HIGH = 0x01;
constexpr uint8_t FUJITSU_GENERAL_FAN_MEDIUM = 0x02;
constexpr uint8_t FUJITSU_GENERAL_FAN_LOW = 0x03;
constexpr uint8_t FUJITSU_GENERAL_FAN_SILENT = 0x04;

// TODO Outdoor Unit Low Noise
// const uint8_t FUJITSU_GENERAL_OUTDOOR_UNIT_LOW_NOISE_BYTE14 = 0xA0;
// const uint8_t FUJITSU_GENERAL_STATE_BYTE14 = 0x20;

constexpr uint16_t FUJITSU_GENERAL_HEADER_MARK = 3300;
constexpr uint16_t FUJITSU_GENERAL_HEADER_SPACE = 1600;

static constexpr remote_base::BitTimings FUJITSU_GENERAL_BIT_TIMINGS{
    .bit_mark = 420, .one_space = 1200, .zero_space = 420};

constexpr uint16_t FUJITSU_GENERAL_TRL_MARK = 420;
constexpr uint16_t FUJITSU_GENERAL_TRL_SPACE = 8000;

constexpr uint32_t FUJITSU_GENERAL_CARRIER_FREQUENCY = 38000;

using climate_ir::find_ir_code;
using climate_ir::IRCode;
using climate_ir::to_ir_code;

static constexpr IRCode MODES[] PROGMEM = {
    {climate::CLIMATE_MODE_HEAT_COOL, FUJITSU_GENERAL_MODE_AUTO},
    {climate::CLIMATE_MODE_COOL, FUJITSU_GENERAL_MODE_COOL},
    {climate::CLIMATE_MODE_DRY, FUJITSU_GENERAL_MODE_DRY},
    {climate::CLIMATE_MODE_FAN_ONLY, FUJITSU_GENERAL_MODE_FAN},
    {climate::CLIMATE_MODE_HEAT, FUJITSU_GENERAL_MODE_HEAT},
};
static constexpr IRCode FANS[] PROGMEM = {
    {climate::CLIMATE_FAN_AUTO, FUJITSU_GENERAL_FAN_AUTO},     {climate::CLIMATE_FAN_HIGH, FUJITSU_GENERAL_FAN_HIGH},
    {climate::CLIMATE_FAN_MEDIUM, FUJITSU_GENERAL_FAN_MEDIUM}, {climate::CLIMATE_FAN_LOW, FUJITSU_GENERAL_FAN_LOW},
    {climate::CLIMATE_FAN_QUIET, FUJITSU_GENERAL_FAN_SILENT},
};

void FujitsuJWClimate::transmit_state() {
  if (this->mode == climate::CLIMATE_MODE_OFF) {
    ESP_LOGV(TAG, "Transmit off");
    this->transmit_util(FUJITSU_GENERAL_MESSAGE_TYPE_OFF);
    this->power_ = false;
    this->sent_mode_ = climate::CLIMATE_MODE_OFF;
    return;
  }

  // Only the swing changed: send just the swing toggle, as the handset's SWING button does
  if (this->power_ && this->mode == this->sent_mode_ && this->target_temperature == this->sent_temperature_ &&
      this->fan_mode == this->sent_fan_mode_) {
    if (this->swing_vertical_() != this->sent_swing_)
      this->transmit_swing_toggle_();
    return;
  }

  ESP_LOGV(TAG, "Transmit state");

  uint8_t remote_state[FUJITSU_GENERAL_STATE_MESSAGE_LENGTH] = {0};

  // Common message header
  remote_state[0] = FUJITSU_GENERAL_COMMON_BYTE0;
  remote_state[1] = FUJITSU_GENERAL_COMMON_BYTE1;
  remote_state[2] = FUJITSU_GENERAL_COMMON_BYTE2;
  remote_state[3] = FUJITSU_GENERAL_COMMON_BYTE3;
  remote_state[4] = FUJITSU_GENERAL_COMMON_BYTE4;
  remote_state[5] = FUJITSU_GENERAL_MESSAGE_TYPE_STATE;
  remote_state[6] = FUJITSU_GENERAL_STATE_HEADER_BYTE0;
  remote_state[FUJITSU_GENERAL_PROTOCOL_BYTE] =
      this->model_ == MODEL_ARREW4E ? FUJITSU_GENERAL_PROTOCOL_ARREW4E : FUJITSU_GENERAL_PROTOCOL_ARRAH2E;

  // Set temperature
  set_temperature_field(remote_state, encode_temperature(this->model_, this->target_temperature));

  // Set power on
  if (!this->power_) {
    remote_state[FUJITSU_GENERAL_TEMPERATURE_BYTE] |= FUJITSU_GENERAL_POWER_ON_BIT;
  }

  set_nibble(remote_state, FUJITSU_GENERAL_MODE_NIBBLE, to_ir_code(MODES, this->mode, FUJITSU_GENERAL_MODE_AUTO));
  set_nibble(remote_state, FUJITSU_GENERAL_FAN_NIBBLE,
             to_ir_code(FANS, this->fan_mode.value_or(climate::CLIMATE_FAN_AUTO), FUJITSU_GENERAL_FAN_AUTO));

  // Swing is not part of the state frame on AR-JW / AR-DB remotes: it is toggled by a separate command

  // TODO: missing support for outdoor unit low noise
  // remote_state[14] = (byte) remote_state[14] | FUJITSU_GENERAL_OUTDOOR_UNIT_LOW_NOISE_BYTE14;

  remote_state[FUJITSU_GENERAL_STATE_MESSAGE_LENGTH - 1] = this->checksum_state_(remote_state);

  this->transmit_(remote_state, FUJITSU_GENERAL_STATE_MESSAGE_LENGTH);

  this->power_ = true;
  this->sent_mode_ = this->mode;
  this->sent_temperature_ = this->target_temperature;
  this->sent_fan_mode_ = this->fan_mode;

  // Swing changed together with something else: toggle it once the state frame has gone out
  if (this->swing_vertical_() != this->sent_swing_) {
    this->set_timeout("swing", 400, [this]() { this->transmit_swing_toggle_(); });
  }
}

bool FujitsuJWClimate::swing_vertical_() const { return this->swing_mode == climate::CLIMATE_SWING_VERTICAL; }

void FujitsuJWClimate::transmit_swing_toggle_() {
  ESP_LOGD(TAG, "Toggle vertical swing");
  this->transmit_util(FUJITSU_GENERAL_MESSAGE_TYPE_TOGGLE_SWING_VERTICAL);
  this->sent_swing_ = !this->sent_swing_;
  this->last_toggle_sent_ms_ = millis();
}

void FujitsuJWClimate::transmit_util(uint8_t command) {
  uint8_t remote_state[FUJITSU_GENERAL_UTIL_MESSAGE_LENGTH] = {0};

  remote_state[0] = FUJITSU_GENERAL_COMMON_BYTE0;
  remote_state[1] = FUJITSU_GENERAL_COMMON_BYTE1;
  remote_state[2] = FUJITSU_GENERAL_COMMON_BYTE2;
  remote_state[3] = FUJITSU_GENERAL_COMMON_BYTE3;
  remote_state[4] = FUJITSU_GENERAL_COMMON_BYTE4;
  remote_state[5] = command;

  this->transmit_(remote_state, FUJITSU_GENERAL_UTIL_MESSAGE_LENGTH);
}

void FujitsuJWClimate::transmit_(uint8_t const *message, uint8_t length) {
  ESP_LOGV(TAG, "Transmit message length %d", length);

  auto transmit = this->transmitter_->transmit();
  auto *data = transmit.get_data();

  data->set_carrier_frequency(FUJITSU_GENERAL_CARRIER_FREQUENCY);

  // Header
  data->mark(FUJITSU_GENERAL_HEADER_MARK);
  data->space(FUJITSU_GENERAL_HEADER_SPACE);

  // Data
  data->item_bytes<FUJITSU_GENERAL_BIT_TIMINGS>(message, length);

  // Footer
  data->mark(FUJITSU_GENERAL_TRL_MARK);
  data->space(FUJITSU_GENERAL_TRL_SPACE);

  transmit.perform();
}

uint8_t FujitsuJWClimate::checksum_state_(uint8_t const *message) {
  // two's complement of bytes 7..13 (the byte before the checksum)
  return -sum_bytes(message + 7, FUJITSU_GENERAL_STATE_MESSAGE_LENGTH - 8);
}

uint8_t FujitsuJWClimate::checksum_util_(uint8_t const *message) { return 255 - message[5]; }

uint8_t encode_temperature(Model model, float temperature) {
  const float clamped = clamp<float>(temperature, FUJITSU_GENERAL_TEMP_MIN, FUJITSU_GENERAL_TEMP_MAX);
  if (model == MODEL_ARREW4E)
    return (uint8_t) roundf((clamped - FUJITSU_GENERAL_TEMP_MIN / 2.0f) * 2.0f);
  // Quantise to the whole degrees this model advertises, rounded before scaling so a fractional
  // target sends the same value it always did.
  return (uint8_t) ((roundf(clamped) - FUJITSU_GENERAL_TEMP_MIN) * 4.0f);
}

float decode_temperature(Model model, uint8_t field) {
  if (model == MODEL_ARREW4E)
    return field / 2.0f + FUJITSU_GENERAL_TEMP_MIN / 2.0f;
  // Whole degrees, like the handset and IRremoteESP8266's getTemp(): a field that is not a multiple of 4 floors
  const uint8_t degrees = field / 4 + FUJITSU_GENERAL_TEMP_MIN;
  return degrees;
}

climate::ClimateMode decode_mode(uint8_t mode_field, climate::ClimateMode current_mode) {
  const uint8_t mode = mode_field & FUJITSU_GENERAL_MODE_MASK;
  if (const auto entry = find_ir_code(MODES, mode, true))
    return static_cast<climate::ClimateMode>(entry->value);
  // A state frame means the unit is on, so never keep OFF.
  ESP_LOGW(TAG, "Received unassigned mode %X, keeping the current mode", mode);
  return current_mode == climate::CLIMATE_MODE_OFF ? climate::CLIMATE_MODE_HEAT_COOL : current_mode;
}

optional<climate::ClimateFanMode> decode_fan_mode(uint8_t fan_field, optional<climate::ClimateFanMode> current_mode) {
  const uint8_t fan = fan_field & FUJITSU_GENERAL_FAN_MASK;
  if (const auto entry = find_ir_code(FANS, fan, true))
    return static_cast<climate::ClimateFanMode>(entry->value);
  ESP_LOGW(TAG, "Received unassigned fan speed %X, keeping the current fan mode", fan);
  return current_mode;
}

// An if chain rather than a switch: on ESP8266 the compiler turns a dense switch into a lookup table in .rodata,
// which lives in RAM there.
climate::ClimateSwingMode decode_swing_mode(uint8_t swing_field) {
  const uint8_t swing = swing_field & FUJITSU_GENERAL_SWING_MASK;
  if (swing == FUJITSU_GENERAL_SWING_VERTICAL)
    return climate::CLIMATE_SWING_VERTICAL;
  if (swing == FUJITSU_GENERAL_SWING_HORIZONTAL)
    return climate::CLIMATE_SWING_HORIZONTAL;
  if (swing == FUJITSU_GENERAL_SWING_BOTH)
    return climate::CLIMATE_SWING_BOTH;
  return climate::CLIMATE_SWING_OFF;
}

bool FujitsuJWClimate::on_receive(remote_base::RemoteReceiveData data) {
  ESP_LOGV(TAG, "Received IR message");

  // Validate header
  if (!data.expect_item(FUJITSU_GENERAL_HEADER_MARK, FUJITSU_GENERAL_HEADER_SPACE)) {
    ESP_LOGV(TAG, "Header fail");
    return false;
  }

  uint8_t recv_message[FUJITSU_GENERAL_STATE_MESSAGE_LENGTH];

  // Read header
  if (!data.expect_bytes<FUJITSU_GENERAL_BIT_TIMINGS>(recv_message, FUJITSU_GENERAL_COMMON_LENGTH)) {
    ESP_LOGV(TAG, "Header bytes fail");
    return false;
  }

  const uint8_t recv_message_type = recv_message[FUJITSU_GENERAL_MESSAGE_TYPE_BYTE];
  uint8_t recv_message_length;

  switch (recv_message_type) {
    case FUJITSU_GENERAL_MESSAGE_TYPE_STATE:
      ESP_LOGV(TAG, "Received state message");
      recv_message_length = FUJITSU_GENERAL_STATE_MESSAGE_LENGTH;
      break;
    case FUJITSU_GENERAL_MESSAGE_TYPE_OFF:
    case FUJITSU_GENERAL_MESSAGE_TYPE_ECONOMY:
    case FUJITSU_GENERAL_MESSAGE_TYPE_NUDGE_HORIZONTAL:
    case FUJITSU_GENERAL_MESSAGE_TYPE_NUDGE_VERTICAL:
    case FUJITSU_GENERAL_MESSAGE_TYPE_TOGGLE_SWING_VERTICAL:
      ESP_LOGV(TAG, "Received util message");
      recv_message_length = FUJITSU_GENERAL_UTIL_MESSAGE_LENGTH;
      break;
    default:
      ESP_LOGV(TAG, "Unknown message type %X", recv_message_type);
      return false;
  }

  // Read message body
  if (!data.expect_bytes<FUJITSU_GENERAL_BIT_TIMINGS>(recv_message + FUJITSU_GENERAL_COMMON_LENGTH,
                                                      recv_message_length - FUJITSU_GENERAL_COMMON_LENGTH)) {
    ESP_LOGV(TAG, "Body bytes fail");
    return false;
  }

  for (uint8_t byte = 0; byte < recv_message_length; ++byte) {
    ESP_LOGVV(TAG, "%02X", recv_message[byte]);
  }

  // Only state messages carry a checksum on these remotes
  if (recv_message_type == FUJITSU_GENERAL_MESSAGE_TYPE_STATE) {
    const uint8_t recv_checksum = recv_message[recv_message_length - 1];
    const uint8_t calculated_checksum = this->checksum_state_(recv_message);
    if (recv_checksum != calculated_checksum) {
      ESP_LOGV(TAG, "Checksum fail - expected %X - got %X", calculated_checksum, recv_checksum);
      return false;
    }
  }

  if (recv_message_type == FUJITSU_GENERAL_MESSAGE_TYPE_STATE) {
    // Decoded by the sending remote's encoding, so a handset of either model reads right on either entity
    const float recv_temperature = decode_temperature(get_model(recv_message), get_temperature_field(recv_message));
    this->target_temperature = recv_temperature;
    ESP_LOGV(TAG, "Received temperature %.1f", recv_temperature);

    const uint8_t recv_mode = get_nibble(recv_message, FUJITSU_GENERAL_MODE_NIBBLE);
    ESP_LOGV(TAG, "Received mode %X", recv_mode);
    if ((recv_mode & FUJITSU_GENERAL_CLEAN_BIT) != 0) {
      ESP_LOGW(TAG, "Received a frame with the clean / 10 degree heat bit set, which is not supported");
    }
    this->mode = decode_mode(recv_mode, this->mode);

    const uint8_t recv_fan_mode = get_nibble(recv_message, FUJITSU_GENERAL_FAN_NIBBLE);
    ESP_LOGV(TAG, "Received fan mode %X", recv_fan_mode);
    this->fan_mode = decode_fan_mode(recv_fan_mode, this->fan_mode);

    // The state frame carries no swing on these remotes, so the swing mode is left as it is
    this->sent_mode_ = this->mode;
    this->sent_temperature_ = this->target_temperature;
    this->sent_fan_mode_ = this->fan_mode;
    this->power_ = true;
  }

  else if (recv_message_type == FUJITSU_GENERAL_MESSAGE_TYPE_OFF) {
    ESP_LOGV(TAG, "Received off message");
    this->mode = climate::CLIMATE_MODE_OFF;
    this->sent_mode_ = climate::CLIMATE_MODE_OFF;
    this->power_ = false;
  }

  else if (recv_message_type == FUJITSU_GENERAL_MESSAGE_TYPE_TOGGLE_SWING_VERTICAL) {
    // The receiver also hears our own transmitter: ignore the echo of a toggle we just sent
    if (millis() - this->last_toggle_sent_ms_ < 1000) {
      ESP_LOGV(TAG, "Ignoring echo of our own swing toggle");
      return true;
    }
    ESP_LOGV(TAG, "Received swing toggle");
    this->sent_swing_ = !this->sent_swing_;
    this->swing_mode = this->sent_swing_ ? climate::CLIMATE_SWING_VERTICAL : climate::CLIMATE_SWING_OFF;
  }

  else if (recv_message_type == FUJITSU_GENERAL_MESSAGE_TYPE_NUDGE_VERTICAL) {
    ESP_LOGV(TAG, "Received vertical step");
    return true;  // moves the louvre one step; nothing to show in the climate state
  }

  else {
    ESP_LOGV(TAG, "Received unsupported message type %X", recv_message_type);
    return false;
  }

  this->publish_state();
  return true;
}

}  // namespace esphome::fujitsu_jw
