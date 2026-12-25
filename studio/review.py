import bpy as b
s=b.context.scene
s.render.resolution_percentage=84
s.render.use_persistent_data=True
s.cycles.samples=2
s.cycles.max_bounces=1
for i,f in enumerate([*range(1,281,4),*range(289,321,3),*range(338,369,3),*range(379,420,4),*range(435,487,4)]):
    s.frame_set(min(f,s.frame_end))
    s.render.filepath=f'//preview/{i:03}.png'
    b.ops.render.render(write_still=True)
