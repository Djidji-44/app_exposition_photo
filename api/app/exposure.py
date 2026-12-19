import math
from dataclasses import dataclass

offset_compensation = 0.0

FILTER_COMPENSATIONS_EV = {
    "00": 1.0,
    "0": 1.0,
    "1/2": 1.1,
    "1": 1.2,
    "1+1/2": 1.3,
    "2": 1.4,
    "2+1/2": 1.4,
    "3": 1.5,
    "3+1/2": 1.4,
    "4": 1.3,
    "4+1/2": 1.5,
    "5": 1.7,
}

EXPOSURE_TIMES_SECONDS = (
    1 / 500,
    1 / 250,
    1 / 125,
    1 / 60,
    1 / 30,
    1 / 15,
    1 / 8,
    1 / 4,
    1 / 2,
    1.0,
    2.0,
    4.0,
)

_APERTURE_LABELS_BY_THIRD_STOP = {
    -3: "0.7",
    -2: "0.8",
    -1: "0.9",
    0: "1",
    1: "1.1",
    2: "1.2",
    3: "1.4",
    4: "1.6",
    5: "1.8",
    6: "2",
    7: "2.2",
    8: "2.5",
    9: "2.8",
    10: "3.2",
    11: "3.5",
    12: "4",
    13: "4.5",
    14: "5",
    15: "5.6",
    16: "6.3",
    17: "7.1",
    18: "8",
    19: "9",
    20: "10",
    21: "11",
    22: "13",
    23: "14",
    24: "16",
    25: "18",
    26: "20",
    27: "22",
    28: "25",
    29: "29",
    30: "32",
    31: "36",
    32: "40",
    33: "45",
    34: "51",
    35: "57",
    36: "64",
}


@dataclass(frozen=True)
class ExposureCalculation:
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


def _validate_camera_compensation(value: float) -> None:
    if not math.isfinite(value) or not -3.0 <= value <= 2.0:
        raise ValueError("La compensation de la chambre doit être comprise entre -3 et +2 EV.")
    scaled_value = value * 10
    if not math.isclose(scaled_value, round(scaled_value), rel_tol=0.0, abs_tol=1e-9):
        raise ValueError("La compensation de la chambre doit utiliser des pas de 0,1 EV.")


def _validate_exposure_time(value: float) -> None:
    if not math.isfinite(value) or value <= 0:
        raise ValueError("Le temps de pose doit être un nombre positif fini.")
    if not any(
        math.isclose(value, allowed, rel_tol=0.0, abs_tol=1e-12)
        for allowed in EXPOSURE_TIMES_SECONDS
    ):
        raise ValueError("Le temps de pose doit être l’un des temps en plein stop proposés.")


def _format_aperture_label(third_stop_index: int, rounded_f_number: float) -> str:
    nominal_label = _APERTURE_LABELS_BY_THIRD_STOP.get(third_stop_index)
    if nominal_label is not None:
        return f"f/{nominal_label}"
    return f"f/{rounded_f_number:.2f}"


def calculate_exposure(
    ev: float,
    exposure_time_seconds: float,
    camera_compensation_ev: float,
    filter_name: str,
) -> ExposureCalculation:
    if not math.isfinite(ev):
        raise ValueError("La mesure EV doit être un nombre fini.")
    _validate_camera_compensation(camera_compensation_ev)
    _validate_exposure_time(exposure_time_seconds)
    if filter_name not in FILTER_COMPENSATIONS_EV:
        raise ValueError(f"Filtre Multigrade inconnu : {filter_name}.")

    filter_compensation_ev = FILTER_COMPENSATIONS_EV[filter_name]
    if not math.isfinite(filter_compensation_ev):
        raise ValueError("La compensation du filtre doit être un nombre fini.")
    if not isinstance(offset_compensation, (int, float)) or not math.isfinite(offset_compensation):
        raise ValueError("L’offset de compensation doit être un nombre réel.")

    total_compensation_ev = (
        camera_compensation_ev + filter_compensation_ev + offset_compensation
    )
    corrected_ev = ev - total_compensation_ev

    try:
        exact_aperture_f_number = math.sqrt(
            (2.0**corrected_ev) * exposure_time_seconds
        )
    except OverflowError as exc:
        raise ValueError("La valeur EV est trop grande pour effectuer le calcul.") from exc

    if not math.isfinite(exact_aperture_f_number) or exact_aperture_f_number <= 0:
        raise ValueError("Les paramètres ne permettent pas de calculer une ouverture valide.")

    third_stop_index = round(6 * math.log2(exact_aperture_f_number))
    rounded_aperture_f_number = 2.0 ** (third_stop_index / 6)
    aperture_label = _format_aperture_label(third_stop_index, rounded_aperture_f_number)

    return ExposureCalculation(
        ev=ev,
        exposure_time_seconds=exposure_time_seconds,
        camera_compensation_ev=camera_compensation_ev,
        filter_name=filter_name,
        filter_compensation_ev=filter_compensation_ev,
        offset_compensation=offset_compensation,
        total_compensation_ev=total_compensation_ev,
        exact_aperture_f_number=exact_aperture_f_number,
        rounded_aperture_f_number=rounded_aperture_f_number,
        aperture_label=aperture_label,
    )
