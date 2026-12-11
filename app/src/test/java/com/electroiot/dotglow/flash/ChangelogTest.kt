package com.electroiot.dotglow.flash

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

class ChangelogTest {

    private val sample = """
        # Changelog

        ## Unreleased (0.4.4)
        - not shown yet

        ## 0.4.3 (2026-12-10)
        - Update test release: no change in what the clock does. It lets you check that a clock finds
          the update by itself.

        ## 1.1.0 (versionCode 7), 2026-11-28

        ### Fixed
        - **Confirm** buttons forgot [what](https://example.com) had been chosen.

        ### Added
        - `Alarms` and Timer.
    """.trimIndent()

    @Test
    fun readsVersionsDatesSectionsAndSkipsUnreleased() {
        val e = Changelog.parse(sample)
        assertEquals(listOf("0.4.3", "1.1.0"), e.map { it.version })
        assertEquals("2026-12-10", e[0].date)
        assertEquals("2026-11-28", e[1].date)
        assertEquals(listOf("Fixed", "Added"), e[1].sections.map { it.title })
    }

    @Test
    fun joinsContinuationLinesAndStripsMarkdown() {
        val e = Changelog.parse(sample)
        assertEquals(
            "Update test release: no change in what the clock does. It lets you check that a clock finds the update by itself.",
            e[0].sections.single().items.single(),
        )
        assertEquals("Confirm buttons forgot what had been chosen.", e[1].sections[0].items.single())
        assertEquals("Alarms and Timer.", e[1].sections[1].items.single())
    }

    @Test
    fun versionsAreComparedByNumber() {
        assertTrue(Changelog.isNewer("0.10.0", "0.9.1"))
        assertFalse(Changelog.isNewer("0.4.2", "0.4.2"))
        assertFalse(Changelog.isNewer("0.4.1", "0.4.2"))
    }

    @Test
    fun whatAnUpdateBrings() {
        val entries = listOf("0.4.3", "0.4.2", "0.4.1").map { ChangeEntry(it, "", emptyList()) }
        assertEquals(listOf("0.4.3", "0.4.2"), Changelog.between(entries, installed = "0.4.1", latest = "0.4.3").map { it.version })
        assertEquals(listOf("0.4.3"), Changelog.between(entries, installed = "0.4.2", latest = "0.4.3").map { it.version })
        assertTrue(Changelog.between(entries, installed = "0.4.3", latest = "0.4.3").isEmpty())
    }

    @Test
    fun theRealChangelogsParse() {
        val root = File(System.getProperty("user.dir")).let { if (File(it, "CHANGELOG.md").exists()) it else it.parentFile }
        val app = Changelog.parse(File(root, "CHANGELOG.md").readText())
        assertTrue(app.size >= 3)
        assertTrue(app.all { it.version.isNotEmpty() && it.sections.isNotEmpty() })
        val firmware = Changelog.parse(File(root, "app/src/main/assets/firmware-changelog.md").readText())
        assertTrue(firmware.size >= 3)
        assertTrue(firmware.any { it.version == "0.4.1" })
    }
}
