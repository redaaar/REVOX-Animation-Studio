import unittest
from pathlib import Path

from blender.scene_contract import REQUIRED_BONES, validate_character_contract


class CharacterSceneContractTests(unittest.TestCase):
    def test_blender_script_adds_its_directory_before_local_import(self):
        source = (Path(__file__).parents[1] / "blender" / "create_character.py").read_text()
        path_setup = "sys.path.insert(0, str(Path(__file__).resolve().parent))"
        self.assertIn(path_setup, source)
        self.assertLess(source.index(path_setup), source.index("from scene_contract import"))

    def test_mouth_shape_key_is_read_from_the_mouth_mesh_only(self):
        source = (Path(__file__).parents[1] / "blender" / "create_character.py").read_text()
        self.assertIn('mouth_obj = bpy.data.objects.get("Mouth")', source)
        self.assertIn("mouth_obj.data.shape_keys.key_blocks", source)
        self.assertNotIn("for obj in bpy.data.objects:", source)

    def test_mouth_idle_animation_keys_the_shape_key_value(self):
        source = (Path(__file__).parents[1] / "blender" / "create_character.py").read_text()
        self.assertIn('mouth_key = mouth.data.shape_keys.key_blocks["MouthOpen"]', source)
        self.assertIn('mouth_key.keyframe_insert(data_path="value", frame=frame)', source)
        self.assertIn("(12, 0.12)", source)
        self.assertIn("(24, 0.0)", source)

    def test_complete_starter_scene_passes(self):
        errors = validate_character_contract(
            REQUIRED_BONES, {"Basis", "MouthOpen"}, True, 2
        )
        self.assertEqual(errors, [])

    def test_reports_missing_rig_and_face_controls(self):
        errors = validate_character_contract(
            {"root", "head"}, {"Basis"}, False, 0
        )
        self.assertTrue(any("Missing armature bones" in item for item in errors))
        self.assertIn("Missing MouthOpen shape key", errors)
        self.assertIn("Missing active camera", errors)
        self.assertIn("At least one AREA light is required", errors)

    def test_accepts_one_area_light(self):
        errors = validate_character_contract(
            REQUIRED_BONES, {"MouthOpen"}, True, 1
        )
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
