"""Normalize one offline upstream cgminer SUMMARY JSON response. MIT."""
import argparse
import json
import math
import sys

from readiness import MAX_INPUT_BYTES, _unique_object


def _integer(value, name, maximum=2**63 - 1):
    if type(value) is not int or not 0 <= value <= maximum:
        raise ValueError(name + " must be a nonnegative bounded integer")
    return value


def _single(document, name):
    value = document.get(name)
    if not isinstance(value, list) or len(value) != 1 or not isinstance(value[0], dict):
        raise ValueError(name + " must contain exactly one object")
    return value[0]


def normalize(document):
    """Validate the narrow SUMMARY dialect; retain no device identity or credentials.

    MHS av is decimal megahashes/second, not a rolling-window rate. Status
    success is a command result, not a miner health or authenticity assertion.
    """
    if not isinstance(document, dict):
        raise ValueError("response must be an object")
    if type(document.get("id")) is not int or document["id"] != 1:
        raise ValueError("complete upstream response id must be 1")
    status = _single(document, "STATUS")
    if status.get("STATUS") != "S" or type(status.get("Code")) is not int or status["Code"] != 11:
        raise ValueError("successful SUMMARY status with Code 11 required")
    when = _integer(status.get("When"), "When")
    summary = _single(document, "SUMMARY")
    if "GHS av" in summary:
        raise ValueError("GHS av SUMMARY dialect is unsupported; do not guess units")
    elapsed = _integer(summary.get("Elapsed"), "Elapsed", 2**53 - 1)
    accepted = _integer(summary.get("Accepted"), "Accepted")
    rejected = _integer(summary.get("Rejected"), "Rejected")
    rate = summary.get("MHS av")
    try:
        valid = type(rate) in (int, float) and math.isfinite(rate) and rate >= 0
        hashes = rate * 1_000_000.0 if valid else float("nan")
        valid = valid and math.isfinite(hashes)
    except OverflowError:
        valid = False
    if not valid:
        raise ValueError("MHS av and converted hash rate must be finite and nonnegative")
    return {
        "schema_version": 1,
        "dialect": "cgminer-summary-mhs",
        "hashrate_average_hps": hashes,
        "uptime_seconds": elapsed,
        "accepted_shares": accepted,
        "rejected_shares": rejected,
        "power_w": None,
        "temperature_c": None,
        "source_request_time_unix_seconds": when,
        "measurement_time": None,
        "freshness_verified": False,
        "authenticity_verified": False,
        "device_access": False,
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("response", help="UTF-8 JSON response, maximum 4 MiB")
    args = parser.parse_args(argv)
    try:
        with open(args.response, "rb") as stream:
            raw = stream.read(MAX_INPUT_BYTES + 1)
        if len(raw) > MAX_INPUT_BYTES:
            raise ValueError("response exceeds 4 MiB")
        result = normalize(json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object))
    except (OSError, ValueError, RecursionError) as exc:
        parser.exit(2, "error: " + str(exc) + "\n")
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
