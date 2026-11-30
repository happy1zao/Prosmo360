# 修改 gst_frwk_sp.json：8K48/50 补 dual_ltm；克隆 8K60 组
import json, shutil, copy
P = '/system/etc/gst_frwk_sp.json'
shutil.copy(P, '/data/local/tmp/gst_before.json')
d = json.load(open(P))
groups = d['stream_profile']['video_stream_groups']
idx = {g['group_id']: g for g in groups}
log = []
for gid in ('video_3840x3840_4795_video_pano', 'video_3840x3840_5000_video_pano'):
    g = idx.get(gid)
    if g and 'dual_ltm_enable' not in g['group_param']:
        g['group_param']['dual_ltm_enable'] = 'on'
        log.append('ltm on %s' % gid)
if 'video_3840x3840_5994_video_pano' not in idx:
    src = idx['video_3840x3840_5000_video_pano']
    new = copy.deepcopy(src)
    new['group_id'] = 'video_3840x3840_5994_video_pano'
    for s in new['stream_param']:
        if s['type'] == 'main_stream_info':
            s['fps'] = 60
    new['group_param']['dual_ltm_enable'] = 'on'
    groups.append(new)
    log.append('clone 8k60 group')
json.dump(d, open(P, 'w'), ensure_ascii=False, separators=(',', ':'))
print('; '.join(log))
print('groups now', len(groups))
