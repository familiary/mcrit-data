"""libbfio - libyal's basic file I/O abstraction, with its bundled libraries.

No coverage exists in the corpus today. libbfio is the file layer under the
libyal forensic parsers (libewf, libvmdk, libvhdi and others) and ships inside
tools built on them.

Pinned to git commits, not the release tarball. The 20240414 release is the
commit below ("Changes for deployment", 2024-04-14) and the tarball is that
tree plus copies of eight libyal libraries - libcerror, libcthreads, libcdata,
libclocale, libcnotify, libcsplit, libuna, libcfile and libcpath - that
synclibs.sh pulls in at release time. The git tree carries none of them, so
each is pinned here to its own release commit of the same days (20240413 for
libcerror and libcthreads, 20240414 for the rest) and compiled into the DLL
the way upstream's Windows build does with HAVE_LOCAL_<LIBRARY> defined. What
upstream does for the two steps in between is in
exercisers/libyal_build.py, which says where each line comes from. Everything
in the DLL is attributed to this family, because that is how it is met in
binaries: the bundled libraries are not separately linkable.

Built from upstream's own sources by compiling them straight into the DLL,
without configure and libtool, so the MinGW artefacts do not come from the
autotools route and carry the same preprocessor definitions the MSVC ones do
(Unicode character set included, as upstream's Windows project sets).
"""

from ..recipe import Artifact, BuildStep, Recipe, Source

RELEASE = "20240414"
_COMMIT = "2bde498a8fbe0155fc7fbcd9c56de7cadc2dcb8d"

# Release commits of the libraries bundled by synclibs.sh at that release.
_DEPS = {
    "libcerror": "9b13d0ca59dcc83f94eef7c6c4e99c46b84550c8",
    "libcthreads": "b80e4921334bfe06eb3ac3a9ea0912e06c6ad31e",
    "libcdata": "ed66801e97c516c405486508d280fda3e8114e9d",
    "libclocale": "45b989bec6c5578b762f5b13dbce03aa2e999426",
    "libcnotify": "d1bd4e920356ecd29c66f4d21bb36fa2834dbf31",
    "libcsplit": "b4baf41a06421aaf725b11ebed8c040ad34e8761",
    "libuna": "ee21db63eed2820396cff0a7442e408c028535f2",
    "libcfile": "538ec50e581a3b7e136ab0d1a3731b0475680450",
    "libcpath": "fcc7645b094e904cfb57ce5eb9e7515ad12b420f",
}


def sources():
    main = Source(git_url="https://github.com/libyal/libbfio.git",
                  git_ref=_COMMIT)
    extra = {name: Source(git_url="https://github.com/libyal/%s.git" % name,
                          git_ref=ref)
             for name, ref in _DEPS.items()}
    return main, extra


def dep_args():
    return " ".join("--dep %s={%s}" % (name, name) for name in _DEPS)


def _libbfio():
    main, extra = sources()
    return Recipe(
        family="libbfio",
        version=RELEASE,
        upstream="https://github.com/libyal/libbfio",
        license="LGPL-3.0-or-later",
        source=main,
        extra_sources=extra,
        build=[
            BuildStep("python {repo}/scripts/corpus/exercisers/libyal_build.py "
                      "--root . --library libbfio --toolchain mingw "
                      "--cc {cc} --out build-{arch} " + dep_args()),
        ],
        artifacts=[Artifact(path="build-{arch}/libbfio.dll",
                            component="libbfio.dll")],
        toolchains=["mingw_x86", "mingw_x64"],
        build_flags="-O2, Unicode (UNICODE _UNICODE), HAVE_LOCAL_* for the "
                    "nine bundled libraries, no configure",
        notes="The 20240414 release commit with the nine libyal libraries "
              "it bundles compiled in, each at its own release commit; see "
              "the recipe docstring. Same sources and preprocessor "
              "definitions as the MSVC artefact, so the pair differs in the "
              "compiler. Multi-thread support is off, as in upstream's "
              "Windows project (features.h generated with every switch 0).",
    )


RECIPES = {
    "libbfio_20240414": _libbfio(),
}
