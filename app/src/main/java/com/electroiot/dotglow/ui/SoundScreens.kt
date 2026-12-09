package com.electroiot.dotglow.ui

import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.VolumeUp
import androidx.compose.material.icons.filled.Add
import androidx.compose.material.icons.filled.Delete
import androidx.compose.material.icons.filled.Pause
import androidx.compose.material.icons.filled.PlayArrow
import androidx.compose.material.icons.filled.Replay
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.AssistChip
import androidx.compose.material3.Button
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.FilledTonalButton
import androidx.compose.material3.FilterChip
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.RadioButton
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Switch
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TimeInput
import androidx.compose.material3.rememberTimePickerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.runtime.withFrameMillis
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import com.electroiot.dotglow.Alarm
import com.electroiot.dotglow.ClockStatus
import com.electroiot.dotglow.ClockViewModel
import com.electroiot.dotglow.Countdown
import com.electroiot.dotglow.ui.matrix.CountdownScene

private val DayNames = listOf("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
private const val EVERY_DAY = 127
private const val WEEKDAYS = 31
private const val WEEKEND = 96

/** "7:05 AM" or "07:05", the way the clock shows it. */
fun alarmTime(hour: Int, minute: Int, fmt24: Boolean): String =
    if (fmt24) "%02d:%02d".format(hour, minute)
    else "%d:%02d %s".format((hour % 12).let { if (it == 0) 12 else it }, minute, if (hour < 12) "AM" else "PM")

/** [days]: bit 0 = Monday ... bit 6 = Sunday, 0 = once. */
fun daysLabel(days: Int): String = when (days) {
    0 -> "Once"
    EVERY_DAY -> "Every day"
    WEEKDAYS -> "Weekdays"
    WEEKEND -> "Weekends"
    else -> DayNames.filterIndexed { i, _ -> days and (1 shl i) != 0 }.joinToString(" ")
}

private fun duration(totalSeconds: Long): String =
    if (totalSeconds >= 3600) "%d:%02d:%02d".format(totalSeconds / 3600, totalSeconds / 60 % 60, totalSeconds % 60)
    else "%02d:%02d".format(totalSeconds / 60, totalSeconds % 60)

/** Shown on the home screen while an alarm or the timer rings, or an alarm is snoozed. */
@Composable
fun RingingCard(status: ClockStatus, fmt24: Boolean, onAlarm: (String) -> Unit, onTimerStop: () -> Unit) {
    val alarm = status.alarm
    if (alarm.ringing || alarm.snoozeSeconds > 0) {
        SectionCard(if (alarm.ringing) "Alarm ringing" else "Alarm snoozed") {
            Text(alarmTime(alarm.hour, alarm.minute, fmt24), fontSize = 28.sp, fontWeight = FontWeight.Bold, color = LedRed)
            if (!alarm.ringing) {
                Text("Rings again in ${(alarm.snoozeSeconds + 59) / 60} min", color = Muted, fontSize = 13.sp)
            }
            Spacer(Modifier.height(8.dp))
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                if (alarm.ringing) {
                    FilledTonalButton(onClick = { onAlarm("snooze") }, Modifier.weight(1f).height(52.dp)) { Text("Snooze") }
                }
                Button(onClick = { onAlarm("stop") }, Modifier.weight(1f).height(52.dp)) { Text("Stop") }
            }
        }
    }
    if (status.countdown.ringing) {
        SectionCard("Timer finished") {
            Button(onClick = onTimerStop, Modifier.fillMaxWidth().height(52.dp)) { Text("Stop") }
        }
    }
}

/** A drop-down of the clock's sounds with a button that plays the chosen one. */
@Composable
fun SoundPicker(title: String, sounds: List<String>, value: Int, onPlay: (Int) -> Unit, onPick: (Int) -> Unit) {
    Row(verticalAlignment = Alignment.Bottom) {
        Column(Modifier.weight(1f)) { ChoiceRow(title, value, sounds.mapIndexed { i, n -> i to n }) { onPick(it) } }
        IconButton(onClick = { onPlay(value) }, modifier = Modifier.padding(bottom = 10.dp)) {
            Icon(Icons.AutoMirrored.Filled.VolumeUp, "Play on the clock", tint = LedRed)
        }
    }
}

@Composable
internal fun OptionRow(name: String, selected: Boolean, onSelect: () -> Unit, onPlay: (() -> Unit)? = null) {
    Row(Modifier.fillMaxWidth().clickable(onClick = onSelect).padding(vertical = 2.dp), verticalAlignment = Alignment.CenterVertically) {
        RadioButton(selected = selected, onClick = onSelect)
        Text(name, Modifier.weight(1f).padding(start = 4.dp))
        if (onPlay != null) {
            IconButton(onClick = onPlay) { Icon(Icons.Default.PlayArrow, "Play $name on the clock", tint = LedRed) }
        }
    }
}

// =================================================================================
// Alarms
// =================================================================================

@Composable
fun AlarmsScreen(vm: ClockViewModel, snackbar: SnackbarHostState, onBack: () -> Unit) {
    val cfg by vm.config.collectAsStateWithLifecycle()
    val status by vm.status.collectAsStateWithLifecycle()
    var editing by remember { mutableStateOf<Alarm?>(null) }
    var deleting by remember { mutableStateOf<Int?>(null) }

    SubPage("Alarms", snackbar, onBack) {
        val c = cfg ?: return@SubPage
        val fmt24 = c.flag("fmt24")
        status?.let { RingingCard(it, fmt24, vm::alarm) { vm.timer("stop") } }
        if (status?.synced == false) {
            SectionCard("No time yet") { Text("Alarms ring once the clock has got the time over WiFi.") }
        }
        if (c.int("vol") == 0) {
            SectionCard("Muted") { Text("The volume is 0: alarms only flash the display. Turn it up in Sounds.") }
        }
        SectionCard("On the clock") {
            if (c.alarms.isEmpty()) Text("No alarms yet.", color = Muted)
            c.alarms.forEach { a ->
                Row(Modifier.fillMaxWidth().clickable { editing = a }.padding(vertical = 8.dp), verticalAlignment = Alignment.CenterVertically) {
                    Column(Modifier.weight(1f)) {
                        Text(alarmTime(a.hour, a.minute, fmt24), fontSize = 28.sp, fontWeight = FontWeight.Bold,
                            color = if (a.on) MaterialTheme.colorScheme.onSurface else Muted)
                        Text("${daysLabel(a.days)} · ${c.sounds.getOrElse(a.sound) { "" }}", color = Muted, fontSize = 13.sp)
                    }
                    IconButton(onClick = { deleting = a.index }) { Icon(Icons.Default.Delete, "Delete", tint = MaterialTheme.colorScheme.error) }
                    Switch(checked = a.on, onCheckedChange = { vm.saveAlarm(a.copy(on = it)) })
                }
                RowDivider()
            }
            Button(
                onClick = { editing = Alarm(-1, 7, 0, WEEKDAYS, 4.coerceAtMost(c.sounds.lastIndex), true) },
                enabled = c.alarms.size < c.int("maxAlarms", 6),
                modifier = Modifier.padding(top = 12.dp),
            ) {
                Icon(Icons.Default.Add, null)
                Spacer(Modifier.width(8.dp))
                Text("Add alarm")
            }
        }
        SectionCard("Snooze") {
            SliderRow("Snooze for", c.int("snooze", 5), 1..30, { "$it min" }) { v, done -> if (done) vm.set("snooze", v) }
            Text("While it rings, the button on the clock: tap = snooze, hold = stop.", color = Muted, fontSize = 13.sp)
        }
    }

    editing?.let { a ->
        AlarmEditor(
            alarm = a, sounds = cfg?.sounds ?: emptyList(), fmt24 = cfg?.flag("fmt24") ?: false,
            onPlay = vm::previewSound,
            onSave = { vm.saveAlarm(it); editing = null },
            onDismiss = { editing = null },
        )
    }
    Confirm("Delete?", deleting?.let { "Remove this alarm?" }, "Delete",
        onConfirm = { deleting?.let(vm::deleteAlarm) }, onDismiss = { deleting = null })
}

@OptIn(ExperimentalMaterial3Api::class, ExperimentalLayoutApi::class)
@Composable
private fun AlarmEditor(
    alarm: Alarm, sounds: List<String>, fmt24: Boolean,
    onPlay: (Int) -> Unit, onSave: (Alarm) -> Unit, onDismiss: () -> Unit,
) {
    val time = rememberTimePickerState(alarm.hour, alarm.minute, fmt24)
    var days by remember { mutableIntStateOf(alarm.days) }
    var sound by remember { mutableIntStateOf(alarm.sound) }
    AlertDialog(
        onDismissRequest = onDismiss,
        title = { Text(if (alarm.index < 0) "New alarm" else "Edit alarm") },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState()), horizontalAlignment = Alignment.CenterHorizontally) {
                TimeInput(state = time)
                FlowRow(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    DayNames.forEachIndexed { i, name ->
                        val bit = 1 shl i
                        FilterChip(selected = days and bit != 0, onClick = { days = days xor bit }, label = { Text(name) })
                    }
                }
                Text(
                    if (days == 0) "No day chosen: it rings once, then switches off." else daysLabel(days),
                    color = Muted, fontSize = 13.sp, modifier = Modifier.fillMaxWidth(),
                )
                SoundPicker("Sound", sounds, sound, onPlay) { sound = it }
            }
        },
        confirmButton = {
            TextButton(onClick = { onSave(alarm.copy(hour = time.hour, minute = time.minute, days = days, sound = sound, on = true)) }) {
                Text("Save")
            }
        },
        dismissButton = { TextButton(onClick = onDismiss) { Text("Cancel") } },
    )
}

// =================================================================================
// Countdown timer
// =================================================================================

private val Presets = listOf(60 to "1 min", 180 to "3 min", 300 to "5 min", 600 to "10 min", 900 to "15 min", 1800 to "30 min", 3600 to "1 hour")

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun TimerScreen(vm: ClockViewModel, snackbar: SnackbarHostState, onBack: () -> Unit) {
    val status by vm.status.collectAsStateWithLifecycle()
    val cfg by vm.config.collectAsStateWithLifecycle()
    val timer = status?.countdown ?: Countdown()
    val current by rememberUpdatedState(timer)
    val scene = remember { CountdownScene({ current.now() }, { current.totalSeconds * 1000 }, { current.running }, { current.ringing }) }

    var shown by remember { mutableLongStateOf(0L) }
    LaunchedEffect(Unit) { while (true) withFrameMillis { shown = current.now() } }

    // the length being typed starts from what the clock has
    var h by remember(timer.totalSeconds) { mutableIntStateOf((timer.totalSeconds / 3600).toInt()) }
    var m by remember(timer.totalSeconds) { mutableIntStateOf((timer.totalSeconds / 60 % 60).toInt()) }
    var s by remember(timer.totalSeconds) { mutableIntStateOf((timer.totalSeconds % 60).toInt()) }
    val chosen = h * 3600 + m * 60 + s
    val partWay = timer.on && timer.ms < timer.totalSeconds * 1000

    SubPage("Timer", snackbar, onBack) {
        MatrixHero(
            scene, modules = cfg?.int("modules", 4) ?: 4,
            label = if (timer.on) "On the clock" else "",
            caption = when {
                timer.ringing -> "Time is up"
                timer.running -> "Counting down"
                partWay -> "Paused"
                else -> "Choose a time, then start"
            },
        )
        Text(
            duration((shown + 999) / 1000), fontFamily = FontFamily.Monospace, fontWeight = FontWeight.Bold, fontSize = 44.sp,
            color = if (timer.running || timer.ringing) LedRed else Muted,
            modifier = Modifier.fillMaxWidth().padding(vertical = 16.dp), textAlign = TextAlign.Center,
        )
        if (timer.ringing) {
            Button(onClick = { vm.timer("stop") }, Modifier.fillMaxWidth().height(56.dp)) { Text("Stop", fontSize = 16.sp) }
        } else {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                Button(
                    // a new length is sent with the start; a paused countdown just carries on
                    onClick = {
                        if (timer.running) vm.timer("pause")
                        else vm.timer("start", if (!partWay && chosen > 0) chosen else null)
                    },
                    modifier = Modifier.weight(1f).height(56.dp),
                    enabled = timer.running || partWay || chosen > 0,
                ) {
                    Icon(if (timer.running) Icons.Default.Pause else Icons.Default.PlayArrow, null)
                    Spacer(Modifier.width(8.dp))
                    Text(if (timer.running) "Pause" else if (partWay) "Resume" else "Start", fontSize = 16.sp)
                }
                FilledTonalButton(onClick = { vm.timer("reset") }, Modifier.weight(1f).height(56.dp), enabled = partWay) {
                    Icon(Icons.Default.Replay, null)
                    Spacer(Modifier.width(8.dp))
                    Text("Reset", fontSize = 16.sp)
                }
            }
        }
        if (timer.on) {
            OutlinedButton(onClick = { vm.timer("exit") }, Modifier.fillMaxWidth().padding(top = 12.dp)) { Text("Back to the clock") }
        }
        SectionCard("Length") {
            FlowRow(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Presets.forEach { (seconds, label) ->
                    AssistChip(onClick = { vm.timer("set", seconds) }, enabled = !timer.running, label = { Text(label) })
                }
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Column(Modifier.weight(1f)) { ChoiceRow("Hours", h, (0..23).map { it to "$it" }) { h = it } }
                Column(Modifier.weight(1f)) { ChoiceRow("Minutes", m, (0..59).map { it to "$it" }) { m = it } }
                Column(Modifier.weight(1f)) { ChoiceRow("Seconds", s, (0..59).map { it to "$it" }) { s = it } }
            }
            OutlinedButton(onClick = { vm.timer("set", chosen) }, enabled = chosen > 0 && !timer.running) { Text("Show on the clock") }
        }
        cfg?.let { c ->
            SectionCard("When it ends") {
                SoundPicker("Timer sound", c.sounds, c.int("tmrSound"), vm::previewSound) { vm.set("tmrSound", it) }
                Text("It rings for a minute. A tap on the clock's button stops it.", color = Muted, fontSize = 13.sp)
            }
        }
    }
}

// =================================================================================
// Sounds
// =================================================================================

@Composable
fun SoundsScreen(vm: ClockViewModel, snackbar: SnackbarHostState, onBack: () -> Unit) {
    val cfg by vm.config.collectAsStateWithLifecycle()
    SubPage("Sounds", snackbar, onBack) {
        val c = cfg ?: return@SubPage
        SectionCard("Speaker") {
            SliderRow("Volume", c.int("vol", 6), 0..10, { if (it == 0) "Mute" else "$it" }) { v, done -> if (done) vm.set("vol", v) }
            Text("Needs the DotGlow board, or a MAX98357A amplifier and a speaker wired to the clock.", color = Muted, fontSize = 13.sp)
        }
        SectionCard("Timer sound") {
            Text("Tap a name to choose it, play to hear it on the clock. Each alarm picks its own sound in Alarms.",
                color = Muted, fontSize = 13.sp)
            c.sounds.forEachIndexed { i, name ->
                OptionRow(name, c.int("tmrSound") == i, onSelect = { vm.set("tmrSound", i) }, onPlay = { vm.previewSound(i) })
            }
        }
        SectionCard("Stopwatch sounds") { StopwatchSoundList(vm, c.swSounds, c.int("swSound")) }
    }
}

/** The stopwatch styles; index 0 is "Off". Play gives start, pause and reset in turn. */
@Composable
fun StopwatchSoundList(vm: ClockViewModel, styles: List<String>, selected: Int) {
    Text("Start, pause and reset. Play lets you hear all three.", color = Muted, fontSize = 13.sp)
    styles.forEachIndexed { i, name ->
        OptionRow(name, selected == i, onSelect = { vm.set("swSound", i) },
            onPlay = if (i == 0) null else ({ vm.previewStopwatchSound(i) }))
    }
}
