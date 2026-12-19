"""Havoc Demon agent (mcrit-data issue #138's neighbour) - MinGW x64.

Reference data for the Demon, the implant of the Havoc C2 framework
(HavocFramework/Havoc). Havoc's teamserver compiles the Demon from this C and
assembly source with mingw-w64 at payload-generation time, so a GCC/mingw
build is the faithful fingerprint, not an approximation - the same compiler
that produces every Demon seen in the wild. (This is why it is a mingw family
and not an MSVC one: the source is written for GCC - a PIC executable entered
at `main`, GAS/NASM stubs, -nostdlib-style freestanding C - and MSVC cannot
build it without a port.)

Build model. The repo's CMakeLists.txt is the author's Clion-only helper and
says so, but it is an accurate statement of the real build: compiler
x86_64-w64-mingw32-gcc, a PIC executable entered at `main`, and the exact
source list used here. The two NASM stubs under src/asm (the return-address
spoofer and the syscall invoker) are assembled separately - the teamserver
does this, the dev CMakeLists leaves them out - and linked in. The config is
compiled empty (CONFIG_BYTES={}, CONFIG_SIZE 1024): it is runtime data the
teamserver fills per build, it is not code, and it does not change any
function body. mscoree/mscorlib, which the CMakeLists lists, are dropped: the
.NET host functions are resolved dynamically through the Demon's own Win32
table (Dotnet.c LoadLibrary's mscoree), not linked, so they were never needed.

Two honest departures, both fingerprint-neutral and noted so they are not
mistaken for the family drifting:
  - -s is dropped. Real Demons ship stripped, but stripping removes only the
    symbol table, not a byte of .text, so the PicHashes are identical to a
    stripped sample's - and keeping symbols lets SMDA name the functions
    (503 of 522, 96%). A stripped build would fingerprint the same code
    nameless.
  - Only src/main/MainExe.c is linked. The Demon has three entry wrappers -
    exe, dll, service - each defining WinMain, and the teamserver links one at
    a time for the chosen output format; linking all three is a WinMain
    collision. The exe form is the common one and carries the whole core
    (the dll/service wrappers differ only in the handful of functions around
    the entry, not in the core/inject/crypt code that is the point here).

x64 only here. The x86 Demon builds too but wants -e,_main for the 32-bit
cdecl name decoration, and rather than guess the teamserver's exact 32-bit
entry handling this leg is left to a build that can be checked against it.
Compiled, never run.
"""

from ..recipe import Artifact, BuildStep, Recipe, Source


# The source set the CMakeLists lists (Command.c appears once; one Main).
_SOURCES = " ".join([
    "src/core/Command.c", "src/core/Win32.c", "src/core/MiniStd.c",
    "src/core/Token.c", "src/core/Package.c", "src/core/Obf.c",
    "src/core/Spoof.c", "src/core/Syscalls.c", "src/core/SysNative.c",
    "src/core/Transport.c", "src/core/TransportHttp.c", "src/core/TransportSmb.c",
    "src/core/Parser.c", "src/core/Pivot.c", "src/core/Jobs.c",
    "src/core/Download.c", "src/core/Dotnet.c", "src/core/Socket.c",
    "src/core/Kerberos.c", "src/core/Thread.c", "src/core/Memory.c",
    "src/core/Runtime.c", "src/core/HwBpEngine.c", "src/core/HwBpExceptions.c",
    "src/core/CoffeeLdr.c", "src/core/ObjectApi.c",
    "src/inject/Inject.c", "src/inject/InjectUtil.c",
    "src/crypt/AesCrypt.c",
    "src/Demon.c", "src/main/MainExe.c",
])

# The teamserver assembles these two NASM stubs and links them; the dev
# CMakeLists omits them.
_ASM = (
    "nasm -f win64 src/asm/Spoof.x64.asm -o out/Spoof.o && "
    "nasm -f win64 src/asm/Syscall.x64.asm -o out/Syscall.o"
)

# The CMakeLists compile line, minus -s (kept symbols, see the module notes)
# and minus mscoree/mscorlib (resolved dynamically, never linked).
_BUILD = (
    "{cc} -Wl,--pic-executable,-e,main -Wl,-Bstatic -w "
    "-ffunction-sections -fdata-sections -Wno-write-strings -fno-exceptions "
    "-fmerge-all-constants -static-libgcc -Iinclude "
    "-DDEBUG -DCONFIG_BYTES={} -DCONFIG_SIZE=1024 -DCONFIG_KEY_BYTES={} "
    "-DCONFIG_KEY_SIZE=16 '-DSERVICE_NAME=\"DemonService\"' "
    "-DTRANSPORT_HTTP -DTRANSPORT_SMB -DAES256 "
    + _SOURCES +
    " out/Spoof.o out/Syscall.o "
    "-lnetapi32 -lws2_32 -lwsock32 -lwtsapi32 -liphlpapi "
    "-o out/Demon.x64.exe"
)


RECIPES = {
    "Havoc_demon_2025-12-18": Recipe(
        family="Havoc",
        version="2025-12-18",
        upstream="https://github.com/HavocFramework/Havoc",
        license="see upstream (HavocFramework/Havoc)",
        source=Source(
            git_url="https://github.com/HavocFramework/Havoc.git",
            git_ref="c84f7755a8b1c0f737576bdd3a0e982a296012f1",
        ),
        build=[
            BuildStep("mkdir -p out", cwd="payloads/Demon"),
            BuildStep(_ASM, cwd="payloads/Demon"),
            BuildStep(_BUILD, cwd="payloads/Demon"),
        ],
        artifacts=[
            Artifact(
                path="payloads/Demon/out/Demon.x64.exe",
                component="demon",
                bitness=64,
            ),
        ],
        toolchains=["mingw_x64"],
        build_flags=(
            "x86_64-w64-mingw32-gcc, PIC executable entered at main, "
            "-ffunction-sections -fdata-sections -fno-exceptions "
            "-fmerge-all-constants -static-libgcc; NASM spoof/syscall stubs "
            "linked in; empty config; symbols kept (no -s)"
        ),
        notes=(
            "The Havoc C2 Demon implant, built from source with mingw-w64 x64 "
            "- the toolchain the teamserver itself uses, so this is the real "
            "compiler behind in-the-wild Demons. 522 functions, ~96% named. "
            "The two NASM stubs (return-address spoofing, syscall invoke) are "
            "assembled and linked in. Config is compiled empty (data, not "
            "code); mscoree/mscorlib are dropped because Dotnet.c resolves the "
            "CLR host dynamically, not by import; -s is dropped so SMDA can "
            "name functions, which leaves .text and therefore the PicHashes "
            "identical to a stripped real sample. Only the exe entry wrapper "
            "(MainExe.c) is linked - the dll and service wrappers each define "
            "WinMain and the teamserver links one per output format - so the "
            "whole core/inject/crypt code is present and only the entry shell "
            "is exe-specific. x64 only; the x86 leg needs the teamserver's "
            "32-bit entry handling confirmed first. Compiled, never run."
        ),
    ),
}
