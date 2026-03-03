# operator_spawn_instance.py

import os

import bpy

from . import model_checker


class HELLO_OT_spawn_instance(bpy.types.Operator):
    bl_idname = "hello.spawn_instance"
    bl_label = "Spawn Instance"

    def execute(self, context):

        # ------------------------------------------------------------------
        # 1. Validate selection
        # ------------------------------------------------------------------
        selected = context.selected_objects
        if len(selected) != 1:
            self.report({"ERROR"}, "Select exactly one object to spawn an instance.")
            return {"CANCELLED"}

        source_obj = selected[0]

        if source_obj.get("allspark_spawned"):
            self.report({"ERROR"}, "Selected object is already part of an AllSpark instance.")
            return {"CANCELLED"}

        # ------------------------------------------------------------------
        # 2. Load model JSON
        # ------------------------------------------------------------------
        data = model_checker.check_model("default")
        if not data:
            self.report({"ERROR"}, "Failed to load default model JSON.")
            return {"CANCELLED"}

        controls = data.get("controls", [])
        if not controls:
            self.report({"ERROR"}, "No controls defined in JSON.")
            return {"CANCELLED"}

        model_name = data["model_name"]

        # ------------------------------------------------------------------
        # 3. Generate unique instance_id
        # ------------------------------------------------------------------
        existing_ids = []
        for obj in bpy.data.objects:
            if obj.get("role") == "model_root" and obj.get("model_name") == model_name:
                existing_ids.append(obj.get("instance_id"))

        next_id = 1
        while f"{next_id:03d}" in existing_ids:
            next_id += 1

        instance_id = f"{next_id:03d}"

        # ------------------------------------------------------------------
        # 4. Create root empty
        # ------------------------------------------------------------------
        root = bpy.data.objects.new(f"AllSpark_{model_name}_{instance_id}", None)
        context.collection.objects.link(root)

        root["allspark_spawned"] = True
        root["role"] = "model_root"
        root["model_name"] = model_name
        root["instance_id"] = instance_id

        # ------------------------------------------------------------------
        # 5. Create controls container empty
        # ------------------------------------------------------------------
        controls_container = bpy.data.objects.new(f"controls_{instance_id}", None)
        context.collection.objects.link(controls_container)

        controls_container.parent = root

        controls_container["allspark_spawned"] = True
        controls_container["role"] = "controls_container"
        controls_container["model_name"] = model_name
        controls_container["instance_id"] = instance_id

        # ------------------------------------------------------------------
        # 6. Duplicate selected object -> working object
        # ------------------------------------------------------------------
        working_obj = source_obj.copy()
        if source_obj.data:
            working_obj.data = source_obj.data.copy()

        working_obj.name = f"wrk_{source_obj.name}_{instance_id}"
        context.collection.objects.link(working_obj)

        working_obj.parent = root

        working_obj["allspark_spawned"] = True
        working_obj["role"] = "working_model"
        working_obj["model_name"] = model_name
        working_obj["instance_id"] = instance_id

        # Hide original source object
        source_obj.hide_set(True)

        # ------------------------------------------------------------------
        # 7. Spawn controls from .blend
        # ------------------------------------------------------------------
        blend_path = os.path.join(model_checker.BASE_MODELS_PATH, model_name, "allspark.blend")

        spawned_controls = []

        for ctrl in controls:
            src_name = ctrl["src"]
            base_name = ctrl["name"]
            target_name = f"{base_name}_{instance_id}"

            with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
                if src_name in data_from.objects:
                    data_to.objects = [src_name]
                else:
                    self.report({"ERROR"}, f"Source object not found in blend: {src_name}")
                    continue

            for obj in data_to.objects:
                if obj is None:
                    continue

                obj.name = target_name
                context.collection.objects.link(obj)

                obj.parent = controls_container

                obj["allspark_spawned"] = True
                obj["role"] = "control"
                obj["model_name"] = model_name
                obj["instance_id"] = instance_id

                spawned_controls.append(obj)

        if not spawned_controls:
            self.report({"ERROR"}, "Failed to spawn any controls.")
            return {"CANCELLED"}

        # ------------------------------------------------------------------
        # 8. Select primary control
        # ------------------------------------------------------------------
        bpy.ops.object.select_all(action="DESELECT")
        primary_control = spawned_controls[0]
        primary_control.select_set(True)
        context.view_layer.objects.active = primary_control

        self.report({"INFO"}, f"Spawned AllSpark instance {instance_id}")
        return {"FINISHED"}
