"""fetch.download() falls back to Source.mirrors only on a failed pin."""

import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from corpus import config, fetch  # noqa: E402

GOOD = b"the real tarball"
GOOD_SHA = hashlib.sha256(GOOD).hexdigest()
PRIMARY = "https://zlib.net/fossils/zlib-1.3.1.tar.gz"
MIRROR = "https://github.com/madler/zlib/releases/download/v1.3.1/zlib-1.3.1.tar.gz"


class DownloadMirrorTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(prefix="corpus-fetch-")
        self.addCleanup(shutil.rmtree, self.tmp, True)
        for name in ("DOWNLOAD_DIR", "SOURCE_DIR", "ARTIFACT_DIR", "REPORT_DIR"):
            patch = mock.patch.object(config, name, os.path.join(self.tmp, name))
            patch.start()
            self.addCleanup(patch.stop)
        self.calls = []

    def serve(self, bodies):
        """Fake curl: write bodies[url] to the -o target, or fail for None."""
        def run(cmd, check=False, **_kwargs):
            url = cmd[-1]
            target = cmd[cmd.index("-o") + 1]
            self.calls.append(url)
            body = bodies[url]
            if body is None:
                raise subprocess.CalledProcessError(22, cmd)
            with open(target, "wb") as handle:
                handle.write(body)
            return subprocess.CompletedProcess(cmd, 0)
        return mock.patch.object(fetch.subprocess, "run", side_effect=run)

    def test_primary_that_matches_never_touches_the_mirror(self):
        with self.serve({PRIMARY: GOOD, MIRROR: GOOD}):
            path, digest = fetch.download(PRIMARY, GOOD_SHA, (MIRROR,))
        self.assertEqual(digest, GOOD_SHA)
        self.assertEqual(self.calls, [PRIMARY])

    def test_wrong_body_from_primary_falls_back_to_the_mirror(self):
        # What zlib.net did to the runners: a page, not the tarball, twice.
        with self.serve({PRIMARY: b"<html>challenge</html>", MIRROR: GOOD}):
            path, digest = fetch.download(PRIMARY, GOOD_SHA, (MIRROR,))
        self.assertEqual(digest, GOOD_SHA)
        self.assertEqual(self.calls, [PRIMARY, PRIMARY, MIRROR])
        # Cached under the primary URL's name, so provenance's "archive"
        # field reads the same whichever URL served the bytes.
        self.assertEqual(os.path.basename(path), "zlib-1.3.1.tar.gz")
        with open(path, "rb") as handle:
            self.assertEqual(handle.read(), GOOD)

    def test_curl_failure_on_primary_falls_back_to_the_mirror(self):
        with self.serve({PRIMARY: None, MIRROR: GOOD}):
            _, digest = fetch.download(PRIMARY, GOOD_SHA, (MIRROR,))
        self.assertEqual(digest, GOOD_SHA)

    def test_mirror_with_the_wrong_digest_is_refused_too(self):
        with self.serve({PRIMARY: b"page", MIRROR: b"another page"}):
            with self.assertRaises(fetch.FetchError) as caught:
                fetch.download(PRIMARY, GOOD_SHA, (MIRROR,))
        self.assertIn(PRIMARY, str(caught.exception))
        self.assertIn(MIRROR, str(caught.exception))

    def test_without_mirrors_behaviour_is_unchanged(self):
        with self.serve({PRIMARY: b"page"}):
            with self.assertRaisesRegex(fetch.FetchError, "sha256 mismatch"):
                fetch.download(PRIMARY, GOOD_SHA)
        with self.serve({PRIMARY: None}):
            with self.assertRaises(subprocess.CalledProcessError):
                fetch.download(PRIMARY, GOOD_SHA)


class ZlibMirrorPinsTest(unittest.TestCase):
    def test_every_zlib_net_source_has_a_mirror(self):
        from corpus import recipes

        missing = []
        for name, recipe in recipes.all_recipes().items():
            sources = [recipe.source] + list((recipe.extra_sources or {}).values())
            for source in sources:
                if source and source.url and "zlib.net" in source.url and not source.mirrors:
                    missing.append(name)
        self.assertEqual(missing, [])


if __name__ == "__main__":
    unittest.main()
