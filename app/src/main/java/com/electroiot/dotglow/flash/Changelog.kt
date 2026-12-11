package com.electroiot.dotglow.flash

import android.content.Context
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext
import java.io.File
import java.net.HttpURLConnection
import java.net.URL

/** One heading of a changelog entry ("Added", "Fixed"...). [title] is empty when the entry has bare bullets. */
data class ChangeSection(val title: String, val items: List<String>)

/** One released version of the app or of the clock firmware. */
data class ChangeEntry(val version: String, val date: String, val sections: List<ChangeSection>)

/**
 * The "what's new" texts on the Updates page.
 *
 * Both come from a CHANGELOG.md in the usual format ("## 1.1.1 (versionCode 8), 2026-12-09", optional "### Added"
 * headings, "- " bullets):
 *  - the app's own changelog is copied into the app at build time (assets/changelog-app.md);
 *  - the firmware changelog is read from the public GitHub repository, so a new firmware shows its notes at once.
 *    A copy inside the app (assets/firmware-changelog.md) and the last downloaded one are the fallbacks.
 */
object Changelog {
    const val URL_FIRMWARE = "https://raw.githubusercontent.com/ElectroIoT/DotGlow-ESP32/main/CHANGELOG.md"

    private val versionRe = Regex("""\d+(\.\d+)+""")
    private val dateRe = Regex("""\d{4}-\d{2}-\d{2}""")

    fun parse(text: String): List<ChangeEntry> {
        val entries = mutableListOf<ChangeEntry>()
        var version = ""
        var date = ""
        var skip = true
        var sectionTitle = ""
        var sections = mutableListOf<ChangeSection>()
        var items = mutableListOf<String>()

        fun closeSection() {
            if (items.isNotEmpty()) sections.add(ChangeSection(sectionTitle, items.toList()))
            items = mutableListOf()
        }

        fun closeEntry() {
            closeSection()
            if (!skip && version.isNotEmpty() && sections.isNotEmpty()) entries.add(ChangeEntry(version, date, sections.toList()))
            sections = mutableListOf()
            sectionTitle = ""
        }

        for (raw in text.lines()) {
            val line = raw.trimEnd()
            when {
                line.startsWith("## ") -> {
                    closeEntry()
                    val head = line.removePrefix("## ")
                    skip = head.contains("Unreleased", ignoreCase = true)
                    version = versionRe.find(head)?.value.orEmpty()
                    date = dateRe.find(head)?.value.orEmpty()
                }
                line.startsWith("### ") -> {
                    closeSection()
                    sectionTitle = line.removePrefix("### ").trim()
                }
                line.startsWith("- ") -> items.add(clean(line.removePrefix("- ")))
                line.startsWith("  ") && items.isNotEmpty() && line.isNotBlank() ->
                    items[items.lastIndex] = items.last() + " " + clean(line.trim())
                line.isBlank() || line.startsWith("#") -> Unit
                !skip && version.isNotEmpty() -> items.add(clean(line.trim()))
            }
        }
        closeEntry()
        return entries
    }

    /** Plain text from the little Markdown the changelogs use: **bold**, `code`, [text](link). */
    private fun clean(s: String) = s
        .replace(Regex("""\[([^\]]+)]\([^)]*\)"""), "$1")
        .replace("**", "")
        .replace("`", "")
        .trim()

    /** The app's own changelog, bundled at build time. */
    fun app(context: Context): List<ChangeEntry> = parse(readAsset(context, "changelog-app.md"))

    /** The firmware changelog: the newest of GitHub, the last download and the copy inside the app. */
    suspend fun firmware(context: Context): List<ChangeEntry> = withContext(Dispatchers.IO) {
        val bundled = parse(readAsset(context, "firmware-changelog.md"))
        val cacheFile = File(context.cacheDir, "firmware-changelog.md")
        val cached = runCatching { if (cacheFile.exists()) parse(cacheFile.readText()) else emptyList() }.getOrDefault(emptyList())
        val online = runCatching { download(URL_FIRMWARE) }.getOrNull()?.let { text ->
            parse(text).takeIf { it.isNotEmpty() }?.also { runCatching { cacheFile.writeText(text) } }
        } ?: emptyList()
        listOf(online, cached, bundled).filter { it.isNotEmpty() }
            .reduceOrNull { best, next -> if (isNewer(next.first().version, best.first().version)) next else best }
            ?: emptyList()
    }

    /** Entries newer than [installed] up to and including [latest]: what an update would bring. */
    fun between(entries: List<ChangeEntry>, installed: String, latest: String): List<ChangeEntry> =
        entries.filter { (installed.isEmpty() || isNewer(it.version, installed)) && (latest.isEmpty() || !isNewer(it.version, latest)) }

    /** "0.10.0" is newer than "0.9.1". */
    fun isNewer(a: String, b: String): Boolean {
        val x = a.split('.').map { it.toIntOrNull() ?: 0 }
        val y = b.split('.').map { it.toIntOrNull() ?: 0 }
        for (i in 0 until maxOf(x.size, y.size)) {
            val d = x.getOrElse(i) { 0 } - y.getOrElse(i) { 0 }
            if (d != 0) return d > 0
        }
        return false
    }

    private fun readAsset(context: Context, name: String) =
        runCatching { context.assets.open(name).bufferedReader().use { it.readText() } }.getOrDefault("")

    private fun download(url: String): String {
        require(url.startsWith("https://")) { "Only https links" }
        val c = (URL(url).openConnection() as HttpURLConnection).apply {
            connectTimeout = 8_000
            readTimeout = 10_000
            setRequestProperty("User-Agent", "DotGlow-Android")
        }
        try {
            if (c.responseCode !in 200..299) error("HTTP ${c.responseCode}")
            return c.inputStream.bufferedReader().use { it.readText() }
        } finally {
            c.disconnect()
        }
    }
}
