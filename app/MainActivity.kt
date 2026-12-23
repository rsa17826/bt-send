package com.example.pcaudio
import android.Manifest
import android.app.Activity
import android.bluetooth.BluetoothDevice
import android.bluetooth.BluetoothManager
import android.bluetooth.BluetoothSocket
import android.content.pm.PackageManager
import android.media.*
import android.os.Bundle
import android.view.WindowManager
import java.io.DataInputStream
import kotlin.concurrent.thread

private const val PC_MAC = "8C:B8:7E:BB:EF:35" // your PC: run `bluetoothctl show`

class MainActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        window.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON)
        requestPermissions(arrayOf(Manifest.permission.BLUETOOTH_CONNECT), 1)
    }

    override fun onRequestPermissionsResult(code: Int, permissions: Array<String>, results: IntArray) {
        check(results[0] == PackageManager.PERMISSION_GRANTED) { "Bluetooth permission denied" }
        thread { play() }
    }
override fun onDestroy() {
    super.onDestroy()
    android.os.Process.killProcess(android.os.Process.myPid())
}
    private fun play() {
        val device = getSystemService(BluetoothManager::class.java).adapter.getRemoteDevice(PC_MAC)
        // hidden API: connects to a fixed channel without a service lookup
        val socket = BluetoothDevice::class.java
            .getMethod("createRfcommSocket", Int::class.javaPrimitiveType)
            .invoke(device, 22) as BluetoothSocket
        socket.connect()

        val format = AudioFormat.Builder()
    .setEncoding(AudioFormat.ENCODING_PCM_16BIT)
    .setSampleRate(16000)
    .setChannelMask(AudioFormat.CHANNEL_OUT_MONO)
    .build()
val minSize = AudioTrack.getMinBufferSize(22050, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_16BIT)
android.util.Log.i("pcaudio", "min buffer: $minSize bytes")
val track = AudioTrack.Builder()
    .setAudioFormat(format)
    .setBufferSizeInBytes(minSize*20)
    .build()
track.play()

val input = DataInputStream(socket.inputStream)
val buffer = ByteArray(1024)
while (true) {
    input.readFully(buffer)
    // over 8192 bytes waiting (about 0.2 s at 22050 Hz mono): skip to catch up
    if (input.available() > 4096) continue
    track.write(buffer, 0, buffer.size)
}
    }
}
