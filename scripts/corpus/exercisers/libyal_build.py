"""Build a libyal library as one DLL, local dependencies compiled in.

libyal's release tarballs bundle their dependencies (libcerror, libuna and so
on) as copies synchronised by synclibs.sh, and their Windows route is
autogen.ps1 (fill in the *.h.in templates) followed by a converted Visual
Studio solution that defines HAVE_LOCAL_<DEP> for every one of them, so the
result is a single DLL with the dependencies inside it. The git tree has none
of those copies and carries the old VS2008 .vcproj only, so this does the same
two steps directly: assemble the tree from pinned dependency checkouts, fill in
the templates exactly as autogen.ps1 does, and compile every source into one
DLL with the defines the project file carries.

    python libyal_build.py --root SRC --library libbfio --toolchain msvc \\
        --dep libcerror=PATH [--dep ...] --out build-x64 [--cc gcc]

Nothing here is specific to libbfio beyond what --library and --dep say.
"""

import argparse
import glob
import os
import re
import shutil
import subprocess
import sys


def _version(configure_ac):
    # autogen.ps1: the fifth line of configure.ac, "[20240414],".
    with open(configure_ac, encoding="utf-8") as handle:
        line = handle.read().splitlines()[4]
    return re.sub(r"[\s\[\],]", "", line)


def _fill(template, target, substitutions):
    with open(template, encoding="utf-8") as handle:
        text = handle.read()
    for pattern, value in substitutions:
        text = re.sub(pattern, value, text)
    with open(target, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)


def generate(root, library, version):
    """autogen.ps1, step for step."""
    inc = os.path.join(root, "include", library)
    version_sub = [("@VERSION@", version)]
    zero_sub = [("@[A-Z0-9_]*@", "0")]
    shutil.copyfile(os.path.join(root, "include", library + ".h.in"),
                    os.path.join(root, "include", library + ".h"))
    _fill(os.path.join(inc, "definitions.h.in"),
          os.path.join(inc, "definitions.h"), version_sub)
    _fill(os.path.join(inc, "features.h.in"),
          os.path.join(inc, "features.h"), zero_sub)
    _fill(os.path.join(inc, "types.h.in"),
          os.path.join(inc, "types.h"), zero_sub)
    _fill(os.path.join(root, "common", "types.h.in"),
          os.path.join(root, "common", "types.h"), [("@PACKAGE@", library)])
    _fill(os.path.join(root, library, library + "_definitions.h.in"),
          os.path.join(root, library, library + "_definitions.h"), version_sub)


def bring_in(root, name, path):
    """synclibs.sh: the dependency's sources, plus its definitions header."""
    destination = os.path.join(root, name)
    os.makedirs(destination, exist_ok=True)
    for pattern in ("*.c", "*.h"):
        for source in glob.glob(os.path.join(path, name, pattern)):
            shutil.copy(source, destination)
    _fill(os.path.join(path, name, name + "_definitions.h.in"),
          os.path.join(destination, name + "_definitions.h"),
          [("@VERSION@", _version(os.path.join(path, "configure.ac")))])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--library", required=True)
    parser.add_argument("--toolchain", choices=("msvc", "mingw"), required=True)
    parser.add_argument("--dep", action="append", default=[],
                        help="NAME=PATH of a pinned dependency checkout")
    parser.add_argument("--out", required=True)
    parser.add_argument("--cc", default="gcc")
    args = parser.parse_args()

    root = os.path.abspath(args.root)
    library = args.library
    deps = [d.split("=", 1) for d in args.dep]

    generate(root, library, _version(os.path.join(root, "configure.ac")))
    for name, path in deps:
        bring_in(root, name, path)

    out = os.path.join(root, args.out)
    os.makedirs(out, exist_ok=True)
    sources = []
    for directory in [library] + [name for name, _ in deps]:
        sources.extend(sorted(glob.glob(os.path.join(root, directory, "*.c"))))

    # The preprocessor definitions of upstream's own msvscpp project, which
    # is what the Windows route builds with: Unicode character set,
    # HAVE_LOCAL_<DEP> for each bundled library, and the export switch.
    defines = ["_CRT_SECURE_NO_DEPRECATE", "UNICODE", "_UNICODE",
               library.upper() + "_DLL_EXPORT"]
    defines += ["HAVE_LOCAL_" + name.upper() for name, _ in deps]
    # Every bundled library's own directory too: a local dependency's header
    # is included as <libcerror_definitions.h>, which the project file's
    # AdditionalIncludeDirectories resolves the same way.
    includes = [root, os.path.join(root, "common"), os.path.join(root, "include")]
    includes += [os.path.join(root, name) for name, _ in deps]

    if args.toolchain == "msvc":
        # /MD so the C runtime is imported, as in every MSVC recipe here;
        # /Zi + /DEBUG for a PDB; /Brepro, /OPT:NOREF and /OPT:NOICF as in the
        # CMake recipes so unreferenced and identical routines both survive.
        response = os.path.join(out, "sources.rsp")
        with open(response, "w") as handle:
            for source in sources:
                handle.write('"%s"\n' % source)
        command = (["cl", "/nologo", "/LD", "/MD", "/O2", "/Ob2", "/Zi", "/DNDEBUG"]
                   + ["/D" + d for d in defines] + ["/I" + i for i in includes]
                   + ["/Fo" + out + "\\", "/Fd" + os.path.join(out, library + ".pdb"),
                      "/Fe" + os.path.join(out, library + ".dll"), "@" + response,
                      "/link", "/INCREMENTAL:NO", "/DEBUG", "/Brepro",
                      "/OPT:NOREF", "/OPT:NOICF"])
    else:
        # HAVE_WINDOWS_H is what config.h would say; without it
        # config_winapi.h never includes <windows.h>, WINAPI stays undefined
        # and the library builds as POSIX code against a Windows target.
        # HAVE_OFF64_T because mingw-w64's <wchar.h> declares off64_t itself
        # and types.h would otherwise typedef it a second time as int64_t.
        command = ([args.cc, "-O2", "-shared", "-DNDEBUG", "-DHAVE_WINDOWS_H",
                    "-DHAVE_OFF64_T=1", "-DHAVE_SYS_TYPES_H=1",
                    "-DHAVE_STDINT_H=1", "-DHAVE_INTTYPES_H=1"]
                   + ["-D" + d for d in defines] + ["-I" + i for i in includes]
                   + sources + ["-o", os.path.join(out, library + ".dll")])
    print(" ".join(command))
    sys.exit(subprocess.call(command, cwd=root))


if __name__ == "__main__":
    main()
