import math

from pydantic import BaseModel, ConfigDict, Field, field_validator

from .exposure import EXPOSURE_TIMES_SECONDS, FILTER_COMPENSATIONS_EV


class ExposureRequest(BaseModel):
    ev: float = Field(allow_inf_nan=False)
    exposure_time_seconds: float = Field(gt=0, allow_inf_nan=False)
    camera_compensation_ev: float = Field(ge=-3, le=2, allow_inf_nan=False)
    filter_name: str

    @field_validator("camera_compensation_ev")
    @classmethod
    def validate_camera_compensation_step(cls, value: float) -> float:
        scaled_value = value * 10
        if not math.isclose(scaled_value, round(scaled_value), rel_tol=0.0, abs_tol=1e-9):
            raise ValueError("La compensation de la chambre doit utiliser des pas de 0,1 EV.")
        return value

    @field_validator("exposure_time_seconds")
    @classmethod
    def validate_exposure_time(cls, value: float) -> float:
        if not any(
            math.isclose(value, allowed, rel_tol=0.0, abs_tol=1e-12)
            for allowed in EXPOSURE_TIMES_SECONDS
        ):
            raise ValueError("Le temps de pose doit être l’un des temps en plein stop proposés.")
        return value

    @field_validator("filter_name")
    @classmethod
    def validate_filter_name(cls, value: str) -> str:
        normalized_value = value.strip()
        if normalized_value not in FILTER_COMPENSATIONS_EV:
            raise ValueError(f"Filtre Multigrade inconnu : {value}.")
        return normalized_value


class ExposureResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    ev: float
    exposure_time_seconds: float
    camera_compensation_ev: float
    filter_name: str
    filter_compensation_ev: float
    offset_compensation: float
    total_compensation_ev: float
    exact_aperture_f_number: float
    rounded_aperture_f_number: float
    aperture_label: str
