from contextlib import redirect_stderr, redirect_stdout
import io
import json
import subprocess
import unittest
from unittest.mock import patch

from scripts import thermal_snapshot as thermal


class ThermalSnapshotTests(unittest.TestCase):
    def test_numeric_and_unsupported_fields_across_gpus(self) -> None:
        rows = thermal.parse_measurements(
            "0, 65, 78, 2184, 38.25\n1, [Not Supported], N/A, 2100, [N/A]\n")
        self.assertEqual(rows[0]["temperatureC"], 65)
        self.assertEqual(rows[0]["graphicsClockMHz"], 2184)
        self.assertEqual(rows[1]["index"], 1)
        self.assertIsNone(rows[1]["temperatureC"])
        self.assertIsNone(rows[1]["powerW"])

    def test_malformed_missing_and_nonfinite_data_fail_closed(self) -> None:
        for value in ("", "0,65", "0,nan,10,2200,30", "0,65,10,inf,30",
                      "0,65,-1,2200,30", "0.5,65,10,2200,30",
                      "N/A,65,10,2200,30", "0,unknown,10,2200,30"):
            with self.subTest(value=value), self.assertRaises(RuntimeError):
                thermal.parse_measurements(value)

    def test_collect_only_issues_a_read_query(self) -> None:
        reply = subprocess.CompletedProcess([], 0, "0,65,10,2184,30\n", "")
        with patch.object(thermal.subprocess, "run", return_value=reply) as run:
            thermal.collect()
        command = run.call_args.args[0]
        self.assertEqual(command[0], "nvidia-smi")
        self.assertTrue(command[1].startswith("--query-gpu="))
        self.assertEqual(len(command), 3)
        self.assertNotIn("uuid", command[1])
        self.assertNotIn("serial", command[1])

    def test_finite_sampling_outputs_json_and_has_no_trailing_sleep(self) -> None:
        output = io.StringIO()
        with patch.object(thermal, "collect", return_value=[{"index": 0}]), \
             patch.object(thermal.time, "sleep") as sleep, redirect_stdout(output):
            self.assertEqual(thermal.main(["--samples", "2", "--interval", "0.1"]), 0)
        rows = [json.loads(line) for line in output.getvalue().splitlines()]
        self.assertEqual(len(rows), 2)
        self.assertEqual(set(rows[0]), {"observedAt", "gpus"})
        sleep.assert_called_once_with(0.1)

    def test_failed_query_does_not_echo_vendor_diagnostics(self) -> None:
        reply = subprocess.CompletedProcess([], 1, "PRIVATE_FIXTURE", "PRIVATE_FIXTURE")
        output, error = io.StringIO(), io.StringIO()
        with patch.object(thermal.subprocess, "run", return_value=reply), \
             redirect_stdout(output), redirect_stderr(error):
            self.assertEqual(thermal.main([]), 1)
        self.assertEqual(output.getvalue(), "")
        self.assertNotIn("PRIVATE_FIXTURE", error.getvalue())

    def test_absent_driver_and_timeout_produce_clean_errors(self) -> None:
        for error in (FileNotFoundError(), subprocess.TimeoutExpired("nvidia-smi", 10)):
            output = io.StringIO()
            with patch.object(thermal, "collect", side_effect=error), redirect_stderr(output):
                self.assertEqual(thermal.main([]), 1)
            self.assertTrue(output.getvalue())

    def test_invalid_sampling_options_never_query_gpu(self) -> None:
        for arguments in (["--samples", "0"], ["--samples", "86401"],
                          ["--interval", "nan"], ["--interval", "-1"],
                          ["--interval", "3601"]):
            with self.subTest(arguments=arguments), patch.object(thermal, "collect") as collect, \
                 redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                thermal.main(arguments)
            collect.assert_not_called()


if __name__ == "__main__":
    unittest.main()
