from fastapi import FastAPI, HTTPException

from .exposure import calculate_exposure
from .schemas import ExposureRequest, ExposureResponse

app = FastAPI(title="Exposition Photo API", version="1.0.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/calculate", response_model=ExposureResponse)
def calculate(request: ExposureRequest) -> ExposureResponse:
    try:
        calculation = calculate_exposure(
            ev=request.ev,
            exposure_time_seconds=request.exposure_time_seconds,
            camera_compensation_ev=request.camera_compensation_ev,
            filter_name=request.filter_name,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return ExposureResponse.model_validate(calculation)
