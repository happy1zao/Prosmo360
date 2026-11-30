# 在 capability.json 中为全景 8K(1X1_4K) 追加 P60 档位
import json, shutil
P = '/system/etc/capability.json'
shutil.copy(P, '/data/local/tmp/cap_before_8k60.json')
d = json.load(open(P))
hits = 0
def scan(node):
    global hits
    if isinstance(node, dict):
        if node.get('topic_id') == 'DJI_CAMCAP_V_FORMAT':
            uc = node.get('usecase') or []
            uc = uc if isinstance(uc, list) else [uc]
            if any('video_pano' in str(u) for u in uc) and 'version1' in node:
                vf = node['version1'].get('video_formats', [])
                if any(v.get('resolution') == 'PROTO_CAMERA_VIDEO_RESOLUTION_1X1_4K'
                       and v.get('frame_rate') == 'DUSS_MSG_V_FRAMERATE_P60' for v in vf):
                    print('already has P60, skip'); return
                idx = None
                for i, v in enumerate(vf):
                    if v.get('resolution') == 'PROTO_CAMERA_VIDEO_RESOLUTION_1X1_4K':
                        idx = i
                if idx is None:
                    print('no 1X1_4K found'); return
                vf.insert(idx + 1, {"resolution": "PROTO_CAMERA_VIDEO_RESOLUTION_1X1_4K",
                                    "frame_rate": "DUSS_MSG_V_FRAMERATE_P60",
                                    "fov_type": "DUSS_MSG_V_FOV_NONE"})
                node['version1']['num'] = len(vf)
                hits += 1
                print('patched pano node, num=%d' % len(vf))
        for v in node.values(): scan(v)
    elif isinstance(node, list):
        for v in node: scan(v)
scan(d)
if hits:
    json.dump(d, open(P, 'w'), ensure_ascii=False, indent=4)
    print('written')
else:
    print('nothing changed')
