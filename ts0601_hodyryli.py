"""ZHA custom quirk for the Tuya TS0601 temperature/humidity sensor.

Device fingerprint from the user's ZHA diagnostic:
  manufacturer: _TZE2841000000_hodyryli
  model:        TS0601

Datapoint mapping is based on the related _TZE284_hodyryli device reports:
  DP 1  internal temperature (0.1 °C)
  DP 2  humidity (percent)
  DP 38 external probe temperature (0.1 °C)

DP 38 and the DP mapping have not yet been verified on this exact
manufacturer string/firmware. This is an initial test quirk.
"""

import zigpy.types as t
from homeassistant.components.sensor import SensorDeviceClass, SensorStateClass
from homeassistant.const import UnitOfTemperature
from zhaquirks.tuya.builder import TuyaQuirkBuilder


(
    TuyaQuirkBuilder("_TZE2841000000_hodyryli", "TS0601")
    .tuya_temperature(dp_id=1, scale=10)
    .tuya_humidity(dp_id=2)
    .tuya_sensor(
        dp_id=38,
        attribute_name="external_temperature",
        type=t.int32s,
        converter=lambda value: value / 10,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.TEMPERATURE,
        unit=UnitOfTemperature.CELSIUS,
        fallback_name="External temperature",
    )
    # The device already exposes a standard battery entity in ZHA.
    # DP 3 (Tuya battery state) is intentionally left unmapped for now.
    .skip_configuration()
    .add_to_registry()
)
