# model_checker.py
import json
import os
import time

# Base folder for all models
BASE_MODELS_PATH = os.path.join(os.path.dirname(__file__), "models")


def check_model(model_name):
    """
    Checks existence of a model folder and required files.
    Parses the JSON to ensure it's valid.

    Returns the parsed JSON on success, None on failure.
    """
    timestamp = time.strftime("%H:%M:%S")
    print(f"[{timestamp}] Checking model '{model_name}'...")

    # Build paths
    model_dir = os.path.join(BASE_MODELS_PATH, model_name)
    json_file = os.path.join(model_dir, "allspark.json")
    blend_file = os.path.join(model_dir, "allspark.blend")

    success = True

    # Check folder existence
    if not os.path.isdir(model_dir):
        print(f"[{timestamp}] ERROR: Model folder does not exist: {model_dir}")
        success = False
    else:
        print(f"[{timestamp}] Model folder found: {model_dir}")

    # Check JSON file
    if not os.path.isfile(json_file):
        print(f"[{timestamp}] ERROR: JSON file missing: {json_file}")
        success = False
    else:
        print(f"[{timestamp}] JSON file found: {json_file}")

    # Check BLEND file
    if not os.path.isfile(blend_file):
        print(f"[{timestamp}] ERROR: BLEND file missing: {blend_file}")
        success = False
    else:
        print(f"[{timestamp}] BLEND file found: {blend_file}")

    if not success:
        print(f"[{timestamp}] Model check failed for '{model_name}'.")
        return None

    # Parse JSON
    try:
        with open(json_file, "r", encoding="utf-8") as f:
            data = json.load(f)
        print(f"[{timestamp}] JSON parsed successfully for model '{model_name}'.")
        return data
    except json.JSONDecodeError as e:
        print(f"[{timestamp}] ERROR: JSON parsing failed: {e}")
        return None
