package com.djidji.expositionphoto

import okhttp3.Call
import okhttp3.Callback
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import okhttp3.Response
import org.json.JSONObject
import java.io.IOException

data class ExposureResult(val apertureLabel: String)

class ApiException(message: String) : Exception(message)

class ExposureApiClient(private val baseUrl: String) {
    private val client = OkHttpClient()

    fun calculate(
        ev: Double,
        exposureTimeSeconds: Double,
        cameraCompensationEv: Double,
        filterName: String,
        onResult: (Result<ExposureResult>) -> Unit,
    ) {
        val payload = JSONObject()
            .put("ev", ev)
            .put("exposure_time_seconds", exposureTimeSeconds)
            .put("camera_compensation_ev", cameraCompensationEv)
            .put("filter_name", filterName)
        val request = Request.Builder()
            .url("${baseUrl.trimEnd('/')}/calculate")
            .post(payload.toString().toRequestBody("application/json; charset=utf-8".toMediaType()))
            .build()

        client.newCall(request).enqueue(object : Callback {
            override fun onFailure(call: Call, e: IOException) {
                onResult(Result.failure(e))
            }

            override fun onResponse(call: Call, response: Response) {
                response.use { closedResponse ->
                    try {
                        val responseBody = closedResponse.body?.string().orEmpty()
                        if (!closedResponse.isSuccessful) {
                            onResult(Result.failure(ApiException("HTTP ${closedResponse.code}")))
                            return@use
                        }
                        val apertureLabel = JSONObject(responseBody).getString("aperture_label")
                        onResult(Result.success(ExposureResult(apertureLabel)))
                    } catch (exception: Exception) {
                        onResult(Result.failure(ApiException("Réponse API illisible")))
                    }
                }
            }
        })
    }
}
