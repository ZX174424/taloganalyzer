from construct import Struct, Int32ul, Int16ul, Int8ul, Bytes, this

# Generic Qualitative Diagnostic Packet Header
# The exact structure varies by QXDM version, but generically starts with length
DiagPacket = Struct(
    "length" / Int16ul,
    "cmd_code" / Int8ul,
    "timestamp" / Int32ul,
    "payload" / Bytes(this.length - 7)  # Subtract header size
)

# QXDM V2 Format (often found in newer .hdf files)
# Contains a magic number, version, and series of variable length packets
QXDMFileHeader = Struct(
    "magic" / Int32ul,
    "version" / Int16ul,
    "reserved" / Int16ul
)
