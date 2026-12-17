import json, struct, io, numpy as np
from PIL import Image
from pathlib import Path


def read(p):
    b = p.read_bytes()
    n = struct.unpack_from("<I", b, 12)[0]
    g = json.loads(b[20 : 20 + n])
    binary = b[28 + n :]

    def block(i):
        t = g["bufferViews"][i]
        x = t.get("byteOffset", 0)
        return binary[x : x + t["byteLength"]]

    def get(i):
        v = g["accessors"][i]
        return np.frombuffer(
            block(v["bufferView"]),
            {5126: "f", 5125: "I", 5123: "H", 5121: "B"}[v["componentType"]],
        ).reshape(v["count"], -1)

    return g, block, get
