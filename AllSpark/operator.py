import os
import bpy
import time

print("operator.py executed at:", time.strftime("%H:%M:%S"))

class HELLO_OT_world(bpy.types.Operator):
    bl_idname = "hello.world"
    bl_label = "Say Hello"

    def execute(self, context):
        print("HELLO_OT_world.execute() called")
        self.report({'INFO'}, "Hello from Blender!")
        return {'FINISHED'}

# Operator to refresh the hierarchy
class HELLO_OT_refresh_hierarchy(bpy.types.Operator):
    bl_idname = "hello.refresh_hierarchy"
    bl_label = "Refresh Hierarchy"

    def execute(self, context):
        scene = context.scene
        # Build a simple hierarchy string
        hierarchy = ""
        for obj in scene.collection.all_objects:
            indent = "  " * obj.name.count(".")  # crude nesting hint
            hierarchy += f"{indent}- {obj.name}\n"
        # Store in scene custom property
        scene.hierarchy_text = hierarchy
        return {'FINISHED'}

# --- New operator: Duplicate selected ---
class HELLO_OT_duplicate(bpy.types.Operator):
    bl_idname = "hello.duplicate"
    bl_label = "Duplicate Selected"

    def execute(self, context):
        selected = context.selected_objects
        if not selected:
            self.report({'ERROR'}, "No objects selected to duplicate")
            return {'CANCELLED'}
        
        # Duplicate selected objects
        for obj in selected:
            obj_copy = obj.copy()
            obj_copy.data = obj.data.copy() if obj.data else None
            context.collection.objects.link(obj_copy)
            print(f"Duplicated: {obj.name} -> {obj_copy.name}")
        
        self.report({'INFO'}, f"Duplicated {len(selected)} object(s)")
        return {'FINISHED'}

# --- Spawns test cube from external .blend file ---    
class HELLO_OT_spawn_cube(bpy.types.Operator):
    bl_idname = "hello.spawn_cube"
    bl_label = "Spawn Cube"
    bl_description = "Spawn a cube from add-on assets"

    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT'

    def execute(self, context):
        addon_dir = os.path.dirname(__file__)
        asset_path = os.path.join(addon_dir, "assets", "spawned_assets.blend")

        if not os.path.exists(asset_path):
            self.report({'ERROR'}, "Asset file not found")
            return {'CANCELLED'}

        object_name = "SpawnedCube"

        # Avoid duplicate names
        if object_name in bpy.data.objects:
            self.report({'WARNING'}, "SpawnedCube already exists")
            return {'CANCELLED'}

        # Append the object
        with bpy.data.libraries.load(asset_path, link=False) as (data_from, data_to):
            if object_name not in data_from.objects:
                self.report({'ERROR'}, "SpawnedCube not found in asset file")
                return {'CANCELLED'}
            data_to.objects = [object_name]

        obj = data_to.objects[0]
        context.collection.objects.link(obj)

        # Position at 3D cursor
        obj.location = context.scene.cursor.location

        self.report({'INFO'}, "SpawnedCube appended")
        return {'FINISHED'}
    
# --- Add a boolean difference modifier using the original object 
class HELLO_OT_boolean_difference(bpy.types.Operator):
    bl_idname = "hello.boolean_difference"
    bl_label = "Boolean Difference"
    bl_description = "Subtract SpawnedCube from the active object"

    @classmethod
    def poll(cls, context):
        return (
            context.mode == 'OBJECT'
            and context.active_object is not None
        )

    def execute(self, context):
        target = context.active_object
        cutter = bpy.data.objects.get("SpawnedCube")

        if cutter is None:
            self.report({'ERROR'}, "SpawnedCube not found")
            return {'CANCELLED'}

        if target.type != 'MESH' or cutter.type != 'MESH':
            self.report({'ERROR'}, "Both objects must be meshes")
            return {'CANCELLED'}

        # Create boolean modifier
        mod = target.modifiers.new(
            name="AllSpark_Boolean",
            type='BOOLEAN'
        )
        mod.operation = 'DIFFERENCE'
        mod.object = cutter
        mod.solver = 'EXACT'

        # Hide the cutter (non-destructive)
        cutter.hide_set(True)
        cutter.hide_render = True

        self.report({'INFO'}, "Boolean difference applied")
        return {'FINISHED'}