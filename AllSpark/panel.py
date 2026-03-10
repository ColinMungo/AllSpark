import bpy

# Import new operator


class ALLSPARK_PT_panel(bpy.types.Panel):
    bl_label = "AllSpark"
    bl_idname = "ALLSPARK_PT_panel"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "AllSpark"

    # Only display if in object mode, not edit mode
    @classmethod
    def poll(cls, context):
        return context.mode == "OBJECT"

    def draw(self, context):
        layout = self.layout
        scene = context.scene

        # First button: Say Hello
        layout.operator("hello.world")

        # Spawn instance from control section in model JSON
        layout.operator("hello.spawn_instance", text="Spawn Instance")

        # DEBUG - seems to be greying out and disabling all buttons
        # Transformify Button
        selected = context.active_object
        enable_transformify = False

        if selected:
            obj = selected
            while obj:
                if obj.get("role") == "model_root":
                    enable_transformify = True
                    break
                obj = obj.parent

        row = layout.row()
        row.enabled = enable_transformify
        row.operator("hello.transformify", text="Transformify")
