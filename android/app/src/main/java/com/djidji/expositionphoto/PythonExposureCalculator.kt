package com.djidji.expositionphoto

import android.content.Context
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform

class PythonExposureCalculator(context: Context) {
    private val python: Python

    init {
        if (!Python.isStarted()) {
            Python.start(AndroidPlatform(context))
        }
        python = Python.getInstance()
    }

    fun calculate(
        ev: Double,
        exposureTimeSeconds: Double,
        cameraCompensationEv: Double,
        filterName: String,
    ): String {
        val exposureModule = python.getModule("exposure")
        val result = exposureModule.callAttr(
            "calculate_exposure",
            ev,
            exposureTimeSeconds,
            cameraCompensationEv,
            filterName,
        )
        return result.get("aperture_label").toString()
    }
}
