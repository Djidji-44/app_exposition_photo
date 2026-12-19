package com.djidji.expositionphoto

import androidx.lifecycle.LiveData
import androidx.lifecycle.MutableLiveData
import androidx.lifecycle.ViewModel

enum class ExposureError {
    INVALID_EV,
    API,
    NETWORK,
}

data class ExposureUiState(
    val isLoading: Boolean = false,
    val apertureLabel: String? = null,
    val error: ExposureError? = null,
)

class ExposureViewModel : ViewModel() {
    private val apiClient = ExposureApiClient(BuildConfig.API_BASE_URL)
    private val _uiState = MutableLiveData(ExposureUiState())
    val uiState: LiveData<ExposureUiState> = _uiState

    fun calculate(
        evText: String,
        exposureTimeSeconds: Double,
        cameraCompensationEv: Double,
        filterName: String,
    ) {
        val ev = evText.trim().replace(',', '.').toDoubleOrNull()
        if (ev == null || !ev.isFinite()) {
            _uiState.value = ExposureUiState(error = ExposureError.INVALID_EV)
            return
        }

        _uiState.value = ExposureUiState(isLoading = true)
        apiClient.calculate(ev, exposureTimeSeconds, cameraCompensationEv, filterName) { result ->
            result.fold(
                onSuccess = { exposure ->
                    _uiState.postValue(ExposureUiState(apertureLabel = exposure.apertureLabel))
                },
                onFailure = { error ->
                    val uiError = if (error is ApiException) ExposureError.API else ExposureError.NETWORK
                    _uiState.postValue(ExposureUiState(error = uiError))
                },
            )
        }
    }
}
