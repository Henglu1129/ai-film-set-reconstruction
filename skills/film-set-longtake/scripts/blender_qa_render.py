"""In Blender, set FILM_QA_DIR plus optional FILM_QA_* settings below.
Use the effective film aperture in the scene, with no baked letterboxing.
For retimed/VFR sources supply FILM_QA_FRAMES from the explicit frame map.
"""
import bpy
from pathlib import Path
from mathutils import Vector

scene = bpy.context.scene
render = scene.render
cam = bpy.data.objects["CHK_FilmCam"]
out = Path(globals()["FILM_QA_DIR"]).expanduser()
offset = globals().get("FILM_QA_FIRST", scene.frame_start)
n = scene.frame_end - offset + 1
fps = render.fps / render.fps_base
if n <= 0 or fps <= 0:
    raise ValueError("Invalid film timebase")
seconds = range(int((n - 1) / fps) + 1)
default = {round(t * fps) for t in seconds} | {0, n - 1}
frames = set(globals().get("FILM_QA_FRAMES", default))
frames.update(globals().get("FILM_QA_EXTRA", ()))
if not frames or any(not isinstance(f, int) or not 0 <= f < n for f in frames):
    raise ValueError("Check zero-based film frames and scene offset")
out.mkdir(parents=True, exist_ok=True)
if any((out / f"chk_{f:05d}.jpg").exists() for f in frames):
    raise FileExistsError("Use a fresh QA directory")
hide = globals().get("FILM_QA_HIDE", ("RIG_", "E_CREW", "M_CREW", "R_CREW", "R_PP", "FX_paper"))
old_hidden = [(o, o.hide_render) for o in scene.objects]
old = [(obj, k, getattr(obj, k)) for obj, fields in [
    (scene, ("camera",)), (render, ("filepath", "resolution_x", "resolution_y",
      "resolution_percentage", "use_file_extension")),
    (render.image_settings, ("file_format", "color_mode"))] for k in fields]
current, subframe = scene.frame_current, scene.frame_subframe
try:
    render.resolution_x, render.resolution_y = globals().get(
        "FILM_QA_SIZE", (render.resolution_x, render.resolution_y))
    render.resolution_percentage = 100
    render.use_file_extension = True
    render.image_settings.file_format = "JPEG"
    render.image_settings.color_mode = "RGB"
    for f in sorted(frames):
        scene.frame_set(offset + f)
        scene.camera = cam
        for o, _ in old_hidden:
            if o != cam and o.name.startswith(tuple(hide)):
                o.hide_render = True
        if globals().get("FILM_QA_CAR"):
            car, inside = (bpy.data.objects[name] for name in FILM_QA_CAR)
            eye = car.matrix_world.inverted() @ cam.matrix_world.translation
            bounds = list(zip(*(Vector(v) for v in car.bound_box)))
            car.hide_render = all(min(axis) <= x <= max(axis) for x, axis in zip(eye, bounds))
            inside.hide_render = not car.hide_render
        # Optional scene-specific cutaway; preserve the actual film occluders.
        if callable(globals().get("FILM_QA_PREPARE")):
            FILM_QA_PREPARE(f, cam)
        render.filepath = str(out / f"chk_{f:05d}.jpg")
        if 'FINISHED' not in bpy.ops.render.render(write_still=True):
            raise RuntimeError(f"Film QA render failed at {f}")
finally:
    scene.frame_set(current, subframe=subframe)
    for obj, key, value in old:
        setattr(obj, key, value)
    for o, was_hidden in old_hidden:
        o.hide_render = was_hidden
