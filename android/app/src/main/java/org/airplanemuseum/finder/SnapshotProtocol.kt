package org.airplanemuseum.finder

import android.util.JsonReader
import android.util.JsonToken
import org.json.JSONArray
import org.json.JSONObject
import java.io.FilterInputStream
import java.io.InputStream
import java.security.MessageDigest
import java.util.zip.GZIPInputStream

object SnapshotProtocol {
    val kinds = listOf("aircraft", "museums", "exhibits", "types", "facts", "history")
    private val metadata = listOf("schema_version", "catalog_id", "generated_at", "source")
    private val documentKeys = (kinds + metadata).toSet()
    private val requiredText = mapOf(
        "aircraft" to listOf("manufacturer", "model"),
        "museums" to listOf("name", "country"),
        "facts" to listOf("fact"),
        "history" to listOf("title"),
        "types" to listOf("display_name", "description"),
    )
    const val MAX_PACKED = 16 * 1024 * 1024
    const val MAX_RAW = 64 * 1024 * 1024

    fun readLimited(stream: InputStream, maximum: Int): ByteArray {
        val output = java.io.ByteArrayOutputStream()
        val buffer = ByteArray(16384)
        while (true) {
            val n = stream.read(buffer)
            if (n < 0) break
            require(output.size() + n <= maximum) { "Download exceeds the supported size." }
            output.write(buffer, 0, n)
        }
        return output.toByteArray()
    }

    // The consumer must discard any emitted rows if the full document fails validation.
    fun readRecords(bytes: ByteArray, manifest: JSONObject, consume: (CatalogRecord) -> Unit) {
        require(manifest.getInt("schema_version") == 1) { "Update the app to read this catalog version." }
        require(bytes.size <= MAX_PACKED && bytes.size == manifest.getInt("byte_size")) {
            "Incomplete download; previous catalog retained."
        }
        val hash = MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) }
        require(hash == manifest.getString("sha256") && hash == manifest.getString("revision")) { "Catalog checksum mismatch." }
        val rawSize = manifest.getInt("uncompressed_size")
        require(rawSize in 1..MAX_RAW) { "Catalog size mismatch." }
        val expected = manifest.getJSONObject("counts")
        val identities = kinds.associateWith { mutableSetOf<Long>() }
        val references = listOf("aircraft", "museums", "types").associateWith { mutableSetOf<Long>() }
        val seen = mutableSetOf<String>()

        val raw = SizedStream(GZIPInputStream(bytes.inputStream()), rawSize)
        JsonReader(raw.reader(Charsets.UTF_8)).use { reader ->
            reader.beginObject()
            while (reader.hasNext()) {
                val key = reader.nextName()
                require(key in documentKeys && seen.add(key)) { "Invalid catalog field." }
                if (key == "schema_version") {
                    require(reader.nextInt() == 1) { "Update the app to read this catalog version." }
                } else if (key in metadata) {
                    require(reader.nextString() == manifest.getString(key)) { "Catalog metadata mismatch." }
                } else {
                    val ids = identities.getValue(key)
                    val count = expected.getInt(key)
                    require(count in 0..200000) { "Invalid catalog record count." }
                    reader.beginArray()
                    while (reader.hasNext()) {
                        require(ids.size < count) { "Catalog record count mismatch." }
                        val row = readObject(reader)
                        val recordId = id(row)
                        require(ids.add(recordId)) { "Duplicate catalog ID." }
                        validateRecord(key, row, references)
                        consume(CatalogRecord(key, recordId, row.toString()))
                    }
                    reader.endArray()
                    require(ids.size == count) { "Catalog record count mismatch." }
                }
            }
            reader.endObject()
            require(seen == documentKeys && reader.peek() == JsonToken.END_DOCUMENT) { "Invalid catalog document." }
            require(raw.bytesRead == rawSize) { "Catalog size mismatch." }
        }
        for ((kind, ids) in references) {
            require(identities.getValue(kind).containsAll(ids)) { "Broken catalog relationship." }
        }
    }

    private fun id(row: JSONObject, field: String = "id"): Long {
        val value = row.get(field)
        require(value is Int || value is Long) { "Invalid record ID." }
        return (value as Number).toLong().also { require(it > 0 && it <= Int.MAX_VALUE) }
    }

    private fun validateRecord(kind: String, row: JSONObject, references: Map<String, MutableSet<Long>>) {
        if (kind == "types" || kind == "history") require(row.opt("is_published") == true) { "Unpublished data rejected." }
        if (kind == "facts") require(row.opt("is_active") != false)
        requiredText[kind]?.forEach { require(row.opt(it) is String) { "Invalid text field." } }
        fun reference(field: String, target: String) {
            if (row.has(field) && !row.isNull(field)) references.getValue(target).add(id(row, field))
        }
        when (kind) {
            "exhibits" -> {
                require(row.has("aircraft_id") && row.has("museum_id"))
                reference("aircraft_id", "aircraft")
                reference("museum_id", "museums")
            }
            "history" -> {
                require(row.has("aircraft_id") && !row.isNull("aircraft_id"))
                reference("aircraft_id", "aircraft")
            }
            "facts" -> reference("aircraft_id", "aircraft")
            "aircraft" -> reference("type_id", "types")
        }
    }

    private fun readObject(reader: JsonReader): JSONObject {
        val result = JSONObject()
        reader.beginObject()
        while (reader.hasNext()) result.put(reader.nextName(), readValue(reader))
        reader.endObject()
        return result
    }

    private fun readValue(reader: JsonReader): Any = when (reader.peek()) {
        JsonToken.BEGIN_OBJECT -> readObject(reader)
        JsonToken.BEGIN_ARRAY -> JSONArray().apply {
            reader.beginArray()
            while (reader.hasNext()) put(readValue(reader))
            reader.endArray()
        }
        JsonToken.STRING -> reader.nextString()
        JsonToken.BOOLEAN -> reader.nextBoolean()
        JsonToken.NUMBER -> reader.nextString().let { it.toLongOrNull() ?: it.toDouble() }
        JsonToken.NULL -> {
            reader.nextNull()
            JSONObject.NULL
        }
        else -> error("Invalid catalog record value.")
    }

    private class SizedStream(input: InputStream, private val expectedSize: Int) : FilterInputStream(input) {
        var bytesRead = 0
            private set

        override fun read(): Int = super.read().also { if (it >= 0) count(1) }

        override fun read(bytes: ByteArray, offset: Int, length: Int): Int =
            super.read(bytes, offset, length).also { if (it > 0) count(it) }

        private fun count(size: Int) {
            bytesRead += size
            require(bytesRead <= expectedSize) { "Catalog size mismatch." }
        }
    }
}
