"""Mirrors of the zlib release tarballs, for ``Source.mirrors``.

Every recipe that builds or links zlib pins a tarball from
https://zlib.net/fossils/. zlib.net intermittently answers GitHub-hosted
runners with something other than the tarball - a different, wrong digest on
every attempt - which failed libzlib and libpng builds on several branches on
2026-12-18. These are other places the same bytes are published; each digest
below was checked against the zlib.net pin before it was listed:

* upstream's own GitHub release assets (madler/zlib), which exist from 1.2.12
  on: 1.2.13 -> b3a24de9..., 1.3.1 -> 9a93b2b7...;
* the libpng project's SourceForge file area, which carries the older
  releases: 1.2.8 -> 36658cb7..., 1.2.11 -> c3e5e9fd....

GitHub's auto-generated /archive/ tarballs are not mirrors: they are packed by
GitHub, not by upstream, and their digests differ.
"""

# version -> URLs other than zlib.net/fossils that serve the identical tarball.
_MIRRORS = {
    "1.2.8": ("https://downloads.sourceforge.net/project/libpng/zlib/1.2.8/"
              "zlib-1.2.8.tar.gz",),
    "1.2.11": ("https://downloads.sourceforge.net/project/libpng/zlib/1.2.11/"
               "zlib-1.2.11.tar.gz",),
    "1.2.13": ("https://github.com/madler/zlib/releases/download/v1.2.13/"
               "zlib-1.2.13.tar.gz",),
    "1.3.1": ("https://github.com/madler/zlib/releases/download/v1.3.1/"
              "zlib-1.3.1.tar.gz",),
}


def zlib_mirrors(version):
    """The mirrors known for ``version``; a version with none gets ``()``."""
    return _MIRRORS.get(version, ())
