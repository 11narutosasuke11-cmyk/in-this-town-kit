"""
In This Town Kit - blocky character builder for Blender.

Makes simple blocky story characters (head, torso, arms, legs) with a face,
a walk cycle with grounded feet, an idle breathing loop and a vertical
9:16 demo scene ready for Shorts.

How to use:
  1. Open Blender (4.2 or newer).
  2. Go to the Scripting tab, open this file and press Run Script.
  3. A demo scene with two characters appears. Press Space to play.

Or from a terminal:
  blender --background --python blocky_character.py

License: MIT
"""

import math
import bpy

# ---------------------------------------------------------------- settings

LEG_LENGTH = 2.0
SWING_DEG = 30.0  # how far legs swing forward/back while walking
FPS = 30


# ---------------------------------------------------------------- helpers

def _material(name, rgb):
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name)
        mat.diffuse_color = (*rgb, 1.0)
        mat.use_nodes = True
        bsdf = mat.node_tree.nodes.get("Principled BSDF")
        if bsdf:
            bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
            bsdf.inputs["Roughness"].default_value = 0.6
    return mat


def _box(name, size, location, parent, mat):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, 0))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(scale=True)
    # small bevel so edges catch light like real blocky avatars
    bevel = obj.modifiers.new("Bevel", "BEVEL")
    bevel.width = 0.04
    bevel.segments = 2
    obj.data.materials.append(mat)
    obj.parent = parent
    obj.location = location
    return obj


def _pivot(name, location, parent):
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_size = 0.3
    bpy.context.collection.objects.link(empty)
    empty.parent = parent
    empty.location = location
    return empty


def _fcurves(obj):
    """All F-curves of an object (works with old and new Blender actions)."""
    action = obj.animation_data and obj.animation_data.action
    if action is None:
        return []
    if hasattr(action, "fcurves"):  # Blender 4.3 and older
        return list(action.fcurves)
    curves = []  # Blender 4.4+ layered actions
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                curves.extend(bag.fcurves)
    return curves


def _make_linear(obj, data_path):
    for fc in _fcurves(obj):
        if fc.data_path == data_path:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


# ---------------------------------------------------------------- character

def make_character(name="Hero", location=(0, 0, 0),
                   skin=(1.0, 0.8, 0.25), shirt=(0.1, 0.45, 0.9),
                   pants=(0.15, 0.15, 0.2)):
    """Build a blocky character. Returns a dict of its parts.

    The character faces -Y (towards the default demo camera).
    Its root sits between the feet, on the ground.
    """
    skin_m = _material(f"{name}_skin", skin)
    shirt_m = _material(f"{name}_shirt", shirt)
    pants_m = _material(f"{name}_pants", pants)
    face_m = _material("face_black", (0.02, 0.02, 0.02))

    root = _pivot(f"{name}_root", location, None)
    body = _pivot(f"{name}_body", (0, 0, 0), root)  # bobs while walking

    _box(f"{name}_torso", (2, 1, 2), (0, 0, 3), body, shirt_m)

    neck = _pivot(f"{name}_neck", (0, 0, 4), body)
    head = _box(f"{name}_head", (1.2, 1.2, 1.2), (0, 0, 0.65), neck, skin_m)
    for side in (-1, 1):
        _box(f"{name}_eye_{'L' if side > 0 else 'R'}", (0.16, 0.05, 0.28),
             (0.25 * side, -0.61, 0.1), head, face_m)
    _box(f"{name}_mouth", (0.45, 0.05, 0.08), (0, -0.61, -0.25), head, face_m)

    parts = {"root": root, "body": body, "neck": neck, "head": head}
    for side, tag in ((1, "L"), (-1, "R")):
        shoulder = _pivot(f"{name}_shoulder_{tag}", (1.5 * side, 0, 3.8), body)
        _box(f"{name}_arm_{tag}", (1, 1, 2), (0, 0, -0.8), shoulder, skin_m)
        hip = _pivot(f"{name}_hip_{tag}", (0.5 * side, 0, LEG_LENGTH), body)
        _box(f"{name}_leg_{tag}", (1, 1, LEG_LENGTH), (0, 0, -LEG_LENGTH / 2),
             hip, pants_m)
        parts[f"shoulder_{tag}"] = shoulder
        parts[f"hip_{tag}"] = hip
    return parts


# ---------------------------------------------------------------- animation

def add_walk(parts, start=1, cycles=2, frames_per_cycle=24):
    """Walk forward (towards -Y). Root speed matches the stride, so the
    planted foot stays (almost) still on the ground."""
    swing = math.radians(SWING_DEG)
    step = 2 * LEG_LENGTH * math.sin(swing)  # distance per step
    stride = 2 * step                          # distance per full cycle
    half = frames_per_cycle // 2

    for c in range(cycles + 1):
        f0 = start + c * frames_per_cycle
        for f, s in ((f0, 1), (f0 + half, -1)):
            if f > start + cycles * frames_per_cycle:
                continue
            # legs: positive X rotation swings the foot backward (+Y)
            parts["hip_L"].rotation_euler.x = swing * s
            parts["hip_R"].rotation_euler.x = -swing * s
            parts["hip_L"].keyframe_insert("rotation_euler", index=0, frame=f)
            parts["hip_R"].keyframe_insert("rotation_euler", index=0, frame=f)
            # arms swing opposite to the legs
            parts["shoulder_L"].rotation_euler.x = -swing * 0.8 * s
            parts["shoulder_R"].rotation_euler.x = swing * 0.8 * s
            parts["shoulder_L"].keyframe_insert("rotation_euler", index=0, frame=f)
            parts["shoulder_R"].keyframe_insert("rotation_euler", index=0, frame=f)

    end = start + cycles * frames_per_cycle
    settle = end + half // 2  # half a step to come to a stop

    # stop: legs and arms come together over half a step
    for k in ("hip_L", "hip_R", "shoulder_L", "shoulder_R"):
        parts[k].rotation_euler.x = 0.0
        parts[k].keyframe_insert("rotation_euler", index=0, frame=settle)

    # root moves at constant speed, including the last half step
    root = parts["root"]
    y0 = root.location.y
    root.keyframe_insert("location", index=1, frame=start)
    root.location.y = y0 - stride * cycles
    root.keyframe_insert("location", index=1, frame=end)
    root.location.y = y0 - stride * cycles - step / 2
    root.keyframe_insert("location", index=1, frame=settle)

    # constant root speed + linear leg swing = the planted foot stays put
    _make_linear(root, "location")
    _make_linear(parts["hip_L"], "rotation_euler")
    _make_linear(parts["hip_R"], "rotation_euler")

    # body height follows the leg angle exactly, so feet never sink
    # into the ground or float above it
    hip_curve = next(fc for fc in _fcurves(parts["hip_L"])
                     if fc.data_path == "rotation_euler")
    for f in list(range(start, settle, 2)) + [settle]:
        angle = hip_curve.evaluate(f)
        parts["body"].location.z = -LEG_LENGTH * (1 - math.cos(angle))
        parts["body"].keyframe_insert("location", index=2, frame=f)
    return settle


def add_idle(parts, start, end, period=48):
    """Small breathing and head movement so a standing character looks alive."""
    f, up = start, True
    base_z = parts["neck"].location.z
    while f <= end:
        # head and arms rise a little on each breath; feet stay on the ground
        parts["neck"].location.z = base_z + (0.04 if up else 0.0)
        parts["neck"].keyframe_insert("location", index=2, frame=f)
        for tag, side in (("L", 1), ("R", -1)):
            parts[f"shoulder_{tag}"].rotation_euler.y = math.radians(3 * side if up else 0)
            parts[f"shoulder_{tag}"].keyframe_insert("rotation_euler", index=1, frame=f)
        parts["neck"].rotation_euler.z = math.radians(4 if up else -4)
        parts["neck"].keyframe_insert("rotation_euler", index=2, frame=f)
        f += period // 2
        up = not up


# ---------------------------------------------------------------- demo scene

def build_demo_scene():
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)

    scene = bpy.context.scene
    scene.render.resolution_x = 1080
    scene.render.resolution_y = 1920
    scene.render.fps = FPS

    # light blue sky
    if scene.world is None:
        scene.world = bpy.data.worlds.new("World")
    scene.world.color = (0.45, 0.7, 1.0)
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes.get("Background")
    if bg:
        bg.inputs["Color"].default_value = (0.45, 0.7, 1.0, 1.0)

    # ground and a few town buildings
    bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0))
    bpy.context.active_object.data.materials.append(
        _material("ground", (0.25, 0.6, 0.25)))
    for i, (x, y, h, rgb) in enumerate([(-7, 6, 6, (0.8, 0.4, 0.3)),
                                        (0, 9, 9, (0.85, 0.85, 0.8)),
                                        (7, 6, 5, (0.4, 0.5, 0.8))]):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, h / 2))
        b = bpy.context.active_object
        b.name = f"building_{i}"
        b.scale = (5, 5, h)
        b.data.materials.append(_material(f"building_{i}", rgb))

    hero = make_character("Hero", (-2, 6, 0))
    end = add_walk(hero, start=1, cycles=2)
    add_idle(hero, end, end + 48)

    friend = make_character("Friend", (2.5, -2, 0), skin=(0.55, 0.38, 0.25),
                            shirt=(0.9, 0.2, 0.25), pants=(0.2, 0.25, 0.5))
    add_idle(friend, 1, end + 48)

    bpy.ops.object.light_add(type="SUN", location=(5, -5, 10))
    sun = bpy.context.active_object
    sun.data.energy = 3.5
    sun.rotation_euler = (math.radians(50), 0, math.radians(30))

    bpy.ops.object.camera_add(location=(0, -16, 4.5),
                              rotation=(math.radians(85), 0, 0))
    cam = bpy.context.active_object
    cam.data.lens = 28
    scene.camera = cam

    scene.frame_start = 1
    scene.frame_end = end + 48
    return scene


if __name__ == "__main__":
    build_demo_scene()
