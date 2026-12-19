import math

import pytest

from app.exposure import FILTER_COMPENSATIONS_EV, calculate_exposure


def test_calculate_aperture_without_compensation() -> None:
    result = calculate_exposure(
        ev=10.0,
        exposure_time_seconds=1 / 125,
        camera_compensation_ev=0.0,
        filter_name="2",
    )

    assert result.exact_aperture_f_number == pytest.approx(math.sqrt(8.192))
    assert result.rounded_aperture_f_number == pytest.approx(2.0 ** (9 / 6))
    assert result.aperture_label == "f/2.8"
    assert result.total_compensation_ev == 0.0


def test_positive_camera_compensation_increases_exposure() -> None:
    result = calculate_exposure(
        ev=10.0,
        exposure_time_seconds=1 / 125,
        camera_compensation_ev=1.0,
        filter_name="2",
    )

    assert result.exact_aperture_f_number == pytest.approx(math.sqrt(4.096))
    assert result.aperture_label == "f/2"
    assert result.total_compensation_ev == 1.0


def test_filter_compensation_is_read_from_python_mapping(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setitem(FILTER_COMPENSATIONS_EV, "1+1/2", 1.5)

    result = calculate_exposure(
        ev=10.0,
        exposure_time_seconds=1 / 125,
        camera_compensation_ev=0.5,
        filter_name="1+1/2",
    )

    assert result.filter_compensation_ev == 1.5
    assert result.total_compensation_ev == 2.0
    assert result.exact_aperture_f_number == pytest.approx(math.sqrt((1 / 125) * 2**8))


def test_rounded_aperture_is_on_a_third_stop_scale() -> None:
    result = calculate_exposure(
        ev=11.3,
        exposure_time_seconds=1 / 60,
        camera_compensation_ev=-0.7,
        filter_name="00",
    )

    third_stop_index = 6 * math.log2(result.rounded_aperture_f_number)
    assert third_stop_index == pytest.approx(round(third_stop_index))


@pytest.mark.parametrize("camera_compensation", [-3.1, 2.1, 0.15])
def test_invalid_camera_compensation_is_rejected(camera_compensation: float) -> None:
    with pytest.raises(ValueError):
        calculate_exposure(
            ev=10.0,
            exposure_time_seconds=1 / 125,
            camera_compensation_ev=camera_compensation,
            filter_name="2",
        )


def test_invalid_exposure_time_is_rejected() -> None:
    with pytest.raises(ValueError):
        calculate_exposure(
            ev=10.0,
            exposure_time_seconds=1 / 100,
            camera_compensation_ev=0.0,
            filter_name="2",
        )


def test_invalid_filter_is_rejected() -> None:
    with pytest.raises(ValueError):
        calculate_exposure(
            ev=10.0,
            exposure_time_seconds=1 / 125,
            camera_compensation_ev=0.0,
            filter_name="6",
        )
