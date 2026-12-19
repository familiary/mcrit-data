"""BlackLotus user-mode bot (mcrit-data issue #15) - MSVC x86 only.

Reference data for the user-mode half of the leaked BlackLotus project
(github.com/ldpreload/BlackLotus): the "NzT" bot and its C2 client. A
RevEng.AI write-up on a Latrodectus-via-BRC4 chain points at this exact code
as the source Latrodectus borrows its API-resolution routine and its PEB
IsDebugged anti-debug check from, so having the bot as named reference
material lets a matcher confirm that overlap rather than eyeball it. Both
routines are present here: Shared/api.c resolves modules and functions by
CRC32 hash over a PEB walk, and Bot/antidebug.c reads PEB->BeingDebugged.

Only the bot. The UEFI bootkit half of the same project does not build: every
bootkit source includes a src/global/ directory of shared macro, hash and PE
headers (Labels.h, Macros.h, Config.h, Hash.h, Pe.h) that the leak does not
contain. Building it would mean writing those headers from scratch, which
would make the compiled bytes - and so the fingerprint - a reconstruction
wearing the BlackLotus name rather than BlackLotus. The bot includes none of
them, so it is complete on its own.

MSVC x86 only, and not as a packaging choice. Shared/api.c walks the loaded
module list with a 32-bit inline-asm block (FS:[0x18], the Heaven's Gate
approach) that has no x64 or MASM alternative in the source. MSVC accepts
inline asm only when targeting x86; GCC/mingw reject the MSVC _asm syntax
outright. The project ships x64 configurations but this source cannot compile
under one, and a 32-bit process is what Heaven's Gate is for in the first
place.

Build model. Bot.vcxproj compiles Bot/*.c, and Bot/shared.c is a unity file
that #includes the Shared/*.c it needs (config, crt, api, utils, crypto,
guid, file, registry) through relative ..\\Shared\\ paths. So the project is
self-contained: no Shared.vcxitems reference, and Shared/injection.c is left
out in favour of Bot/injection.c, so the two do not collide. The bot ships
its own crt.c and a custom /ENTRY:EntryPoint and supplies its own memset and
memcpy, so even though the Release config is /MT it does not pull the MSVC C
runtime in - the image is bot code, which keeps it out of data/MSVC's way.

This runs on the windows-2022 runner (see .github/workflows/); the artifact
is uploaded for a maintainer to review and import, not committed from here,
like every other recipe in this file. It is compiled to bytes for
fingerprinting and never run.
"""

from ..recipe import Artifact, BuildStep, Recipe, Source


# msbuild the project as shipped (Release|Win32), with three overrides that do
# not touch the code bytes:
#   - OutDir/IntDir are pinned because the project sets neither, so a build
#     with no .sln would place the image at a path that depends on the
#     undefined $(SolutionDir). Forward slashes so the trailing separator
#     survives cmd.exe.
#   - GenerateDebugInformation + a ProgramDatabase give the linker PDB that
#     SMDA reads function names from; the Release config ships without one.
#   - LinkIncremental off: an incrementally linked image reaches each function
#     through a one-instruction jump thunk that SMDA recovers as a function of
#     its own, which seven other recipes carry the same guard against.
_MSBUILD = (
    "msbuild Bot.vcxproj /nologo /v:m "
    "/p:Configuration=Release /p:Platform=Win32 "
    "/p:OutDir=build/ /p:IntDir=build/obj/ "
    "/p:DebugInformationFormat=ProgramDatabase "
    "/p:GenerateDebugInformation=true "
    "/p:LinkIncremental=false"
)


RECIPES = {
    "BlackLotus_bot_2024-03-28": Recipe(
        family="BlackLotus",
        version="2024-03-28",
        upstream="https://github.com/ldpreload/BlackLotus",
        license="none stated (leaked source)",
        source=Source(
            git_url="https://github.com/ldpreload/BlackLotus.git",
            git_ref="a0a12bb7d0a4007c002472f2d553954d4b5e1d16",
        ),
        build=[
            # Two environment variables carry what the stale project file and
            # the incomplete leak do not:
            #
            # CL="/I..\\Shared": the Bot sources reach the Shared headers by
            # bare name (#include "nzt.h") through an include path the project
            # set to the author's absolute C:\Users\...\Shared, which is not on
            # the runner - a first CI build failed C1083 on nzt.h, crt.h and
            # config.h. (Bot/shared.c's own ..\Shared\ relative includes
            # resolved, which is why only the bare-named ones broke.) This adds
            # src/Shared - a sibling of the src/Bot project dir this step
            # builds from - to every cl include search, without disturbing the
            # toolchain's own INCLUDE.
            #
            # LINK="/FORCE:UNRESOLVED ...": nzt.c's BotInitialize calls
            # BookitInitialize to start the bootkit, but the public leak
            # declares that symbol and never defines it anywhere in the tree,
            # so a second CI build linked clean except for LNK2019 on that one
            # external. Forcing it through leaves the call site unresolved and
            # every real bot function intact - the image is reference material,
            # not a runnable bot, the same footing VX-API is built on. No stub
            # is written, so no byte here is invented. /OPT:NOREF keeps
            # functions nothing calls (coverage over a minimal binary) and
            # /OPT:NOICF stops identical bodies folding into one entry;
            # /Brepro drops the timestamp so two builds of the same source
            # match.
            #
            # allow_failure because /FORCE makes link.exe write Bot.exe and
            # return 0 (LNK4088), but msbuild still echoes the forced LNK2019
            # as an error and exits 1 on it - so the step "fails" with the
            # image sitting in build\. The artefact-existence and PDB checks
            # that run after the build are the real gate: a build that did not
            # actually produce Bot.exe and Bot.pdb still stops there.
            BuildStep(
                _MSBUILD,
                cwd="src/Bot",
                allow_failure=True,
                env={
                    "CL": "/I..\\Shared",
                    "LINK": "/FORCE:UNRESOLVED /OPT:NOREF /OPT:NOICF /Brepro",
                },
            ),
        ],
        artifacts=[
            Artifact(
                path="src/Bot/build/Bot.exe",
                component="bot",
                pdb="src/Bot/build/Bot.pdb",
                bitness=32,
            ),
        ],
        toolchains=["msvc_x86"],
        build_flags=(
            "Release|Win32, /MT, custom /ENTRY:EntryPoint, "
            "link /FORCE:UNRESOLVED /OPT:NOREF /OPT:NOICF /Brepro"
        ),
        notes=(
            "The user-mode BlackLotus bot (project name NzT) and its C2 "
            "client, built as a single 32-bit PE. Carries the "
            "CRC32-over-PEB-walk API resolver (Shared/api.c) and the PEB "
            "BeingDebugged anti-debug check (Bot/antidebug.c) that the "
            "RevEng.AI Latrodectus-via-BRC4 write-up identifies as borrowed "
            "into Latrodectus. x86 only because the resolver's module walk is "
            "32-bit inline asm with no x64 path in the source. "
            "Linked as reference material, not a runnable bot: nzt.c calls "
            "BookitInitialize to hand off to the bootkit, and the public leak "
            "declares that symbol but defines it nowhere, so the one external "
            "is forced (/FORCE:UNRESOLVED) the way VX-API's are. No stub is "
            "written, so every function in the image is the leak's own code; "
            "only that one call site is left dangling. The UEFI bootkit half "
            "is absent on purpose too: it needs a src/global/ header set the "
            "leak does not ship, and reconstructing either gap would make the "
            "fingerprint a reconstruction rather than the family. Compiled, "
            "never run."
        ),
    ),
}
