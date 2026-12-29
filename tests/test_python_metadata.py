"""Exercise the optional Python metadata sources without running all collectors."""

import importlib.util
import shlex
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from gathermetadata.__main__ import Recorder, _recordables


class PythonMetadataTests(unittest.TestCase):
    """Check that Python metadata comes from the running environment."""

    def test_pip_list(self):
        """Keep the existing JSON output and collect package locations separately."""
        self.assertEqual(_recordables["pip-list"], "pip list --format json")
        args = shlex.split(_recordables["pip-list-verbose"])
        self.assertEqual(args[:4], [sys.executable, "-m", "pip", "list"])
        self.assertIn("--verbose", args)
        self.assertIn("--no-index", args)
        self.assertIn("--disable-pip-version-check", args)

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "NumPy is optional")
    def test_numpy_config(self):
        """Run the NumPy collector alone and check that it saves the build information."""
        with TemporaryDirectory() as directory:
            result = Recorder(outdir=directory, timeout=30).record("numpy-config", _recordables["numpy-config"])
            self.assertEqual(result["shell"][0], sys.executable)
            self.assertEqual(result["return_code"], 0)
            output = Path(result["stdout_file"]).read_bytes().splitlines()
            self.assertGreater(len(output), 1)
            self.assertRegex(output[0], rb"^\d+\.\d+")
