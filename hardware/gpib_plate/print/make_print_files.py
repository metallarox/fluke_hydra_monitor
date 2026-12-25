import cadquery as cq, trimesh, numpy as np, io
src = open(__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)), '..', 'hydra_wemos_plate.FCMacro')).read()
m = {}; exec(compile(src, 'plate', 'exec'), m)
P = m['P']; d = m['derived'](P); R = m['crect']; C = m['cyl']
plate, cover = m['make_plate'](P), m['make_cover'](P)
z1 = d['z_cover_top']
inlay = m['text_solid'](P['text'], P['text_size'], 0, 0, z1 - P['text_depth'], P['text_depth'])        # fills the engraving

# fit-test coupon: thin plate + 5 mm tongue + the two holes, printed flat (no supports)
ct = 1.6
coupon = m['union']([R(0, 0, P['plate_len'], 16, 0, ct, 3), R(0, 0, d['tl'], d['tw'], -5, 0.01, max(0.3, P['slot_r'] - P['fit_clear']))])
coupon = m['cut'](coupon, [R(0, 0, d['tl'] - 2.4, d['tw'] - 2.4, -6, ct + 1, 0.8)] + [C(s * d['hx'], 0, -1, ct + 1, P['screw_hole_d']) for s in (-1, 1)])

rx = lambda s: s.rotate(cq.Vector(0, 0, 0), cq.Vector(1, 0, 0), 180)
parts = {
    'plate':  plate.translate(cq.Vector(0, 0, P['tongue_depth'])),                 # standing on the tongue end
    'cover':  rx(cover).translate(cq.Vector(0, 0, z1)),                            # top face on the bed
    'inlay':  rx(inlay).translate(cq.Vector(0, 0, z1)),
    'coupon': rx(coupon).translate(cq.Vector(0, 0, ct)),                           # front face on the bed, tongue up
}
meshes = {}
for name, s in parts.items():
    v, f = s.tessellate(0.02, 0.1)
    mesh = trimesh.Trimesh(np.array([[p.x, p.y, p.z] for p in v]), np.array(f), process=True)
    meshes[name] = mesh
    print(f'{name:7s} watertight={mesh.is_watertight} vol={mesh.volume:8.0f} mm3 bbox={np.round(mesh.extents, 1)} zmin={mesh.bounds[0][2]:.2f}')
for name in ('plate', 'cover', 'coupon'):
    meshes[name].export(f'hydra_wemos_{name}.stl')
meshes['inlay'].export('hydra_wemos_cover_inlay_text.stl')
# 3MF: plate and cover side by side; inlay aligned with the cover (same offset)
scene = trimesh.Scene()
offs = {'plate': (-40, 0), 'cover': (40, 0), 'inlay': (40, 0)}
for name, (dx, dy) in offs.items():
    mm = meshes[name].copy(); mm.apply_translation([dx + 128, dy + 128, 0]); scene.add_geometry(mm, node_name=name, geom_name=name)
scene.export('hydra_wemos_plate_X2D.3mf')
c = meshes['coupon'].copy(); c.apply_translation([128, 128, 0]); c.export('hydra_wemos_fit_test.3mf')
