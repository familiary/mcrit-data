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
        # One attempt per URL here; NetworkRetryTest covers the retries.
        patch = mock.patch.object(fetch, "NETWORK_RETRY_DELAYS", ())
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


class NetworkRetryTest(unittest.TestCase):
    """fetch._network repeats a failed transfer, then gives up loudly."""

    def run_with(self, outcomes):
        calls, sleeps = [], []

        def run(cmd, check=False, **_kwargs):
            calls.append(cmd)
            code = outcomes[len(calls) - 1]
            if code:
                raise subprocess.CalledProcessError(code, cmd)
            return subprocess.CompletedProcess(cmd, 0)

        with mock.patch.object(fetch.subprocess, "run", side_effect=run), \
                mock.patch.object(fetch.time, "sleep", side_effect=sleeps.append), \
                mock.patch.object(fetch, "NETWORK_RETRY_DELAYS", (5, 7)):
            try:
                fetch._network(["git", "fetch", "origin", "v1"])
            finally:
                self.calls, self.sleeps = calls, sleeps

    def test_succeeds_first_time_without_waiting(self):
        self.run_with([0])
        self.assertEqual(len(self.calls), 1)
        self.assertEqual(self.sleeps, [])

    def test_retries_after_a_failure(self):
        self.run_with([128, 0])
        self.assertEqual(len(self.calls), 2)
        self.assertEqual(self.sleeps, [5])

    def test_raises_after_the_last_attempt(self):
        with self.assertRaises(subprocess.CalledProcessError):
            self.run_with([128, 22, 128])
        self.assertEqual(len(self.calls), 3)
        self.assertEqual(self.sleeps, [5, 7])

    def test_git_fetch_and_curl_go_through_it(self):
        source = open(fetch.__file__).read()
        self.assertNotIn('subprocess.run(["curl"', source)
        self.assertIn('_network(["git", "-C", workspace, "fetch"', source)
        self.assertIn('_network(["git", "-C", workspace, "submodule", "update"', source)


if __name__ == "__main__":
    unittest.main()
