import importlib
import time

import bpy

from . import model_checker, operator, operator_anchors, panel
from .operator_spawn_instance import HELLO_OT_spawn_instance
from .operator_transformify import HELLO_OT_transformify

importlib.reload(operator)
importlib.reload(panel)

# Check default model on addon enable
default_data = model_checker.check_model("default")

print("Reloaded at:", time.strftime("%H:%M:%S"))

HELLO_OT_world = operator.HELLO_OT_world
HELLO_OT_refresh_hierarchy = operator.HELLO_OT_refresh_hierarchy
HELLO_OT_spawn_cube = operator.HELLO_OT_spawn_cube
HELLO_OT_boolean_difference = operator.HELLO_OT_boolean_difference
HELLO_OT_duplicate = operator.HELLO_OT_duplicate
HELLO_OT_spawn_instance = operator_spawn_instance.HELLO_OT_spawn_instance
HELLO_OT_transformify = operator_transformify.HELLO_OT_transformify
ALLSPARK_PT_panel = panel.ALLSPARK_PT_panel


bl_info = {
    "name": "AllSpark",
    "author": "Colin Watts",
    "version": (1, 0, 8),
    "blender": (3, 0, 0),
    "category": "3D View",
}

classes = (
    HELLO_OT_world,
    HELLO_OT_refresh_hierarchy,
    HELLO_OT_duplicate,
    HELLO_OT_spawn_instance,
    HELLO_OT_spawn_cube,
    HELLO_OT_boolean_difference,
    HELLO_OT_transformify,
    ALLSPARK_PT_panel,
)


def register():
    # Ensure scene property exists
    bpy.types.Scene.hierarchy_text = bpy.props.StringProperty(default="")
    for cls in classes:
        bpy.utils.register_class(cls)
        print(f"Registered: {cls.__name__}")
    print("AllSpark Addon enabled")


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
        print(f"Unregistered: {cls.__name__}")
    del bpy.types.Scene.hierarchy_text
    print("AllSpark Addon disabled")
