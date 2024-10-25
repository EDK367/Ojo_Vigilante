package com.example.appmobile

import android.Manifest
import android.content.Intent
import android.media.MediaPlayer
import android.os.Bundle
import android.widget.Button
import androidx.activity.enableEdgeToEdge
import androidx.appcompat.app.AppCompatActivity


class MainActivity : AppCompatActivity() {

    private lateinit var buttonNext: Button
    private var mediaPlayer: MediaPlayer?=null

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContentView(R.layout.activity_main)

        buttonNext = findViewById(R.id.buttonNext);
        // Reproducir el sonido de bienvenida
        mediaPlayer = MediaPlayer.create(this, R.raw.bienvenida)
        mediaPlayer?.start()

        buttonNext.setOnClickListener {
            val intent = Intent(this@MainActivity, CamaraActivity::class.java)
            startActivity(intent)
        }

    }

    override fun onDestroy() {
        super.onDestroy()
        // Liberar el recurso de MediaPlayer cuando la actividad sea destruida
        mediaPlayer?.release()
        mediaPlayer = null
    }
}