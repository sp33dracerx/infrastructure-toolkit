# Offline Modbus point-map validator

Validate a declared register layout before building a read-only adapter. Python 3.10+, standard library only, existing MIT project license. Run from the repository root; no installation, credentials or device connection is needed.

Save this synthetic fixture as `map.json`:

```json
{"points":[
  {"id":"temperature","device":"synthetic_pump","table":"input","address":0,"type":"s16","word_order":"single","scale":0.1,"offset":0,"unit":"degC"},
  {"id":"power","device":"synthetic_pump","table":"input","address":1,"type":"f32","word_order":"big","scale":1,"offset":0,"unit":"kW"}
]}
```

```sh
python modbus_map.py map.json
python -m unittest discover -s tests -v
```

The CLI returns sorted JSON with register widths 1 and 2, inclusive end addresses 0 and 2, and read-function metadata 4. Exit 0 means the declared layout passed validation; exit 2 means input/schema/layout error. Errors produce no partial JSON report. The Python API is `modbus_map.validate(plan)` and raises `ValueError` on invalid input. It does not mutate the input.

## Explicit conventions

The top-level object contains exactly `points`, a nonempty list of at most 10,000 records. Every point requires exactly these fields:

| Field | Contract |
| --- | --- |
| `id` | Globally unique ASCII letters, digits, underscore or hyphen, 1..64 characters |
| `device` | Same identifier syntax; a layout namespace, not a network endpoint or verified slave/Unit ID |
| `table` | `holding` or `input`; report read-function metadata 3 or 4 respectively |
| `address` | Integer zero-based PDU register offset, 0..65535, with the entire point fitting the range; booleans rejected |
| `type` | `u16`/`s16`: one register; `u32`/`s32`/`f32`: two registers |
| `word_order` | `single` for one register; `big` (high word at lower address) or `little` (low word at lower address) for two registers |
| `scale`, `offset` | Finite JSON numbers, no booleans; scale must be nonzero; negative scale allowed |
| `unit` | 1..64 printable characters with no surrounding whitespace; use `1` for dimensionless |

Address numbers are literal PDU offsets. Numeric 40001 means offset 40001, never automatically offset 0. String labels such as `"40001"` are rejected. Convert vendor reference labels explicitly before using this schema. Type widths are derived, so contradictory user-supplied widths cannot be accepted.

This original schema declares unsigned integers, signed integers and binary32 intent without decoding any bytes. The declared engineering-value convention is `decoded_raw * scale + offset`; the validator only checks metadata shape and finiteness. It neither evaluates that expression nor verifies physical units, calibration or dimensional consistency. Free-text unit spelling is retained without conversion.

Overlapping inclusive spans are rejected within each `(device, table)` namespace, even if intended as aliases. Adjacent spans are accepted. Equal addresses in separate namespaces are accepted; this does not prove underlying physical memory is separate. Rows sort by device, table, address, then id. Byte-swapped registers, coils, discrete inputs, bitfields, strings, 64-bit values and aliases are unsupported. No packet construction, polling, decoding or writes are implemented.

## Source ledger and applicability

Reviewed 2026-12-16 UTC: Modbus Organization, [Application Protocol Specification V1.1b3](https://www.modbus.org/file/secure/modbusprotocolspecification.pdf), published April 26, 2012. Sections 4.2–4.4 and 6.3–6.4 establish 16-bit registers, zero-based PDU addressing, register high-byte-first transmission, and holding/input read functions 03/04. The document permits overlapping underlying table memory. The application mapping depends on the device.

The type vocabulary, multiregister word-order labels, affine metadata and overlap policy above are original tool conventions. Do not infer a vendor's multiregister representation from the protocol's within-register byte order. Obtain the exact manufacturer map/version and verify its representation separately. A layout pass cannot authenticate those assertions or establish device support, permissions, operating limits or safety.

The public specification was read for technical facts and linked, not redistributed. Its publication does not grant blanket redistribution permission; no source text, tables, vendor maps or paid standards are bundled. No upstream data service is called at runtime, so API credentials, request rate limits and measurement/fetch timestamps are not applicable to validation results. Source review time does not imply fresh equipment data.

## Verification and limits

Eight synthetic test methods cover widths and address boundaries, overlap/adjacency, independent namespaces, malformed metadata, duplicate IDs/JSON fields, size/schema limits, deterministic immutable output and actual CLI success/error paths. No live integration or field evidence is claimed. CLI input is capped at 4 MiB with duplicate JSON keys rejected; these bounds are not a hostile-input resource sandbox. Passing this validator is not commissioning, protection validation or equipment authorization.
