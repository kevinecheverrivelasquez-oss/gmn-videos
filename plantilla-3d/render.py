# Renderiza un tramo de cuadros: blender-python render.py INICIO FIN [porcentaje] [muestras]
import bpy, sys, os
a = sys.argv[1:]
bpy.ops.wm.open_mainfile(filepath=os.getcwd() + '/scene.blend')
sc = bpy.context.scene
if len(a) > 2: sc.render.resolution_percentage = int(a[2])
if len(a) > 3: sc.cycles.samples = int(a[3])
sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('GMN_HILOS', '2'))
sc.frame_start = int(a[0]); sc.frame_end = int(a[1]); sc.render.filepath = os.getcwd() + '/frames/'
sc.render.use_overwrite = False; sc.render.use_placeholder = True
bpy.ops.render.render(animation=True)
print('DONE')
