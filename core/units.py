from typing import Dict, List

# Conversion factors relative to millimeters (mm)
# mm is the canonical unit as per requirements
UNITS: Dict[str, float] = {
    "nm": 1_000_000.0,  # 1 mm = 1,000,000 nm
    "µm": 1_000.0,      # 1 mm = 1,000 µm
    "mm": 1.0,          # Base unit
    "cm": 0.1,          # 1 mm = 0.1 cm
    "m": 0.001,         # 1 mm = 0.001 m
}

def get_supported_units() -> List[str]:
    """Returns a list of supported units."""
    return list(UNITS.keys())

def convert_from_mm(value_mm: float, target_unit: str) -> float:
    """
    Converts a value from millimeters to the target unit.
    """
    if target_unit not in UNITS:
        raise ValueError(f"Unsupported unit: {target_unit}")
    
    return value_mm * UNITS[target_unit]

def convert_to_mm(value: float, source_unit: str) -> float:
    """
    Converts a value from the source unit to millimeters.
    """
    if source_unit not in UNITS:
        raise ValueError(f"Unsupported unit: {source_unit}")
    
    return value / UNITS[source_unit]
