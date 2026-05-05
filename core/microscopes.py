from typing import Dict, List

# Centralized microscope magnification mapping
# Using a dictionary for O(1) lookup
MICROSCOPE_TYPES: Dict[str, int] = {
    "Light Microscope (40x)": 40,
    "Light Microscope (100x)": 100,
    "Compound Microscope (400x)": 400,
    "Compound Microscope (1000x)": 1000,
    "Electron Microscope (5000x)": 5000,
}

def get_microscope_names() -> List[str]:
    """Returns a list of supported microscope type names."""
    return list(MICROSCOPE_TYPES.keys())

def get_magnification(microscope_type: str) -> int:
    """
    Returns the magnification factor for a given microscope type.
    Raises ValueError if the type is not supported.
    """
    if microscope_type not in MICROSCOPE_TYPES:
        raise ValueError(f"Unsupported microscope type: {microscope_type}")
    return MICROSCOPE_TYPES[microscope_type]
