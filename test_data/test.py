import json
import math

import space_packet_parser as spp

hex = "c012300000af00e00066c00800a00000000000524b9800000002a000000000000000000000000000000000000000000000000000000000000000000000000000000003fe0000000000000000000003fe000005400000000000000000000000000000000000000000000000000000000000000000000000000000000ff8000000000000000000000ff800001468271c0147dbdb7b6771bb4a67bbfb9127ee6243481418d1c814da0fc80a33335600"
packet_bytes = bytes.fromhex(hex)
definition = spp.XtcePacketDefinition.from_xtce("test_data/xtce.xml", root_container_name="ccsds_packet")
packet = definition.parse_bytes(packet_bytes)


def to_jsonable(x):
    if isinstance(x, dict):
        return {k: to_jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [to_jsonable(v) for v in x]
    if isinstance(x, bytes):
        return x.hex()  # or base64 if you prefer
    if isinstance(x, float) and math.isnan(x):
        return None  # strict JSON doesn't allow NaN
    return x


json_text = json.dumps(to_jsonable(dict(packet)), indent=2)
print(json_text)
