import bpy

class ALLSPARK_PT_panel(bpy.types.Panel):
    bl_label = "AllSpark"
    bl_idname = "ALLSPARK_PT_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "AllSpark"

    # Only display if in object mode, not edit mode
    @classmethod
    def poll(cls, context):
        return context.mode == 'OBJECT'

    def draw(self, context):
        layout = self.layout
        scene = context.scene

        # First button: Say Hello
        layout.operator("hello.world")

        # Second button: Refresh hierarchy
        layout.operator("hello.refresh_hierarchy")

        # Display hierarchy text if it exists
        if hasattr(scene, "hierarchy_text"):
            for line in scene.hierarchy_text.splitlines():
                layout.label(text=line)
        
        # Third button: Duplicate selected
        layout.operator("hello.duplicate")

        # Spawn cube
        layout.separator()
        layout.operator("hello.spawn_cube", icon='MESH_CUBE')
        layout.operator("hello.boolean_difference", icon='MOD_BOOLEAN')
