"""Pure-Python contract checks for the procedural Blender starter scene."""

REQUIRED_BONES = {
    "root", "spine", "head",
    "upper_arm.L", "forearm.L", "upper_arm.R", "forearm.R",
    "thigh.L", "shin.L", "thigh.R", "shin.R",
}


def validate_character_contract(
    bone_names, shape_key_names, has_camera, area_light_count
):
    """Return actionable errors when required starter-scene parts are missing."""
    bones = set(bone_names)
    keys = set(shape_key_names)
    errors = []
    missing_bones = sorted(REQUIRED_BONES - bones)
    if missing_bones:
        errors.append("Missing armature bones: " + ", ".join(missing_bones))
    if "MouthOpen" not in keys:
        errors.append("Missing MouthOpen shape key")
    if not has_camera:
        errors.append("Missing active camera")
    if area_light_count < 1:
        errors.append("At least one AREA light is required")
    return errors
