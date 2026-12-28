"""Custom ZHA quirk for Excellux NTCHT01 / ZG-105NTH.

Datapoints:
  DP 1   external probe temperature, tenths of a degree
  DP 5   internal device temperature, hundredths of a degree
  DP 118 internal humidity, hundredths of a percent
  DP 4   battery percentage
"""

from zigpy import types as t
from zigpy.typing import AddressingMode
from zigpy.zcl import foundation
from zigpy.zcl.foundation import ZCLHeader

from zhaquirks.builder import (
    SensorDeviceClass,
    SensorStateClass,
    UnitOfTemperature,
)
from zhaquirks.tuya.builder import (
    TuyaLocalCluster,
    TuyaQuirkBuilder,
    TuyaRelativeHumidity,
    TuyaTemperatureMeasurement,
)


class Ntcht01LocalCluster(TuyaLocalCluster):
    """Use Tuya datapoints as the source of measurement values.

    The device also sends standard 0x0402/0x0405 reports with incompatible
    scaling. Ignore those reports so they cannot overwrite correct DP values.
    """

    def handle_cluster_general_request(
        self,
        hdr: ZCLHeader,
        args: list,
        *,
        dst_addressing: AddressingMode | None = None,
    ) -> None:
        if hdr.command_id == foundation.GeneralCommand.Report_Attributes:
            if not hdr.frame_control.disable_default_response:
                self.send_default_rsp(hdr, foundation.Status.SUCCESS)
            self.debug(
                "Ignoring raw NTCHT01 Report_Attributes on cluster %s",
                self.cluster_id,
            )
            return

        super().handle_cluster_general_request(
            hdr, args, dst_addressing=dst_addressing
        )


class Ntcht01TemperatureMeasurement(
    Ntcht01LocalCluster, TuyaTemperatureMeasurement
):
    """Internal device temperature, updated from Tuya DP 5."""


class Ntcht01RelativeHumidity(Ntcht01LocalCluster, TuyaRelativeHumidity):
    """Internal humidity, updated from Tuya DP 118."""


# Main fingerprint in the PR is Excellux / NTCHT01.
# applies_to also covers this device's reported manufacturer/model order.
(
    TuyaQuirkBuilder("Excellux", "NTCHT01")
    .applies_to("NTCHT01", "Excellux")
    .tuya_temperature(
        dp_id=5,
        scale=1,
        temp_cfg=Ntcht01TemperatureMeasurement,
    )
    .tuya_battery(dp_id=4)
    .tuya_sensor(
        dp_id=1,
        attribute_name="probe_temperature",
        type=t.int16s,
        state_class=SensorStateClass.MEASUREMENT,
        device_class=SensorDeviceClass.TEMPERATURE,
        multiplier=0.1,
        unit=UnitOfTemperature.CELSIUS,
        translation_key="probe_temperature",
        fallback_name="Probe temperature",
    )
    .tuya_humidity(
        dp_id=118,
        scale=1,
        rh_cfg=Ntcht01RelativeHumidity,
    )
    .skip_configuration()
    .add_to_registry()
)
