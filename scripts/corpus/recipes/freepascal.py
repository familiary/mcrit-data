"""Free Pascal RTL, as the fallback for Delphi's RTL (mcrit-data issue #206).

Embarcadero's Delphi RTL ships inside the commercial Delphi install and cannot
be built here - there is no `dcc` and no way to install one - so this is the
open-source stand-in the issue asks to investigate: Free Pascal's run-time
library, which is Object-Pascal source like Delphi's and the runtime behind
Lazarus and a lot of FPC-built malware. It is a different implementation from
Embarcadero's, so a match here is evidence of FPC, not proof of Delphi; that
is the whole of what "fallback" means and it is stated plainly in the notes.

Built the same way as the other compiler families here would be from source:
the RTL is statically linked into every FPC binary, so an exerciser that uses
the common units (`SysUtils`, `Classes`, `StrUtils`, `Math`, `DateUtils`)
drags their functions into one ELF, and SMDA reads them from the symbol table
FPC writes - names like `SYSTEM_$$_MOVE$formal$formal$INT64` and
`SYSUTILS_$$_...`. The exerciser is `scripts/corpus/exercisers/
freepascal_rtl.pas`; the functions recorded are the RTL's, not its one-line
body. Measured: the x64 build yields ~5080 functions, ~99.6% of them named -
this is the RTL, which is why the count dwarfs the driver.

`lib2smda`/DCU naming does not apply: that is the IDA route the committed
`data/Golang` and friends came through, and it needs IDA. This takes the
source-build route instead - `fpc` emits an ELF with a real symbol table, so
SMDA names the functions directly, no IDA and no `.dcu` map.

Two things worth stating about the build:

* **The pinned source is FPC's own, at `release_3_2_2`, and documents which
  RTL version this fingerprints.** The compile itself uses the distribution's
  `fpc 3.2.2` - the same release - with the in-repo exerciser; the recipe does
  not rebuild the compiler from the fetched tree (you do not rebuild a
  compiler to reference its runtime, any more than `data/MinGW` rebuilt GCC).
  The pin is the version anchor; the `compiler` provenance records the exact
  `fpc` that produced the bytes.
* **`producer="fpc"`**, so the filename stem says `fpc` and not the `gcc13` of
  the `linux_x64` toolchain the recipe declares for its ELF container and glue
  baseline. This is the first recipe to use `Artifact.producer`, which exists
  for exactly this - a recipe that drives a compiler of its own.

`drop_crt_glue=False`: an FPC binary carries FPC's runtime, not GCC's C
runtime, and the glue baseline is measured from GCC probes whose symbols and
PicHashes none of the RTL shares - so there is nothing for it to remove, and
the RTL is the point of the artefact in any case.
"""

from ..recipe import Artifact, BuildStep, Recipe, Source


_COPY = "cp {repo}/scripts/corpus/exercisers/freepascal_rtl.pas ."
# -gl keeps line info and the symbol table; -O2 is FPC's normal optimisation.
_BUILD = "fpc -gl -O2 freepascal_rtl.pas"


RECIPES = {
    "FreePascal_3.2.2": Recipe(
        family="FreePascal",
        version="3.2.2",
        upstream="https://gitlab.com/freepascal.org/fpc",
        license="LGPL-2.1-or-later with the FPC static-linking exception "
                "(the RTL/packages licence; the compiler itself is GPL)",
        source=Source(
            git_url="https://gitlab.com/freepascal.org/fpc/source.git",
            git_ref="release_3_2_2"),
        build=[BuildStep(_COPY), BuildStep(_BUILD)],
        artifacts=[
            Artifact(path="freepascal_rtl", component="rtl", producer="fpc"),
        ],
        toolchains=["linux_x64"],
        requires=["fpc"],
        drop_crt_glue=False,
        build_flags="fpc 3.2.2 -gl -O2, compiling "
                    "scripts/corpus/exercisers/freepascal_rtl.pas, which "
                    "statically links the Free Pascal RTL (SysUtils, Classes, "
                    "StrUtils, Math, DateUtils); source pinned at "
                    "release_3_2_2, compiled with the distribution's fpc of "
                    "the same release",
        notes="The Free Pascal run-time library, as the open-source fallback "
              "for Delphi's RTL (issue #206): Embarcadero's RTL ships in the "
              "commercial Delphi install with no dcc available here, so it "
              "cannot be built, and FPC's RTL is the Object-Pascal stand-in "
              "the issue asks to investigate. It is a different implementation "
              "from Embarcadero's, so a match is evidence of Free Pascal/"
              "Lazarus, not of Delphi. A compiler-runtime family like Golang, "
              "Nim and Rust, but taken through the source-build route rather "
              "than IDA: the RTL is statically linked into an exerciser that "
              "uses the common units, and fpc's ELF symbol table lets SMDA "
              "name the functions (no lib2smda or .dcu map). ~5080 functions "
              "on x64, ~99.6% named; the count is the RTL's, not the "
              "exerciser's. Nothing is run. x64 only here - a 32-bit leg needs "
              "the i386 fpc (ppcross386), which this host does not carry. The "
              "provenance compiler field records the gcc of the linux_x64 "
              "toolchain that owns the ELF container and glue baseline, which "
              "is how the pipeline records it; the compiler that produced the "
              "bytes is fpc 3.2.2, as the slug's fpc producer and build_flags "
              "say.",
    ),
}
