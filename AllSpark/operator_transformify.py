# Blender Python API
# JSON
# Filesystem
import os

# Handles regex
import re

import bpy

from . import model_checker
from .operator_anchors import get_anchor, get_world_bounds, handle_align_operation


class HELLO_OT_transformify(bpy.types.Operator):
    bl_idname: str = "hello.transformify"
    bl_label: str = "Transformify"

    def execute(self, context):
        selected = context.active_object
        if not selected:
            self.report({"ERROR"}, "No object selected")
            return {"CANCELLED"}

        # --- Step 1: Find model root ---
        obj = selected
        model_root = None
        while obj:
            if obj.get("role") == "model_root":
                model_root = obj
                break
            obj = obj.parent

        if not model_root:
            self.report({"ERROR"}, "Selected object is not part of a model root")
            return {"CANCELLED"}

        print(f"Transformify operating on model root: {model_root.name}")

        # --- Step 2: Gather control objects ---
        controls = [child for child in model_root.children_recursive if child.get("role") == "control"]
        if not controls:
            self.report({"WARNING"}, "No control objects found under model root")
            return {"CANCELLED"}

        # --- Step 3: Create output empty ---
        output_empty_name = f"Transformify_Output_{model_root.name}"
        output_empty = bpy.data.objects.new(output_empty_name, None)
        bpy.context.collection.objects.link(output_empty)

        duplicated_controls = []

        # --- Step 4: Duplicate and apply transforms ---
        for ctrl in controls:
            dup = ctrl.copy()
            dup.data = ctrl.data.copy() if ctrl.data else None
            bpy.context.collection.objects.link(dup)
            dup.parent = output_empty

            # Assign deterministic name
            # dup.name = f"{ctrl.name}_Working"
            # dup["spawn_name"] = dup.name  # optional property for reference

            # Strip trailing _### from the original name
            base_name = re.sub(r"_\d+$", "", ctrl.name)

            # Assign deterministic name
            dup.name = f"{base_name}_Working"
            dup["spawn_name"] = dup.name  # optional property for reference

            # Deselect all first
            bpy.ops.object.select_all(action="DESELECT")

            # Select only the duplicate
            dup.select_set(True)
            context.view_layer.objects.active = dup

            # Apply transforms safely
            bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)

            # Tag as Transformify duplicate
            dup["allspark_spawned"] = True
            dup["role"] = "control_copy"
            dup["model_name"] = model_root.get("model_name", "unknown")

            duplicated_controls.append(dup)
            print(f"Duplicated and applied transforms: {dup.name}")

        # Optionally select the duplicates and empty
        bpy.ops.object.select_all(action="DESELECT")
        for dup in duplicated_controls:
            dup.select_set(True)
        output_empty.select_set(True)
        context.view_layer.objects.active = output_empty

        # --- Step 5: Process JSON operations (spawn objects) ---
        model_name = model_root.get("model_name", "default")
        data = model_checker.check_model(model_name)
        if data:
            operations = data.get("operations", [])
            blend_path = os.path.join(model_checker.BASE_MODELS_PATH, model_name, "allspark.blend")

            # json Operations
            for op in operations:
                # Spawn operation
                if op.get("type") == "spawn":
                    src_name = op.get("src")
                    target_name = op.get("name", src_name)

                    # Append the object from .blend
                    with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
                        if src_name in data_from.objects:
                            data_to.objects = [src_name]
                        else:
                            self.report({"ERROR"}, f"Source object not found in blend: {src_name}")
                            continue

                    # Link the object to the scene and parent under output_empty
                    for obj in data_to.objects:
                        if obj is not None:
                            bpy.context.collection.objects.link(obj)
                            obj.name = target_name
                            obj.parent = output_empty

                            # Tag as spawned tool
                            obj["allspark_spawned"] = True
                            obj["role"] = "spawned_tool"
                            obj["model_name"] = model_name

                            print(f"Spawned object from JSON: {target_name}")
                # Delete operation
                elif op.get("type") == "delete":
                    # Expects a list
                    targets: list[str] = op.get("targets", [])

                    for obj_name in targets:
                        obj = bpy.data.objects.get(obj_name)
                        if obj:
                            bpy.data.objects.remove(obj, do_unlink=True)
                            print(f"Deleted object: {obj_name}")
                        else:
                            print(f"Delete failed, object not found: {obj_name}")
                # Transform
                elif op.get("type") == "transform":
                    print("\n--- TRANSFORM OPERATION DETECTED ---")

                    targets = op.get("targets", [])

                    for target_name in targets:
                        target = bpy.data.objects.get(target_name)

                        if target is None:
                            print(f"Target not found: {target_name}")
                            continue

                        bounds = get_world_bounds(target)

                        # print(f"\nWorld bounds for {target.name}:")
                        # print(bounds)

                        print("Top anchor:", get_anchor(target, "+Z"))
                        print("Bottom anchor:", get_anchor(target, "-Z"))
                        print("Center:", get_anchor(target, "center"))

                    print("------------------------------------\n")

                    # Alignment operation - calls separate function
                    # from operator_anchors.py
                    if op.get("mode") == "align":
                        handle_align_operation(op)

        return {"FINISHED"}
