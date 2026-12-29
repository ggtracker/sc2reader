import os
import subprocess
import sys
import tempfile
import unittest

# The cache is set up when sc2reader is imported, so each case needs a new process.
# Two resources with a limit of one also check that the limit is used.
SCRIPT = """
import sc2reader
factory = sc2reader._defaultFactory
sc2reader.factories.SC2Factory.load_remote_resource_contents = (
    lambda self, url, **options: url.encode()
)
for name in ("a", "b", "b"):
    url = "http://depot.example/" + name
    assert factory.load_remote_resource_contents(url) == url.encode()
print(type(factory).__name__, len(factory.cache_dict))
"""


class TestCacheEnvironment(unittest.TestCase):
    def run_with(self, **variables):
        result = subprocess.run(
            [sys.executable, "-c", SCRIPT],
            env={**os.environ, **variables},
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.split()

    def test_max_size(self):
        output = self.run_with(SC2READER_CACHE_DIR="", SC2READER_CACHE_MAX_SIZE="1")
        self.assertEqual(output, ["DictCachedSC2Factory", "1"])

    def test_max_size_and_dir(self):
        with tempfile.TemporaryDirectory() as cache_dir:
            output = self.run_with(
                SC2READER_CACHE_DIR=cache_dir, SC2READER_CACHE_MAX_SIZE="1"
            )
        self.assertEqual(output, ["DoubleCachedSC2Factory", "1"])


if __name__ == "__main__":
    unittest.main()
