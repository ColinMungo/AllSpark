import bpy
from mathutils import Vector


def get_evaluated_object(obj):
    # Gets 'evaluated' object - after modifiers etc. have been applied.
    depsgraph = bpy.context.evaluated_depsgraph_get()
    return obj.evaluated_get(depsgraph)


def get_world_bounds(obj):
    # Returns world-space bounding box limits for an object.
    eval_obj = get_evaluated_object(obj)

    # Convert local bounding box corners to world space
    world_corners = [eval_obj.matrix_world @ Vector(corner) for corner in eval_obj.bound_box]

    min_x = min(v.x for v in world_corners)
    max_x = max(v.x for v in world_corners)
    min_y = min(v.y for v in world_corners)
    max_y = max(v.y for v in world_corners)
    min_z = min(v.z for v in world_corners)
    max_z = max(v.z for v in world_corners)

    # Return all

    return {
        "min_x": min_x,
        "max_x": max_x,
        "min_y": min_y,
        "max_y": max_y,
        "min_z": min_z,
        "max_z": max_z,
    }


def get_anchor(obj: bpy.types.Object, anchor_name: str):

    # Gets the center or bounds of an object in world space.
    # From this we can compute relative transforms and alignments.
    # Permitted anchor_names:
    # "+X", "-X", "+Y", "-Y", "+Z", "-Z",
    # "center_x", "center_y", "center_z", "center"
    # Anchors can be expanded later.

    bounds = get_world_bounds(obj)

    # Single-axis anchors return float
    # X axis
    if anchor_name == "+X":
        return bounds["max_x"]
    elif anchor_name == "-X":
        return bounds["min_x"]
    elif anchor_name == "center_x":
        return (bounds["min_x"] + bounds["max_x"]) / 2

    # Y axis
    elif anchor_name == "+Y":
        return bounds["max_y"]
    elif anchor_name == "-Y":
        return bounds["min_y"]
    elif anchor_name == "center_y":
        return (bounds["min_y"] + bounds["max_y"]) / 2

    # Z axis
    elif anchor_name == "+Z":
        return bounds["max_z"]
    elif anchor_name == "-Z":
        return bounds["min_z"]
    elif anchor_name == "center_z":
        return (bounds["min_z"] + bounds["max_z"]) / 2

    # Full center returns Vector
    elif anchor_name == "center":
        return Vector(
            (
                (bounds["min_x"] + bounds["max_x"]) / 2,
                (bounds["min_y"] + bounds["max_y"]) / 2,
                (bounds["min_z"] + bounds["max_z"]) / 2,
            )
        )

    else:
        raise ValueError(f"Unknown anchor: {anchor_name}")

from .operator_anchors import get_anchor

def handle_align_operation(op):
    # Handles a transform alignment operation.
    # Moves the target object so that its specified anchor
    # aligns with the reference object's specified anchor.
    # Updated - handle offsets.

    target_name = op.get("target")
    reference_name = op.get("reference")
    target_anchor = op.get("target_anchor")
    reference_anchor = op.get("reference_anchor")

    # Get the offset(s) for this alignment operation
    offsets = op.get("offset", [])

    # Normalize to a list if it’s a single dict (so sequential processing works)
    if isinstance(offsets, dict):
        offsets = [offsets]

    print("Number of offsets:", len(offsets))

    # Iterate over offsets
    for offset in offsets:
        
        print("Offset item:", offset)

        # Offset dimension
        offset_dimension = offset.get("dimension").upper()

        if "X" in offset_dimension:
            dimension = "X"
        elif "Y" in offset_dimension:
            dimension = "Y"
        elif "Z" in offset_dimension:
            dimension = "Z"
        else:
            print(f"[Align] Could not determine dimension from: {offset_dimension}")
            return
        # DEBUG
        print(f"[Align] Offset dimension {offset_dimension} resolved successfully to {dimension}")

        # Offset reference (object or BlenderUnits)
        if offset.get("reference") == "BlenderUnits":
            print("Using Blender Units.")

            # Get offset factor - value, not factor if BU
            offset_value = (float(offset.get("value")))

            # Build world_offsets single-element dict so can use same logic
            axis_lower = dimension.lower()  # "x", "y", or "z"
            world_offsets = {axis_lower: offset_value}

        # Expect an object
        else:
            print("Using reference object: ", offset.get("reference"))

            # Resolve reference object
            # Gets the text of the name as in JSON
            offset_ref_name = offset.get("reference")

            # Gets the actual object
            offsetObject = bpy.data.objects.get(offset_ref_name)

            # Get offset factor
            offset_value = (float(offset.get("factor")))

            # Calculate world offsets - dimensions * value
            # Returns a dict
            dimensions = get_dimensions(offsetObject)

            # Build world_offsets dict from dimensions dict
            world_offsets = {
                axis: value * offset_value
                for axis, value in dimensions.items()
            }

            # No object?
            if offsetObject is None:
                print(f"[Align] Offset reference object not found: {target_name}")
                return
            
            # Output to console
            print("[Align] World offsets calculated:")
            for axis, offset in world_offsets.items():
                print(f"  {axis}: {offset}")

            # Perform offset translation
            # Using axis_map to index location. Elegant - Blender vectors are x0 y1 z2
            axis_map = {"x": 0, "y": 1, "z": 2}
            # Use upper case
            offsetObject.location[axis_map[axis]] += world_offsets[axis]
            print(f"[Align] Offset translated object {offset_ref_name} along {axis} axis by {world_offsets[axis]}")
        
        #Output offset_value
        print(f"[Align] Offset value: {offset_value}")

    # Resolve objects
    target = bpy.data.objects.get(target_name)
    reference = bpy.data.objects.get(reference_name)

    if target is None:
        print(f"[Align] Target object not found: {target_name}")
        return

    if reference is None:
        print(f"[Align] Reference object not found: {reference_name}")
        return

    # Get anchor values (floats)
    try:
        target_value = get_anchor(target, target_anchor)
        reference_value = get_anchor(reference, reference_anchor)
    except Exception as e:
        print(f"[Align] Anchor error: {e}")
        return

    # Determine axis from anchor string
    if "X" in target_anchor:
        axis = "X"
    elif "Y" in target_anchor:
        axis = "Y"
    elif "Z" in target_anchor:
        axis = "Z"
    else:
        print(f"[Align] Could not determine axis from anchor: {target_anchor}")
        return

    # Compute delta
    delta = reference_value - target_value

    print("\n--- ALIGN OPERATION ---")
    print(f"Target: {target.name}")
    print(f"Reference: {reference.name}")
    print(f"Axis: {axis}")
    print(f"Target anchor value: {target_value}")
    print(f"Reference anchor value: {reference_value}")
    print(f"Delta: {delta}")

    # Apply translation
    if axis == "X":
        target.location.x += delta
    elif axis == "Y":
        target.location.y += delta
    elif axis == "Z":
        target.location.z += delta

    # Force scene update so evaluated bounds refresh
    bpy.context.view_layer.update()

    print("[Align] Completed.")
    print("-----------------------\n")


def get_dimensions(obj):
    # Returns the dimensions of an object.
    # Used for proportional offsets.
    # Uses existing function get_world_bounds.
    # Returns a list of x, y, z dimensions.

    # Object not exist?
    if obj is None:
        print("[get_dimensions] Object is None")
        return None

    # Call existing function
    bounds = get_world_bounds(obj)

    # get_world_bounds returns not world bounds?
    if bounds is None:
        print(f"[get_dimensions] Could not compute bounds for {obj.name}")
        return None

    # Get dimensions using simple arithmetic
    width = bounds["max_x"] - bounds["min_x"]
    depth = bounds["max_y"] - bounds["min_y"]
    height = bounds["max_z"] - bounds["min_z"]

    # Always give all 3
    dims = {"x": width, "y": depth, "z": height}

    return dims
