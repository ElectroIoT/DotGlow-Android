package com.electroiot.dotglow.ble

import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.serialization.json.JsonArray
import kotlinx.serialization.json.JsonElement
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.JsonPrimitive
import kotlinx.serialization.json.buildJsonArray
import kotlinx.serialization.json.buildJsonObject
import kotlinx.serialization.json.put
import java.time.LocalDateTime
import java.time.format.DateTimeFormatter

/** What the app needs from a clock: the real one over Bluetooth, or [DemoClock]. */
interface ClockLink {
    val state: StateFlow<ConnState>
    suspend fun connect(timeoutMs: Long = 15_000)
    suspend fun call(op: String, args: Map<String, Any?> = emptyMap(), timeoutMs: Long = 15_000): RpcResult
    suspend fun sendFirmware(data: ByteArray, chunk: Int, onProgress: (Int) -> Unit)
    fun disconnect()
}

/**
 * A pretend clock that lives in the app: try every screen without hardware (and lets app
 * reviewers see the app working). Settings are kept in memory and answered like the firmware.
 */
class DemoClock : ClockLink {
    private val _state = MutableStateFlow<ConnState>(ConnState.Connecting)
    override val state: StateFlow<ConnState> = _state.asStateFlow()

    private val cfg = mutableMapOf<String, JsonElement>(
        "br" to JsonPrimitive(6), "fmt24" to JsonPrimitive(0), "tz" to JsonPrimitive("IST-5:30"),
        "blinkColon" to JsonPrimitive(1), "secondsBar" to JsonPrimitive(0), "leadingZero" to JsonPrimitive(0),
        "showDate" to JsonPrimitive(1), "showSecs" to JsonPrimitive(0), "autoDim" to JsonPrimitive(1),
        "nightFrom" to JsonPrimitive(23), "nightTo" to JsonPrimitive(6), "nightBr" to JsonPrimitive(0),
        "ldrOn" to JsonPrimitive(0), "ldrMin" to JsonPrimitive(0), "ldrMax" to JsonPrimitive(15), "ldrInvert" to JsonPrimitive(0),
        "modules" to JsonPrimitive(4), "hwType" to JsonPrimitive(0), "flipH" to JsonPrimitive(0), "flipV" to JsonPrimitive(0),
        "roll" to JsonPrimitive(0), "hourlyAnim" to JsonPrimitive(5), "bootAnim" to JsonPrimitive(1),
        "msg" to JsonPrimitive("Happy coding!"), "msgEvery" to JsonPrimitive(0), "autoUpdate" to JsonPrimitive(1),
        "hasPassword" to JsonPrimitive(0), "ssid" to JsonPrimitive("Home WiFi"),
        "vol" to JsonPrimitive(6), "tmrSound" to JsonPrimitive(1), "swSound" to JsonPrimitive(1),
        "snooze" to JsonPrimitive(5), "swExit" to JsonPrimitive(1), "maxAlarms" to JsonPrimitive(6),
        "sounds" to names("Beep", "Digital watch", "Door chime", "Bell", "Sunrise", "Marimba", "Birds", "Arcade",
            "Siren", "Soft pulse"),
        "swSounds" to names("Off", "Beep", "Click", "Arcade", "Whistle"),
        "swExits" to names("10 s", "30 s", "1 min", "5 min", "30 min", "Never"),
    )
    // slot -> alarm fields, as the firmware keeps them
    private val alarms = sortedMapOf(
        0 to mapOf("h" to 6, "m" to 30, "d" to 31, "s" to 4, "on" to 1),
        1 to mapOf("h" to 8, "m" to 0, "d" to 96, "s" to 5, "on" to 0),
    )
    private var tmrOn = false
    private var tmrRun = false
    private var tmrTotal = 300L
    private var tmrLeft = 300_000L
    private var tmrStartedAt = 0L
    private var tmrRing = false
    private fun tmrMs() = (tmrLeft - if (tmrRun) System.currentTimeMillis() - tmrStartedAt else 0).coerceAtLeast(0)
    private fun tmrJson(): JsonObject {
        if (tmrRun && tmrMs() == 0L) { tmrRun = false; tmrLeft = 0; tmrRing = true }
        return buildJsonObject { put("on", tmrOn); put("run", tmrRun); put("ring", tmrRing); put("ms", tmrMs()); put("total", tmrTotal) }
    }
    private fun alarmState() = buildJsonObject { put("ring", false); put("i", -1); put("h", 0); put("m", 0); put("snooze", 0) }
    private fun alarmsJson() = JsonArray(alarms.map { (i, a) ->
        buildJsonObject { put("i", i); a.forEach { (k, v) -> put(k, v) } }
    })

    private fun timer(args: Map<String, Any?>) {
        fun reset() { tmrOn = true; tmrRun = false; tmrRing = false; tmrLeft = tmrTotal * 1000 }
        args["s"]?.toString()?.toLongOrNull()?.let { tmrTotal = it; reset() }
        when (args["a"].toString()) {
            "start" -> {
                if (!tmrOn || tmrLeft == 0L) reset()
                if (!tmrRun) { tmrRun = true; tmrStartedAt = System.currentTimeMillis() }
            }
            "pause" -> if (tmrRun) { tmrLeft = tmrMs(); tmrRun = false }
            "reset" -> reset()
            "exit", "stop" -> { reset(); tmrOn = false }
        }
    }

    private val events = mutableListOf(Triple(1, 1, "Happy New Year") to 1, Triple(8, 15, "Independence Day") to 4)
    private val started = System.currentTimeMillis()
    private var swOn = false
    private var swRun = false
    private var swStored = 0L
    private var swStartedAt = 0L
    private fun swMs() = swStored + if (swRun) System.currentTimeMillis() - swStartedAt else 0
    private fun swJson() = buildJsonObject { put("on", swOn); put("run", swRun); put("ms", swMs()) }

    private fun names(vararg n: String) = JsonArray(n.map { JsonPrimitive(it) })

    override suspend fun connect(timeoutMs: Long) {
        delay(600)
        _state.value = ConnState.Ready(ClockInfo("DotGlow Demo", "0.4.0", "Demo", 1, "firmware-esp32s3.bin", true))
    }

    override suspend fun call(op: String, args: Map<String, Any?>, timeoutMs: Long): RpcResult {
        delay(if (op == "scan") 1500 else 60)
        fun ok(body: JsonElement = JsonPrimitive("OK")) = RpcResult(200, body)
        return when (op) {
            "status" -> ok(status())
            "config" -> ok(JsonObject(cfg + ("events" to eventsJson()) + ("alarms" to alarmsJson())))
            "alarm/set" -> {
                fun i(k: String) = args[k]?.toString()?.toIntOrNull()
                val slot = i("i") ?: (0..5).firstOrNull { it !in alarms }
                if (slot == null) RpcResult(400, JsonPrimitive("All 6 alarms are used - delete one first"))
                else {
                    alarms[slot] = mapOf("h" to (i("h") ?: 0), "m" to (i("m") ?: 0), "d" to (i("d") ?: 0),
                        "s" to (i("s") ?: 0), "on" to (i("on") ?: 1))
                    ok()
                }
            }
            "alarm/del" -> { args["i"].toString().toIntOrNull()?.let { alarms.remove(it) }; ok() }
            "alarm" -> ok(alarmState())
            "timer" -> { timer(args); ok(tmrJson()) }
            "sound" -> RpcResult(400, JsonPrimitive("The demo clock has no speaker"))
            "set" -> {
                val k = args["k"].toString()
                val v = args["v"].toString()
                cfg[k] = v.toIntOrNull()?.let { JsonPrimitive(it) } ?: JsonPrimitive(v)
                ok()
            }
            "scan" -> ok(buildJsonArray {
                listOf("Home WiFi" to -48, "Office" to -63, "Guest" to -77).forEach { (s, r) ->
                    add(buildJsonObject { put("s", s); put("r", r); put("l", 1) })
                }
            })
            "message" -> { cfg["msg"] = JsonPrimitive(args["t"].toString()); ok() }
            "event/add" -> {
                events += Triple(args["m"].toString().toInt(), args["d"].toString().toInt(), args["t"].toString()) to
                    args["a"].toString().toInt()
                ok()
            }
            "event/del" -> { args["i"].toString().toIntOrNull()?.let { if (it in events.indices) events.removeAt(it) }; ok() }
            "stopwatch" -> {
                when (args["a"].toString()) {
                    "start" -> { swOn = true; if (!swRun) { swRun = true; swStartedAt = System.currentTimeMillis() } }
                    "pause" -> if (swRun) { swStored = swMs(); swRun = false }
                    "reset" -> { swOn = true; swRun = false; swStored = 0 }
                    "exit" -> { swOn = false; swRun = false; swStored = 0 }
                }
                ok(swJson())
            }
            "ota/begin" -> RpcResult(400, JsonPrimitive("The demo clock can't be updated"))
            "wifi", "password", "phones/forget", "factory", "restart" -> RpcResult(400, JsonPrimitive("Not available on the demo clock"))
            else -> ok()   // anim, digits, show, sync ... : nothing to show without a display
        }
    }

    private fun eventsJson() = JsonArray(events.mapIndexed { i, (e, a) ->
        buildJsonObject { put("i", i); put("m", e.first); put("d", e.second); put("a", a); put("t", e.third) }
    })

    private fun status(): JsonObject {
        val now = LocalDateTime.now()
        val fmt24 = (cfg["fmt24"] as? JsonPrimitive)?.content == "1"
        return buildJsonObject {
            put("time", now.format(DateTimeFormatter.ofPattern(if (fmt24) "HH:mm:ss" else "hh:mm:ss")))
            put("ampm", if (fmt24) "" else now.format(DateTimeFormatter.ofPattern("a")).uppercase())
            put("date", now.format(DateTimeFormatter.ofPattern("EEEE, dd MMMM yyyy")))
            put("synced", true); put("ssid", "Home WiFi"); put("ip", "192.168.1.42"); put("rssi", -52)
            put("up", ((System.currentTimeMillis() - started) / 1000).toString())
            put("version", "0.4.0"); put("board", "Demo"); put("mode", "clock")
            put("latest", "0.4.0"); put("newer", false); put("otaMsg", ""); put("otaBusy", false)
            put("sw", swJson()); put("tmr", tmrJson()); put("alarm", alarmState())
            put("light", -1); put("brNow", (cfg["br"] as? JsonPrimitive)?.content?.toIntOrNull() ?: 6)
        }
    }

    override suspend fun sendFirmware(data: ByteArray, chunk: Int, onProgress: (Int) -> Unit) =
        throw RpcException("The demo clock can't be updated")

    override fun disconnect() { _state.value = ConnState.Disconnected }
}
