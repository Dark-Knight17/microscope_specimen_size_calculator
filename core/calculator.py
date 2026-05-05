from typing import Dict, Union
from .microscopes import get_magnification
from .units import convert_from_mm

def calculate_real_size(measured_size_mm: float, microscope_type: str, output_unit: str) -> Dict[str, Union[float, str]]:
    """
    Calculates the real size of a specimen and returns the result with breakdown information.
    
    Formula: Real Size = Measured Size / Magnification Factor
    """
    magnification = get_magnification(microscope_type)
    real_size_mm = measured_size_mm / magnification
    real_size_converted = convert_from_mm(real_size_mm, output_unit)
    
    return {
        "measured_size_mm": measured_size_mm,
        "microscope_type": microscope_type,
        "magnification_factor": magnification,
        "real_size_mm": real_size_mm,
        "real_size_converted": real_size_converted,
        "output_unit": output_unit,
        "formula": f"{measured_size_mm} mm / {magnification}x = {real_size_mm} mm"
    }
