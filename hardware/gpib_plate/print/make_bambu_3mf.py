"""One 3MF for Bambu Studio: plate (green), cover (white) with the callsign inlay (green).
Filament 1 = green PLA, filament 2 = white PLA. Tree supports, build plate only, on the plate."""
import zipfile, trimesh, numpy as np
GREEN, WHITE = '#00AE42', '#FFFFFF'
plate = trimesh.load('hydra_wemos_plate.stl')
cover = trimesh.load('hydra_wemos_cover.stl')
inlay = trimesh.load('hydra_wemos_cover_inlay_text.stl')
for mm in (plate, cover, inlay):
    mm.merge_vertices()

def mesh_xml(oid, mesh, name, pindex):
    v = '\n'.join(f'<vertex x="{a:.4f}" y="{b:.4f}" z="{c:.4f}"/>' for a, b, c in mesh.vertices)
    t = '\n'.join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in mesh.faces)
    return (f'<object id="{oid}" type="model" name="{name}" pid="1" pindex="{pindex}">'
            f'<mesh><vertices>\n{v}\n</vertices><triangles>\n{t}\n</triangles></mesh></object>')

# bed centre of a 256 mm plate; parts side by side along X
cx, cy = 128, 128
pos = {'plate': (cx - 38, cy), 'cover': (cx + 38, cy)}
model = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<model unit="millimeter" xml:lang="en-US" xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
         'xmlns:m="http://schemas.microsoft.com/3dmanufacturing/material/2015/02">',
         '<metadata name="Title">Hydra Web GPIB plate · IV3HGA</metadata>',
         '<metadata name="Designer">Elia Parussini</metadata>',
         '<resources>',
         f'<m:basematerials id="1"><m:base name="PLA green" displaycolor="{GREEN}FF"/><m:base name="PLA white" displaycolor="{WHITE}FF"/></m:basematerials>',
         mesh_xml(2, plate, 'plate', 0), mesh_xml(3, cover, 'cover', 1), mesh_xml(4, inlay, 'IV3HGA inlay', 0),
         '<object id="10" type="model" name="Hydra plate (green)"><components><component objectid="2"/></components></object>',
         '<object id="11" type="model" name="Hydra cover (white + green text)"><components>'
         '<component objectid="3"/><component objectid="4"/></components></object>',
         '</resources><build>',
         f'<item objectid="10" transform="1 0 0 0 1 0 0 0 1 {pos["plate"][0]} {pos["plate"][1]} 0" printable="1"/>',
         f'<item objectid="11" transform="1 0 0 0 1 0 0 0 1 {pos["cover"][0]} {pos["cover"][1]} 0" printable="1"/>',
         '</build></model>']
config = f'''<?xml version="1.0" encoding="UTF-8"?>
<config>
  <object id="10">
    <metadata key="name" value="Hydra plate (green)"/>
    <metadata key="extruder" value="1"/>
    <metadata key="enable_support" value="1"/>
    <metadata key="support_type" value="tree(auto)"/>
    <metadata key="support_on_build_plate_only" value="1"/>
    <part id="2" subtype="normal_part">
      <metadata key="name" value="plate"/>
      <metadata key="extruder" value="1"/>
    </part>
  </object>
  <object id="11">
    <metadata key="name" value="Hydra cover (white + green text)"/>
    <metadata key="extruder" value="2"/>
    <metadata key="enable_support" value="1"/>
    <metadata key="support_type" value="tree(auto)"/>
    <metadata key="support_on_build_plate_only" value="1"/>
    <part id="3" subtype="normal_part">
      <metadata key="name" value="cover"/>
      <metadata key="extruder" value="2"/>
    </part>
    <part id="4" subtype="normal_part">
      <metadata key="name" value="IV3HGA inlay"/>
      <metadata key="extruder" value="1"/>
    </part>
  </object>
  <plate>
    <metadata key="plater_id" value="1"/>
    <metadata key="plater_name" value="Hydra Web plate"/>
    <model_instance><metadata key="object_id" value="10"/><metadata key="instance_id" value="0"/></model_instance>
    <model_instance><metadata key="object_id" value="11"/><metadata key="instance_id" value="0"/></model_instance>
  </plate>
</config>
'''
ct = ('<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/>'
      '<Default Extension="config" ContentType="text/xml"/></Types>')
rels = ('<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Target="/3D/3dmodel.model" Id="rel0" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
out = 'hydra_wemos_X2D_verde_bianco.3mf'
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml', ct)
    z.writestr('_rels/.rels', rels)
    z.writestr('3D/3dmodel.model', '\n'.join(model))
    z.writestr('Metadata/model_settings.config', config)
    # filament colours: without them Bambu Studio collapses the project to one filament
    import json
    z.writestr('Metadata/project_settings.config', json.dumps({
        'filament_colour': [GREEN, WHITE], 'filament_type': ['PLA', 'PLA']}, indent=4))
print('written', out)
