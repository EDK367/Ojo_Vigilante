package com.example.appmobile

import android.Manifest
import android.content.pm.PackageManager
import android.hardware.Camera
import android.os.Bundle
import android.view.Surface
import android.view.SurfaceHolder
import android.view.SurfaceView
import android.widget.Button
import androidx.appcompat.app.AppCompatActivity
import androidx.core.app.ActivityCompat
import androidx.core.content.ContextCompat

class CamaraActivity : AppCompatActivity(), SurfaceHolder.Callback {

    private lateinit var surfaceView: SurfaceView
    private lateinit var buttonCamara: Button
    private var camera: Camera? = null

    companion object {
        private const val CAMERA_PERMISSION_CODE = 100
    }


    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_camara)

        surfaceView = findViewById(R.id.surfaceViewCamera)
        val surfaceHolder = surfaceView.holder
        surfaceHolder.addCallback(this)

        buttonCamara = findViewById(R.id.configurar);

        buttonCamara.setOnClickListener {
            requestCameraPermission()
        }
    }

    private fun requestCameraPermission() {
        if (ContextCompat.checkSelfPermission(
                this,
                Manifest.permission.CAMERA
            ) != PackageManager.PERMISSION_GRANTED
        ) {
            ActivityCompat.requestPermissions(
                this,
                arrayOf(Manifest.permission.CAMERA),
                CAMERA_PERMISSION_CODE
            )
        } else {
            openCamera()
        }
    }

    override fun onRequestPermissionsResult(
        requestCode: Int,
        permissions: Array<out String>,
        grantResults: IntArray
    ) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        if (requestCode == CAMERA_PERMISSION_CODE) {
            if (grantResults.isNotEmpty() && grantResults[0] == PackageManager.PERMISSION_GRANTED) {
                openCamera()
            } else {
                // Permiso denegado
            }
        }
    }


    private fun openCamera() {
        try {
            // Busca el ID de la cámara frontal
            val cameraInfo = Camera.CameraInfo()
            var cameraId = -1
            for (i in 0 until Camera.getNumberOfCameras()) {
                Camera.getCameraInfo(i, cameraInfo)
                if (cameraInfo.facing == Camera.CameraInfo.CAMERA_FACING_FRONT) {
                    cameraId = i
                    break
                }
            }

            if (cameraId != -1) {
                // Abre la cámara frontal
                camera = Camera.open(cameraId)
                camera?.setPreviewDisplay(surfaceView.holder)

                // Ajusta la orientación de la cámara
                setCameraDisplayOrientation(cameraId)

                // Inicia la vista previa
                camera?.startPreview()
            } else {
                // No se encontró una cámara frontal
                throw Exception("Cámara frontal no disponible")
            }
        } catch (e: Exception) {
            e.printStackTrace()
        }
    }


    private fun setCameraDisplayOrientation(cameraId: Int) {
        val rotation = windowManager.defaultDisplay.rotation
        val degrees = when (rotation) {
            Surface.ROTATION_0 -> 180
            Surface.ROTATION_90 -> 270
            Surface.ROTATION_180 -> 0
            Surface.ROTATION_270 -> 90
            else -> 0
        }

        val cameraInfo = Camera.CameraInfo()
        Camera.getCameraInfo(cameraId, cameraInfo)

        val result = if (cameraInfo.facing == Camera.CameraInfo.CAMERA_FACING_FRONT) {
            (cameraInfo.orientation + degrees) % 360
        } else {
            (cameraInfo.orientation - degrees + 360) % 360
        }

        camera?.setDisplayOrientation(result)
    }





    override fun surfaceCreated(holder: SurfaceHolder) {
        // Se llama cuando el SurfaceView está listo
    }

    override fun surfaceChanged(holder: SurfaceHolder, format: Int, width: Int, height: Int) {
        camera?.startPreview()
    }

    override fun surfaceDestroyed(holder: SurfaceHolder) {
        camera?.stopPreview()
        camera?.release()
        camera = null
    }


}