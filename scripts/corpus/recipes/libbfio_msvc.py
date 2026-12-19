"""libbfio built with MSVC, beside the MinGW build of the same commits.

The compiler behind libbfio in the wild is MSVC: it is the library of the
FTK-Imager-lookalike DLLs and of most Windows builds of the libyal tools,
whose own Windows route is a Visual Studio solution. Same pinned sources and
the same helper as libbfio.py, so the two artefacts differ in the compiler.

Compiled with cl directly rather than through upstream's solution. The git
tree at this commit holds only the VS2008 .vcproj files, which MSBuild cannot
read; upstream converts them with vstools at build time. The helper applies
the same preprocessor definitions the project file carries instead, and takes
/MD /O2 /Ob2 /Zi as the CMake-based MSVC recipes here do, with /Brepro
/OPT:NOREF /OPT:NOICF so unreferenced and identical routines both survive.
"""

from ..recipe import Artifact, BuildStep, Recipe
from .libbfio import RELEASE, dep_args, sources


def _libbfio_msvc():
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
                      "--root . --library libbfio --toolchain msvc "
                      "--out build-{arch} " + dep_args()),
            BuildStep("dir build-{arch}", allow_failure=True),
        ],
        artifacts=[Artifact(path="build-{arch}/libbfio.dll",
                            component="libbfio.dll",
                            pdb="build-{arch}/libbfio.pdb")],
        toolchains=["msvc_x86", "msvc_x64"],
        build_flags="/MD /O2 /Ob2 /Zi, Unicode (UNICODE _UNICODE), "
                    "HAVE_LOCAL_* for the nine bundled libraries; /DEBUG "
                    "/Brepro /OPT:NOREF /OPT:NOICF at link",
        notes="The same commits and definitions as the MinGW recipe, "
              "compiled with cl directly because the tree carries only "
              "VS2008 project files. Built against the DLL runtime, so the "
              "MSVC C runtime is imported rather than linked in and stays "
              "attributed to data/MSVC.",
    )


RECIPES = {
    "libbfio_20240414_msvc": _libbfio_msvc(),
}
