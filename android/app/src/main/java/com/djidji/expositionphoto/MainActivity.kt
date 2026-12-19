package com.djidji.expositionphoto

import android.os.Bundle
import android.view.View
import android.widget.ArrayAdapter
import android.widget.Button
import android.widget.ProgressBar
import android.widget.Spinner
import android.widget.TextView
import androidx.appcompat.app.AppCompatActivity
import androidx.lifecycle.ViewModelProvider
import com.google.android.material.textfield.TextInputEditText
import java.util.Locale

data class CompensationOption(val label: String, val value: Double) {
    override fun toString(): String = label
}

data class ExposureTimeOption(val label: String, val seconds: Double) {
    override fun toString(): String = label
}

class MainActivity : AppCompatActivity() {
    private lateinit var viewModel: ExposureViewModel
    private lateinit var evInput: TextInputEditText
    private lateinit var cameraSpinner: Spinner
    private lateinit var filterSpinner: Spinner
    private lateinit var exposureTimeSpinner: Spinner
    private lateinit var calculateButton: Button
    private lateinit var progressBar: ProgressBar
    private lateinit var resultText: TextView
    private lateinit var errorText: TextView

    private val cameraOptions = (-30..20).map { step ->
        val value = step / 10.0
        CompensationOption(String.format(Locale.FRANCE, "%.1f", value), value)
    }

    private val exposureTimeOptions = listOf(
        ExposureTimeOption("1/500 s", 1.0 / 500.0),
        ExposureTimeOption("1/250 s", 1.0 / 250.0),
        ExposureTimeOption("1/125 s", 1.0 / 125.0),
        ExposureTimeOption("1/60 s", 1.0 / 60.0),
        ExposureTimeOption("1/30 s", 1.0 / 30.0),
        ExposureTimeOption("1/15 s", 1.0 / 15.0),
        ExposureTimeOption("1/8 s", 1.0 / 8.0),
        ExposureTimeOption("1/4 s", 1.0 / 4.0),
        ExposureTimeOption("1/2 s", 1.0 / 2.0),
        ExposureTimeOption("1 s", 1.0),
        ExposureTimeOption("2 s", 2.0),
        ExposureTimeOption("4 s", 4.0),
    )

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        evInput = findViewById(R.id.evInput)
        cameraSpinner = findViewById(R.id.cameraCompensationSpinner)
        filterSpinner = findViewById(R.id.filterSpinner)
        exposureTimeSpinner = findViewById(R.id.exposureTimeSpinner)
        calculateButton = findViewById(R.id.calculateButton)
        progressBar = findViewById(R.id.progressBar)
        resultText = findViewById(R.id.resultText)
        errorText = findViewById(R.id.errorText)

        cameraSpinner.adapter = spinnerAdapter(cameraOptions)
        exposureTimeSpinner.adapter = spinnerAdapter(exposureTimeOptions)
        filterSpinner.adapter = ArrayAdapter.createFromResource(
            this,
            R.array.multigrade_filters,
            android.R.layout.simple_spinner_item,
        ).also { adapter ->
            adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item)
        }

        viewModel = ViewModelProvider(this).get(ExposureViewModel::class.java)
        viewModel.uiState.observe(this) { state -> renderState(state) }
        calculateButton.setOnClickListener { calculate() }
    }

    private fun <T> spinnerAdapter(items: List<T>): ArrayAdapter<T> {
        return ArrayAdapter(this, android.R.layout.simple_spinner_item, items).also { adapter ->
            adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item)
        }
    }

    private fun calculate() {
        val cameraCompensation = cameraOptions[cameraSpinner.selectedItemPosition].value
        val filterName = filterSpinner.selectedItem.toString()
        val exposureTime = exposureTimeOptions[exposureTimeSpinner.selectedItemPosition].seconds
        viewModel.calculate(
            evInput.text?.toString().orEmpty(),
            exposureTime,
            cameraCompensation,
            filterName,
        )
    }

    private fun renderState(state: ExposureUiState) {
        progressBar.visibility = if (state.isLoading) View.VISIBLE else View.GONE
        calculateButton.isEnabled = !state.isLoading
        resultText.text = state.apertureLabel?.let { label ->
            getString(R.string.result_aperture, label)
        }.orEmpty()
        errorText.text = when (state.error) {
            ExposureError.INVALID_EV -> getString(R.string.error_invalid_ev)
            ExposureError.API -> getString(R.string.error_api)
            ExposureError.NETWORK -> getString(R.string.error_network)
            null -> ""
        }
    }
}
