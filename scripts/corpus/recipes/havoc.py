"""Havoc Demon agent (mcrit-data issue #138's neighbour) - MinGW x86 and x64.

Reference data for the Demon, the implant of the Havoc C2 framework
(HavocFramework/Havoc). Havoc's teamserver compiles the Demon from this C and
assembly with mingw-w64 at payload-generation time, so a GCC/mingw build is
the faithful fingerprint, not an approximation - the same compiler that
produces every Demon seen in the wild. (This is a mingw family, not MSVC,
because the source is written for GCC: a freestanding -nostdlib build, Intel-
syntax inline/NASM assembly, GNU linker options. MSVC cannot build it without
a port.)

The build here is the teamserver's own, read out of its builder
(teamserver/pkg/common/builder/builder.go) rather than guessed from the repo's
CMakeLists (which is a Clion-only dev helper and says so, and whose flags are
not the ones the teamserver uses). For a release EXE Demon the teamserver:
  - compiles every .c under src/{core,crypt,inject} plus src/Demon.c, and the
    one arch-matching pair of NASM stubs under src/asm (return-address spoofer
    and syscall invoker), assembled -f win64 or -f win32;
  - links the exe entry wrapper src/main/MainExe.c with -D MAIN_THREADED and
    -e WinMain (x64) or -e _WinMain (x86, cdecl underscore);
  - builds freestanding: -nostdlib -mwindows -Os -masm=intel -fpack-struct=8
    -falign-{functions,jumps,labels}=1 -fPIC, and links
    -Wl,--no-seh,--enable-stdcall-fixup,--gc-sections.
Because it is -nostdlib there is no C runtime in the image at all - the Demon
carries its own MiniStd - so the fingerprint is the Demon's own code with
nothing from the compiler runtime to subtract.

Three honest, fingerprint-neutral departures, noted so they are not mistaken
for the family drifting:
  - -s is dropped (both the compiler -s and the linker -Wl,-s the teamserver
    sets). Real Demons ship stripped, but stripping removes only the symbol
    table, not a byte of .text, so the PicHashes are identical to a stripped
    sample's while SMDA can name the functions (~98%).
  - One listener define, TRANSPORT_HTTP. A Demon is built for a single
    listener; the teamserver emits TRANSPORT_HTTP or TRANSPORT_SMB, never
    both. HTTP is the common case; an SMB Demon differs only in TransportSmb
    vs TransportHttp.
  - The config is compiled empty (CONFIG_BYTES={}). It is the one thing the
    teamserver fills per build, and it is data - the AgentConfig[] byte array -
    not code, so no function body depends on it.
Compiled, never run.
"""

from ..recipe import Artifact, BuildStep, Recipe, Source


# Assemble the arch-matching NASM stubs (win64 for x64, win32 for x86); the
# {asm_arch} placeholder is x64/x86, matching the Spoof.<arch>.asm names.
_ASM = (
    "nasm -f win{bitness} src/asm/Spoof.{asm_arch}.asm -o outf/Spoof.o && "
    "nasm -f win{bitness} src/asm/Syscall.{asm_arch}.asm -o outf/Syscall.o"
)

# The teamserver's release EXE compile line, minus -s (kept symbols). The
# entry symbol is WinMain on x64 and _WinMain on x86 (32-bit cdecl decoration),
# chosen by bitness at build time.
_BUILD = (
    "{cc} outf/Spoof.o outf/Syscall.o "
    "src/core/*.c src/crypt/*.c src/inject/*.c src/Demon.c "
    "-Iinclude -nostdlib -mwindows "
    "-Os -fno-asynchronous-unwind-tables -masm=intel "
    "-fno-ident -fpack-struct=8 -falign-functions=1 "
    "-ffunction-sections -fdata-sections -falign-jumps=1 -w "
    "-falign-labels=1 -fPIC "
    "-Wl,--no-seh,--enable-stdcall-fixup,--gc-sections "
    "-DCONFIG_BYTES={} -DTRANSPORT_HTTP -D MAIN_THREADED "
    "-e $([ {bitness} = 64 ] && echo WinMain || echo _WinMain) "
    "src/main/MainExe.c "
    "-o outf/Demon.{asm_arch}.exe"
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
            BuildStep("mkdir -p outf", cwd="payloads/Demon"),
            BuildStep(_ASM, cwd="payloads/Demon"),
            BuildStep(_BUILD, cwd="payloads/Demon"),
        ],
        artifacts=[
            Artifact(
                path="payloads/Demon/outf/Demon.{asm_arch}.exe",
                component="demon",
            ),
        ],
        toolchains=["mingw_x86", "mingw_x64"],
        # No C runtime is linked (-nostdlib), so there is no compiler-runtime
        # baseline to subtract.
        drop_crt_glue=False,
        build_flags=(
            "mingw-w64 gcc, the teamserver's own release EXE flags: "
            "-nostdlib -mwindows -Os -masm=intel -fpack-struct=8 "
            "-falign-{functions,jumps,labels}=1 -fPIC "
            "-Wl,--no-seh,--enable-stdcall-fixup,--gc-sections, "
            "-D MAIN_THREADED -e WinMain/_WinMain, MainExe.c, TRANSPORT_HTTP; "
            "NASM spoof/syscall stubs linked; empty config; symbols kept (-s "
            "dropped)"
        ),
        notes=(
            "The Havoc C2 Demon implant, built x86 and x64 with mingw-w64 "
            "using the teamserver's own release build (read from "
            "teamserver/pkg/common/builder/builder.go, not the dev "
            "CMakeLists): a freestanding -nostdlib exe entered at WinMain "
            "(x64) or _WinMain (x86), every .c under src/{core,crypt,inject} "
            "plus Demon.c and the arch-matching NASM spoof/syscall stubs, with "
            "-fpack-struct=8, intel asm, -fPIC and --gc-sections. ~336 "
            "functions on x64 and ~323 on x86, ~98% named - all the Demon's "
            "own code, with no C runtime in the image to subtract. Built for "
            "the HTTP listener (a Demon carries one transport); config "
            "compiled empty (it is per-build data, not code); -s dropped so "
            "SMDA can name functions, which leaves .text and the PicHashes "
            "identical to a stripped real sample. Compiled, never run."
        ),
    ),
}
