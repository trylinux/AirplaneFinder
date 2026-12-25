package org.airplanemuseum.finder

import androidx.room.Room
import androidx.test.core.app.ApplicationProvider
import androidx.test.ext.junit.runners.AndroidJUnit4
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.*
import org.junit.Test
import org.junit.runner.RunWith
import java.io.ByteArrayOutputStream
import java.security.MessageDigest
import java.util.zip.GZIPOutputStream

@RunWith(AndroidJUnit4::class)
class CatalogTest {
    @Test fun bundledSeedIsCompleteAndValid() {
        val context = ApplicationProvider.getApplicationContext<android.content.Context>()
        val metadata = context.assets.open("seed/manifest.json").bufferedReader().use { JSONObject(it.readText()) }
        val bytes = context.assets.open("seed/catalog.snapshot").use { SnapshotProtocol.readLimited(it, SnapshotProtocol.MAX_PACKED) }
        var count = 0
        SnapshotProtocol.readRecords(bytes, metadata) { count++ }
        assertTrue(count > 0)
    }
    private fun document(): JSONObject {
        val data = JSONObject().put("schema_version", 1).put("catalog_id", "test")
            .put("generated_at", "2026-11-04T00:00:00Z").put("source", "Test fixture")
        SnapshotProtocol.kinds.forEach { data.put(it, JSONArray()) }
        data.getJSONArray("aircraft").put(JSONObject().put("id", 1).put("manufacturer", "Test").put("model", "X"))
        data.getJSONArray("museums").put(JSONObject().put("id", 1).put("name", "Museum").put("country", "US"))
        data.getJSONArray("exhibits").put(JSONObject().put("id", 1).put("aircraft_id", 1).put("museum_id", 1))
        return data
    }
    private fun manifest(data: JSONObject): JSONObject {
        val result = JSONObject()
        for (field in listOf("schema_version", "catalog_id", "generated_at", "source")) result.put(field, data.get(field))
        return result.put("counts", JSONObject().also { counts -> SnapshotProtocol.kinds.forEach { counts.put(it, data.getJSONArray(it).length()) } })
    }
    private fun pack(raw: ByteArray, manifest: JSONObject): ByteArray {
        val output = ByteArrayOutputStream()
        GZIPOutputStream(output).use { it.write(raw) }
        return withIntegrity(output.toByteArray(), raw.size, manifest)
    }
    private fun withIntegrity(packed: ByteArray, rawSize: Int, manifest: JSONObject): ByteArray {
        val hash = MessageDigest.getInstance("SHA-256").digest(packed).joinToString("") { "%02x".format(it) }
        manifest.put("sha256", hash).put("revision", hash).put("byte_size", packed.size).put("uncompressed_size", rawSize)
        return packed
    }
    private fun replace(database: CatalogDatabase, data: JSONObject) {
        val manifest = manifest(data)
        database.replace(pack(data.toString().toByteArray(), manifest), manifest)
    }
    private fun read(data: JSONObject) {
        val manifest = manifest(data)
        SnapshotProtocol.readRecords(pack(data.toString().toByteArray(), manifest), manifest) {}
    }
    private fun rejects(block: () -> Unit) {
        try { block(); fail("Invalid snapshot accepted") } catch (_: IllegalArgumentException) {}
    }
    @Test fun replacementIsAtomicAndPreservesTrips() {
        val database = Room.inMemoryDatabaseBuilder(ApplicationProvider.getApplicationContext(), CatalogDatabase::class.java).build()
        try {
            val data = document()
            replace(database, data)
            val streamed = database.openDocument(ApplicationProvider.getApplicationContext()).bufferedReader().use { JSONObject(it.readText()) }
            assertEquals(1, streamed.getJSONArray("aircraft").length())
            assertEquals("test", streamed.getJSONObject("meta").getString("catalog_id"))
            database.catalog().saveTrip(SavedTrip("trip1", "{\"name\":\"My trip\"}"))
            val invalid = document()
            for (id in 2..501) {
                invalid.getJSONArray("aircraft").put(JSONObject().put("id", id).put("manufacturer", "Test").put("model", "X"))
            }
            invalid.getJSONArray("exhibits").getJSONObject(0).put("aircraft_id", 999)
            rejects { replace(database, invalid) }
            assertEquals(3, database.catalog().records().size)
            val empty = document()
            SnapshotProtocol.kinds.forEach { empty.put(it, JSONArray()) }
            replace(database, empty)
            assertEquals(0, database.catalog().records().size)
            assertEquals("trip1", database.catalog().trips().single().id)
        } finally { database.close() }
    }
    @Test fun corruptDownloadsNeverDecode() {
        val data = document()
        val manifest = manifest(data)
        val packed = pack(data.toString().toByteArray(), manifest)
        var count = 0
        SnapshotProtocol.readRecords(packed, manifest) { count++ }
        assertEquals(3, count)
        manifest.put("uncompressed_size", manifest.getInt("uncompressed_size") - 1)
        rejects { SnapshotProtocol.readRecords(packed, manifest) {} }
        packed[0] = 0
        rejects { SnapshotProtocol.readRecords(packed, manifest) { fail("Corrupt snapshot emitted a record") } }
    }
    @Test fun productionSizedSnapshotStreamsAllRecords() {
        val count = 31_653
        val data = document()
        SnapshotProtocol.kinds.forEach { data.put(it, JSONArray()) }
        val manifest = manifest(data)
        manifest.getJSONObject("counts").put("aircraft", count)
        val (prefix, suffix) = data.toString().split("\"aircraft\":[]", limit = 2)
        val fields = (1..25).joinToString("") { ",\"field$it\":\"Airframe detail fixture text\"" }
        val output = ByteArrayOutputStream()
        var rawSize = 0
        GZIPOutputStream(output).bufferedWriter().use { writer ->
            fun write(text: String) {
                writer.write(text)
                rawSize += text.length
            }
            write(prefix + "\"aircraft\":[")
            for (id in 1..count) {
                if (id > 1) write(",")
                write("{\"id\":$id,\"manufacturer\":\"Test\",\"model\":\"X\"$fields}")
            }
            write("]$suffix")
        }
        assertTrue(rawSize > 29_609_464)
        val packed = withIntegrity(output.toByteArray(), rawSize, manifest)
        var received = 0
        SnapshotProtocol.readRecords(packed, manifest) { record ->
            assertEquals("aircraft", record.kind)
            assertEquals((++received).toLong(), record.id)
        }
        assertEquals(count, received)
    }
    @Test fun duplicatesDraftsAndPrivateCollectionsAreRejected() {
        val duplicate = document()
        duplicate.getJSONArray("aircraft").put(duplicate.getJSONArray("aircraft").getJSONObject(0))
        rejects { read(duplicate) }
        val private = document().put("users", JSONArray())
        rejects { read(private) }
        val draft = document()
        draft.getJSONArray("history").put(JSONObject().put("id", 1).put("aircraft_id", 1).put("title", "Draft").put("is_published", false))
        rejects { read(draft) }
    }
}
