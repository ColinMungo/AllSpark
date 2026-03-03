# operator_generate_controls.py
import os

import bpy

from . import model_checker


class HELLO_OT_generate_controls(bpy.types.Operator):
    bl_idname = "hello.generate_controls"
    bl_label = "Generate Controls"

    def execute(self, context):
        # Load the default model JSON
        data = model_checker.check_model("default")
        if not data:
            self.report({"ERROR"}, "Failed to load default model JSON")
            return {"CANCELLED"}

        controls = data.get("controls", [])
        if not controls:
            self.report({"WARNING"}, "No controls defined in JSON")
            return {"CANCELLED"}

        # Path to the .blend file containing the assets
        blend_path = os.path.join(model_checker.BASE_MODELS_PATH, "default", "allspark.blend")
        for ctrl in controls:
            src_name = ctrl["src"]
            target_name = ctrl["name"]

            # Skip if object already exists
            if target_name in bpy.data.objects:
                self.report({"INFO"}, f"{target_name} already exists")
                continue

            # Append the object from the .blend file
            with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
                if src_name in data_from.objects:
                    data_to.objects = [src_name]
                else:
                    self.report({"ERROR"}, f"Source object not found in blend: {src_name}")
                    continue

            # Link the appended object to the scene
            for obj in data_to.objects:
                if obj is not None:
                    bpy.context.collection.objects.link(obj)
                    obj.name = target_name

                    # Tag for easy identification
                    obj["allspark_spawned"] = True
                    obj["role"] = "control"
                    obj["model_name"] = "default"

                    print(f"Spawned control: {target_name}")

        return {"FINISHED"}
