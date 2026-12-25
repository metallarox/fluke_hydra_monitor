import json, zipfile, os, subprocess, shutil, re
BBL = '/home/claude/squashfs-root/resources/profiles/BBL/filament'
def chain_keys(name):
    keys = set()
    while name:
        f = os.path.join(BBL, name + '.json')
        if not os.path.exists(f): break
        j = json.load(open(f)); keys |= set(j); name = j.get('inherits')
    return keys
fkeys = chain_keys('Bambu PLA Basic @BBL X2D 0.4 nozzle') - {'inherits', 'name', 'from', 'setting_id', 'instantiation', 'type',
                                                            'compatible_printers', 'compatible_printers_condition', 'filament_id', 'description'}
src = zipfile.ZipFile('bsout/hydra_X2D_sliced.3mf')
c = json.loads(src.read('Metadata/project_settings.config'))
n_f = 2
fixed = []
for k in sorted(fkeys):
    v = c.get(k)
    if isinstance(v, list) and len(v) == 1:
        c[k] = v * n_f; fixed.append(k)
c['filament_colour'] = ['#00AE42', '#FFFFFF']; c['filament_settings_id'] = c['filament_settings_id'][:1]*2; c['filament_map'] = ['1','2']; c['filament_nozzle_map']=['1','2']; c['extruder_nozzle_count']=['1','1']; c['extruder_nozzle_stats']=['Standard#1','Standard#1']; c['extruder_nozzle_stats_new']=['Standard#1','Standard#1']; c['filament_extruder_variant']=['Direct Drive Standard','Bowden Standard']
for k in ('filament_volume_map', 'filament_ids', 'filament_self_index', 'filament_map_2', 'filament_minimal_purge_on_wipe_tower', 'filament_extruder_compatibility', 'filament_retract_length_toolchange', 'filament_retract_restart_extra_toolchange', 'filament_is_mixed'):
    if isinstance(c.get(k), list) and len(c[k]) == 1: c[k] = c[k] * n_f; fixed.append(k)
short = [k for k, v in c.items() if isinstance(v, list) and len(v) == 1 and k.startswith('filament')]
print('filament keys in presets:', len(fkeys), '| duplicated:', len(fixed), '| still len1 filament_*:', short)
with zipfile.ZipFile('bsout/fixed.3mf', 'w', zipfile.ZIP_DEFLATED) as o:
    for info in src.infolist():
        o.writestr(info, json.dumps(c, indent=4).encode() if info.filename == 'Metadata/project_settings.config' else src.read(info.filename))
d = 'bsout_fixed'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
subprocess.run(f'timeout 900 xvfb-run -a ./bambu.sh --slice 0 --outputdir {d} --export-3mf hydra_X2D.3mf bsout/fixed.3mf > {d}.log 2>&1', shell=True)
r = json.load(open(f'{d}/result.json'))
if 'sliced_plates' not in r: print('FAIL', r['error_string']); raise SystemExit
p = r['sliced_plates'][0]
s = zipfile.ZipFile(f'{d}/hydra_X2D.3mf').read('Metadata/slice_info.config').decode()
print('OK %.0f min' % (p['total_predication'] / 60), 'changes', p['filament_change_times'], 'warn:', p.get('warning_message'),
      re.findall(r'<filament id="(\d+)"[^>]*color="([^"]+)"[^>]*used_m="([^"]+)" used_g="([^"]+)"', s))
