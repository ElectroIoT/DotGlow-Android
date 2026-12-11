package com.electroiot.dotglow.ui

import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.electroiot.dotglow.flash.ChangeEntry

/** The latest [shown] versions of a changelog, with a button for the older ones. */
@Composable
internal fun ChangelogList(entries: List<ChangeEntry>, installed: String, empty: String, shown: Int = 3) {
    var all by rememberSaveable { mutableStateOf(false) }
    if (entries.isEmpty()) {
        Text(empty, color = Muted, fontSize = 14.sp)
        return
    }
    val list = if (all) entries else entries.take(shown)
    list.forEachIndexed { i, e ->
        ChangeEntryView(e, current = e.version == installed)
        if (i < list.lastIndex) Spacer(Modifier.height(14.dp))
    }
    if (entries.size > shown) TextButton(onClick = { all = !all }) { Text(if (all) "Show fewer" else "Show older versions") }
}

/** Every entry of [entries], all open: used for "what's new in this update". */
@Composable
internal fun ChangeEntriesOpen(entries: List<ChangeEntry>) {
    entries.forEachIndexed { i, e ->
        ChangeEntryView(e, current = false)
        if (i < entries.lastIndex) Spacer(Modifier.height(14.dp))
    }
}

@Composable
private fun ChangeEntryView(e: ChangeEntry, current: Boolean) {
    Row(verticalAlignment = Alignment.CenterVertically) {
        Text("v${e.version}", fontWeight = FontWeight.Bold, fontSize = 16.sp)
        if (e.date.isNotEmpty()) Text("   ${e.date}", color = Muted, fontSize = 13.sp)
        if (current) Text("   installed", color = Good, fontSize = 13.sp, fontWeight = FontWeight.SemiBold)
    }
    e.sections.forEach { s ->
        if (s.title.isNotEmpty()) {
            Text(s.title, color = Muted, fontSize = 13.sp, fontWeight = FontWeight.SemiBold, modifier = Modifier.padding(top = 6.dp))
        }
        s.items.forEach { Bullet(it) }
    }
}
