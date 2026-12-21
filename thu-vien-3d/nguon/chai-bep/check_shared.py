"""Run after exporting both houses. Catch accidental drift of the inherited porch."""
import json
import struct
from pathlib import Path

import numpy as np

viewer = Path(__file__).resolve().parents[3] / 'nha-dat-360'


def positions(slug):
    data = (viewer / f'nha-dat-{slug}-chi-nha.glb').read_bytes()
    size = struct.unpack_from('<I', data, 12)[0]
    gltf = json.loads(data[20:20+size])
    result = {}
    for node in gltf['nodes']:
        if 'mesh' not in node:
            continue
        points = []
        for primitive in gltf['meshes'][node['mesh']]['primitives']:
            acc = gltf['accessors'][primitive['attributes']['POSITION']]
            view = gltf['bufferViews'][acc['bufferView']]
            assert acc['componentType'] == 5126 and 'byteStride' not in view
            offset = 28 + size + view.get('byteOffset', 0) + acc.get('byteOffset', 0)
            points.append(np.frombuffer(data, '<f4', acc['count'] * 3, offset).reshape(-1, 3))
        result[node['name']] = np.vstack(points) + node['translation']
    return result


def unique(points):
    return set(map(tuple, points.round(5)))


if __name__ == '__main__':
    original = positions('hien-tre')
    extended = positions('chai-bep')
    for key in ('Cua_trai', 'Cua_phai', 'Then_truot', 'Chop_1_L', 'Chop_1_R', 'Chop_2_L', 'Chop_2_R'):
        np.testing.assert_array_equal(original[key], extended[key], err_msg=key)
    # Only the right wall, its footing and woodpile shelter need to move.
    for key in ('Mai_thao_roi', 'Nen_dap', 'Vach_dat_va_khung'):
        p = original[key]
        if key != 'Mai_thao_roi':
            p = p[(p[:, 2] > .01) | (p[:, 0] < 2.94)]
        missing = unique(p) - unique(extended[key])
        assert not missing, (key, len(missing))
        print(key, len(unique(p)), 'shared positions')
