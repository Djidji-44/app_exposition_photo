import pytest

import app.exposure as exposure_module


@pytest.fixture(autouse=True)
def reset_compensation_configuration(monkeypatch: pytest.MonkeyPatch) -> None:
    for filter_name in exposure_module.FILTER_COMPENSATIONS_EV:
        monkeypatch.setitem(exposure_module.FILTER_COMPENSATIONS_EV, filter_name, 0.0)
    monkeypatch.setattr(exposure_module, "offset_compensation", 0.0)
