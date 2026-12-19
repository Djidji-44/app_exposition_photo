package com.djidji.expositionphoto

import android.content.Context
import android.util.Log
import androidx.lifecycle.LiveData
import androidx.lifecycle.MutableLiveData
import androidx.lifecycle.ViewModel

enum class ExposureError {
    INVALID_EV,
    CALCULATION,
}

data class ExposureUiState(
    val isLoading: Boolean = false,
    val apertureLabel: String? = null,
    val error: ExposureError? = null,
)

class ExposureViewModel : ViewModel() {
    private val _uiState = MutableLiveData(ExposureUiState())
    val uiState: LiveData<ExposureUiState> = _uiState

    fun calculate(
        context: Context,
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
        Thread {
            try {
                val apertureLabel = PythonExposureCalculator(context.applicationContext).calculate(
                    ev,
                    exposureTimeSeconds,
                    cameraCompensationEv,
                    filterName,
                )
                _uiState.postValue(ExposureUiState(apertureLabel = apertureLabel))
            } catch (error: Exception) {
                Log.e("ExposureViewModel", "Erreur de calcul Python", error)
                _uiState.postValue(ExposureUiState(error = ExposureError.CALCULATION))
            }
        }.start()
    }
}
