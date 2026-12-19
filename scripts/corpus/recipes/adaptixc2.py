"""AdaptixC2 beacon agent and loader stub (mcrit-data issues #80, #201).

In scope by maintainer decision. Two things come out of this tree at
``a4b80bf370f704d6843e69433bfb5c06274f57df``:

* The **loader shellcode** upstream commits and its Go teamserver prepends to
  every built beacon DLL - ``files/stub.x86.bin`` and ``files/stub.x64.bin``,
  1023 bytes each - taken as committed blobs. That blob lands first on a
  target, so it is worth matching, and it needs no link, no configuration and
  no build, the same situation as sRDI's and donut's committed blobs.

* The **beacon agent itself**, built here as a non-operational fingerprint
  image for the HTTP transport, as both an EXE and the ``-shared`` DLL that
  underlies the shellcode delivery form, for x86 and x64.

**The beacon was recorded as not buildable, for three reasons; all three are
resolved here without touching upstream's source.** ``src_beacon/Makefile``
compiles every unit with ``-c`` and has no link rule; the link that happens is
performed by the Go teamserver (``pl_main.go``), which needs a generated
operator payload configuration; and upstream's own link line is
``-Os -s -Wl,-s,--gc-sections``, which strips the symbol table.

* **The link rule** is reproduced from ``pl_main.go`` exactly: compile the
  object list it names (``ObjectFiles`` plus the protocol's connector and the
  appropriate ``main`` variant) with the MinGW g++ the Makefile declares,
  then link. ``make all`` builds the objects; the recipe links them.
* **The configuration** is supplied empty. ``pl_main.go`` compiles
  ``files/config.tpl`` with ``-DPROFILE='"<serialised profile>"'`` and
  ``-DPROFILE_SIZE=N``; here that is ``-DPROFILE='""' -DPROFILE_SIZE=0``, so
  the agent carries no servers, no URIs, no keys - nothing an operator would
  put in it. It compiles and links, and it is inert: ``getProfile()`` returns
  an empty string and ``getProfileSize()`` returns 0.
* **Symbols are kept**: the link drops the ``-s`` and ``-Wl,-s`` from
  upstream's line (``-Os -Wl,--gc-sections -static-libgcc -mwindows``), so the
  COFF symbol table MinGW emits survives and SMDA names the agent's functions.

The image is almost entirely AdaptixC2's own code: ``Agent``, the four
``Connector`` classes, ``Crypt``, ``Commander``, ``JobsController``,
``Packer``, the BOF loader and the ``beacon_functions`` BOF API, plus the
project's own minimal ``crt``/``std``/``utils`` (not the system runtime).
The HTTP build links only ``ConnectorHTTP``; the DNS-only ``miniz`` and
``DnsCodec`` are not pulled in. **Measured**, before the compiler-runtime
filter: EXE 442/406 named x64 and 409/407 x86; shellcode DLL 426/391 x64 and
395/393 x86. The EXE and the shellcode DLL share most of their bodies by
construction - they differ only in the ``main`` entry wrapper and the PE
container - which is real intra-family sharing, not misattribution.

**Why ``producer="mingw"`` on the stubs and a real toolchain on the beacon.**
Upstream publishes no source and no build script for the stub, so its exact
compiler cannot be pinned; the blobs pad with GCC's nops (``66 2e 0f 1f 84
00`` on x64, ``66 90`` on x86) and never MSVC's ``cc`` runs, and the Makefile
compiles everything for Windows with ``x86_64-w64-mingw32-g++`` /
``i686-w64-mingw32-g++``, so the producer segment says ``mingw`` with no
version. The beacon images, by contrast, are compiled here with a known MinGW,
so they carry its real ``mingw13`` producer like every other GCC build in the
corpus.

``min_functions=7`` is the stub blobs' measured size (seven functions, the
whole of each blob, below the eight-function floor for the same reason
4g3nt47's Obfuscator is); the beacon images are far above it.
``min_named_ratio=0.5`` applies to the beacon PEs; the blobs force it to 0 in
``smdaify`` because raw position-independent code has no symbol table.

Non-operational by construction: nothing here is executed, given a C2 address,
signed or configured. The beacon is compiled and disassembled for its
function hashes and no more.
"""

from ..recipe import Artifact, BuildStep, Recipe, Source


_FILES = "AdaptixServer/extenders/beacon_agent/src_beacon/files"
_BEACON = "AdaptixServer/extenders/beacon_agent/src_beacon"

# pl_main.go's CFlags (used to compile the empty config), verbatim.
_CF = ("-c -fno-builtin -fno-unwind-tables -fno-strict-aliasing -fno-ident "
       "-fno-stack-protector -fno-exceptions -fno-asynchronous-unwind-tables "
       "-fno-strict-overflow -fno-delete-null-pointer-checks -fpermissive -w "
       "-masm=intel -fPIC")
# pl_main.go's LFlags with the two symbol-stripping flags (-s, -Wl,-s) removed,
# so the COFF symbol table survives for SMDA to read. --gc-sections is kept as
# upstream has it; without -ffunction-sections it prunes nothing here anyway.
_LF = "-Os -Wl,--gc-sections -static-libgcc -mwindows"
# pl_main.go's ObjectFiles, the units linked into every beacon regardless of
# protocol. The connector and the main variant are added per link below.
_OBJ = ["Agent", "AgentConfig", "AgentInfo", "ApiLoader", "beacon_functions",
        "bof_loader", "Boffer", "Commander", "crt", "Crypt", "Downloader",
        "Encoders", "JobsController", "MainAgent", "MemorySaver", "Packer",
        "Pivotter", "ProcLoader", "Proxyfire", "std", "utils", "WaitMask"]

_CXX = {"x64": "x86_64-w64-mingw32-g++", "x86": "i686-w64-mingw32-g++"}


def _objs(arch):
    return " ".join("objects_http/%s.%s.o" % (o, arch) for o in _OBJ)


def _config_step(arch):
    # Empty, inert operator configuration: no servers, no keys, size 0.
    return BuildStep(
        "%s %s objects_http/config.cpp -DPROFILE='\"\"' -DPROFILE_SIZE=0 "
        "-o objects_http/config_fp.%s.o" % (_CXX[arch], _CF, arch),
        cwd=_BEACON)


def _link_step(arch, kind):
    # kind "exe" links main.o into a PE; kind "sc" links main_shellcode.o
    # -shared into the DLL that upstream's stub prepends to form the shellcode.
    main = "main" if kind == "exe" else "main_shellcode"
    shared = "" if kind == "exe" else "-shared "
    ext = "exe" if kind == "exe" else "dll"
    return BuildStep(
        "%s %s %sobjects_http/config_fp.%s.o objects_http/ConnectorHTTP.%s.o "
        "%s objects_http/%s.%s.o -o objects_http/beacon_http_%s_%s.%s"
        % (_CXX[arch], _LF, shared, arch, arch, _objs(arch), main, arch,
           kind, arch, ext),
        cwd=_BEACON)


def _beacon(arch, kind):
    ext = "exe" if kind == "exe" else "dll"
    # Every corpus sample is marked is_library (it is reference material, not
    # malware); MCRIT keys its library-vs-malware views off that flag, so even
    # the EXE form is is_library=True, as validate requires.
    return Artifact(
        path="%s/objects_http/beacon_http_%s_%s.%s" % (_BEACON, kind, arch, ext),
        component="beacon_http_%s_%s" % (kind, arch))


RECIPES = {
    "AdaptixC2_2026-03-04": Recipe(
        family="AdaptixC2",
        version="2026-03-04",
        upstream="https://github.com/Adaptix-Framework/AdaptixC2",
        license="GPL-3.0",
        source=Source(
            git_url="https://github.com/Adaptix-Framework/AdaptixC2.git",
            git_ref="a4b80bf370f704d6843e69433bfb5c06274f57df"),
        build=[
            # Build every object, then link the HTTP objects into the four
            # fingerprint images. Upstream's `all` target forces -j and runs
            # clean/pre/x64/x86 with no ordering between them, so `pre`'s
            # `cp config.cpp` races its own `mkdir`; the sub-targets are run in
            # order instead (a fresh checkout needs no clean). `pre` is a
            # single target, so it is not subject to that race.
            BuildStep("make pre", cwd=_BEACON),
            BuildStep("make x64", cwd=_BEACON),
            BuildStep("make x86", cwd=_BEACON),
            _config_step("x64"),
            _config_step("x86"),
            _link_step("x64", "exe"),
            _link_step("x86", "exe"),
            _link_step("x64", "sc"),
            _link_step("x86", "sc"),
        ],
        artifacts=[
            # The beacon agent, HTTP transport, EXE and shellcode-DLL forms.
            _beacon("x64", "exe"),
            _beacon("x86", "exe"),
            _beacon("x64", "sc"),
            _beacon("x86", "sc"),
            # The committed loader stub, as blobs (see the docstring).
            Artifact(path="%s/stub.x86.bin" % _FILES, component="stub_x86",
                     is_blob=True, bitness=32, producer="mingw",
                     build_flags="MinGW GCC, flags not published (committed upstream)"),
            Artifact(path="%s/stub.x64.bin" % _FILES, component="stub_x64",
                     is_blob=True, bitness=64, producer="mingw",
                     build_flags="MinGW GCC, flags not published (committed upstream)"),
        ],
        requires=["make", "x86_64-w64-mingw32-g++", "i686-w64-mingw32-g++"],
        toolchains=["mingw_x64"],
        build_flags="beacon: make all (upstream src_beacon/Makefile) then the "
                    "link pl_main.go performs, reproduced - MinGW g++ links "
                    "ConnectorHTTP, the ObjectFiles set and main/main_shellcode "
                    "with -Os -Wl,--gc-sections -static-libgcc -mwindows, minus "
                    "upstream's -s/-Wl,-s so symbols survive; config compiled "
                    "from files/config.tpl with an empty PROFILE and "
                    "PROFILE_SIZE=0.",
        min_functions=7,
        min_named_ratio=0.5,
        notes="AdaptixC2's HTTP beacon agent built as a non-operational "
              "fingerprint image (EXE and the -shared DLL behind the shellcode "
              "form, x86/x64) plus the loader shellcode stub upstream commits, "
              "taken as blobs. The beacon's link rule is reproduced from the Go "
              "teamserver (pl_main.go): make all builds the objects, then MinGW "
              "g++ links ConnectorHTTP + the ObjectFiles set + main or "
              "main_shellcode, with symbols kept (upstream's -s dropped) and an "
              "empty operator config (PROFILE='', PROFILE_SIZE=0). Nothing is "
              "executed, configured with a C2 address, or signed. The image is "
              "almost entirely AdaptixC2's own code, including its own minimal "
              "crt/std/utils; the EXE and shellcode DLL share most bodies by "
              "construction, differing only in the main entry wrapper and the "
              "PE container.",
    ),
}
