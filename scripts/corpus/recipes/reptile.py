"""f0rb1dd3n/Reptile (mcrit-data issue #54) - the userland half, ELF x86/x64.

Reptile is an LKM rootkit with a userland toolkit beside it. Mandiant's
reporting puts it on UNC3886's FortiManager intrusions. Two halves, and both
are now built:

* `kernel/` is built by the `Reptile_kernel_2026-08-17` recipe below in this
  same file, as `reptile_module.ko` against linux-4.19.325. It is a `.ko`
  (`ET_REL`: no program headers, every section at address 0), which the
  corpus's pinned SMDA 4.8.0 could not lay out - it found nothing or named
  the wrong bodies, which is why this used to be recorded as not buildable.
  SMDA 7.0.0 relocates each section off address 0 and resolves it; the module
  is run under that separate pin. See that recipe's notes and
  `scripts/corpus/README.md`.
* `userland/` is this recipe. Four binaries: `shell` and `cmd`, which
  upstream's own Makefile comments describe as the ones that "stay in the
  victim machine", and `listener` and `packet`, which stay on the attacker's.
  All four are ordinary dynamically linked PIE executables, so none of the
  `.ko` problem touches them.

**Two build values are pinned here, and that is a deliberate departure from
upstream's build path - the only one in this recipe.** `scripts/random.sh`
derives `AUTH` and `HTUA` from `/dev/urandom` and appends them to `.config`,
and the `%config` target runs it, so even `make defconfig` randomises them.
`userland/Makefile` then compiles `shell` and `cmd` with
`-DAUTH=$(AUTH) -DHTUA=$(HTUA)`, which puts both values into the code as
32-bit immediates. Upstream's build is therefore not reproducible by
construction: two builds of one commit differ, and a recorded `sha256` would
describe nothing.

So this recipe pins them, to `AUTH=0x52657074` and `HTUA=0x696c6521`. Both
are visibly synthetic (ASCII `Rept` and `ile!`) so that nobody mistakes them
for values observed in a sample, and they are written into `build_flags` so
this artefact can be reproduced exactly. The cost is bounded and worth
stating precisely: the handful of functions that compare against those
immediates will not match the corresponding function in a real sample, which
carries that actor's random pair. Every other function is unaffected. The
alternative - letting `/dev/urandom` decide - produces reference data whose
digest means nothing, which is worse.

Everything else is upstream's. The remaining configuration comes from
`configs/defconfig` unchanged, which is upstream's shipped default:
`HIDE="reptile"` (passed as `-DNAME`), and `MAGIC_VALUE="hax0r"`,
`PASSWORD="s3cr3t"`, `SRCPORT=666` and `TAG_NAME="reptile"`, which the
userland binaries do not read. No `.config` is generated, because passing
the three defines directly is the same thing without the random step.

**The compile lines are issued directly rather than through `make`**, for one
reason: `userland/Makefile` ends each rule with a literal `strip`, not
`$(STRIP)`, so there is no variable to override the way Tiny SHell's
`STRIP=true` does. The lines below are that Makefile's own, flag for flag,
minus the strip - including the pipe through upstream's
`scripts/destringify.pl`, which is its own source transformation and is kept.

**The vendored Tiny SHell code is the thing to watch.**
`userland/crypto/aes.c`, `userland/crypto/sha1.c` and
`userland/transport/pel.c` are Christophe Devine's - `pel.c`'s header reads
"Packet Encryption Layer for Tiny SHell" and upstream's README credits
creaktive/tsh. They are in `DEP_SRC`, so they are linked into `shell` and
`listener` but not into `cmd` or `packet`. The `TinySHell` family in this
corpus is built from that same upstream, so those bodies are in both
families' artefacts by construction. This is the `data/Hidden`/Zydis
situation: the overlap is real code sharing rather than misattribution, and
it is measured and recorded rather than filtered, because subtracting it
would mean claiming Reptile does not contain the code it demonstrably ships.
Read this family's cross-family PicHash census with that in mind.

**Measured.** Symbol-carrying functions in the built binaries:

    shell     x86 32    x64 27
    listener  x86 56    x64 45
    packet    x86 29    x64 17

**`cmd` is built by upstream and is deliberately not collected.** It passes
the eight-function floor and should not: SMDA reports 27 functions for the
x64 binary, of which **one** is the project's. That one is `main`, at 470
instructions, and the other 26 are two- and three-instruction `.plt` stubs;
`nm` finds eight symbols in the image and seven are startup glue (`_init`,
`_fini`, `_start`, `frame_dummy`, the `tm_clones` pair,
`__do_global_dtors_aux`) which the measured baseline correctly removes.
`cmd.c` is a single-`main` shim, so clearing the floor at 27 is clearing it
on import stubs rather than on project code - which is the trap
`scripts/corpus/README.md` records for 4g3nt47/Obfuscator, where "clearing a
floor on misattributed runtime is what made it unbuildable, not failing
one". One 470-instruction body is not worth an artefact that misrepresents
its own size, so the binary is built (upstream's rule is left intact) and
left uncollected.

**Licence: none.** The repository ships `DISCLAIMER.md` and no `LICENSE`
file. Recorded as the fact it is, which is this corpus's rule.
"""

from ..recipe import Artifact, BuildStep, Recipe, Source


# The two pinned values, spelled once. See the docstring: upstream randomises
# these per build, which is what makes its own build path unusable here.
_AUTH = "0x52657074"
_HTUA = "0x696c6521"

# userland/Makefile's CFLAGS, INCLUDES and the EXTRA_FLAGS its userland_bin
# target passes, plus {archflag}. -O3 -fPIC is upstream's.
_C = ("-Iinclude -O3 -fPIC -D_REPTILE_ -DAUTH=%s -DHTUA=%s" % (_AUTH, _HTUA))

# upstream's DEP_SRC: the vendored Tiny SHell translation units.
_DEP = "crypto/aes.c crypto/sha1.c transport/pel.c"

_MKDIR = "mkdir -p out"

# Each of upstream's four rules, verbatim apart from {archflag} and the
# trailing `strip` that is not run. HIDE="reptile" comes from
# configs/defconfig and reaches shell as -DNAME.
_SHELL = ('cat shell.c | perl ../scripts/destringify.pl | '
          '{cc} {archflag} %s -DNAME=\\"reptile\\" %s -o out/shell -xc - -lutil'
          % (_C, _DEP))
_CMD = ('cat cmd.c | perl ../scripts/destringify.pl | '
        '{cc} {archflag} %s -o out/cmd -xc -' % _C)
_LISTENER = ('{cc} {archflag} %s %s client/listener.c -o out/listener -lreadline'
             % (_C, _DEP))
_PACKET = '{cc} {archflag} %s client/packet.c -o out/packet' % _C


# --- Kernel half (issue #175) -----------------------------------------------
# Upstream's "Tested on" list tops out at Debian 10's 4.19, and the source
# uses TIF_SYSCALL_AUDIT (kernel/main.c:47), which was removed from x86 in the
# 5.19 entry rework - so Reptile's module does not compile against
# Diamorphine's 5.19.17 pin. linux-4.19.325 is the final 4.19 LTS, inside
# upstream's own tested range, has TIF_SYSCALL_AUDIT, and builds the module
# unmodified with the corpus GCC. Fetched as source and pinned by sha256; the
# .ko is read with SMDA 7.0.0, the same separate pin Diamorphine documents.
_K_URL = "https://cdn.kernel.org/pub/linux/kernel/v4.x/linux-4.19.325.tar.xz"
_K_SHA = "607bed7de5cda31a443df4c8a78dbe5e8a9ad31afde2a4d28fe99ab4730e8de1"
# linux_x64 -> ARCH=x86_64, linux_x86 -> ARCH=i386, one tree per toolchain run.
_K_ARCH = "$([ {bitness} = 64 ] && echo x86_64 || echo i386)"
_K_UNPACK = ("rm -rf ktree && mkdir ktree && "
             "tar xf {kernel} -C ktree --strip-components=1")
_K_CONFIG = "make -C ktree ARCH=%s defconfig" % _K_ARCH
_K_PREPARE = 'make -C ktree ARCH=%s -j"$(nproc)" modules_prepare' % _K_ARCH
# Reptile's feature config (configs/defconfig unchanged) plus the same pinned
# AUTH/HTUA the userland half uses, written where kernel/Kbuild reads it
# ($(src)/../.config). scripts/random.sh is bypassed for the same reason the
# userland recipe pins these: the knock values compile in as immediates, so
# upstream's /dev/urandom step makes the build unreproducible.
_K_RCONFIG = ("cp configs/defconfig .config && "
              "printf '\\nAUTH=%s\\nHTUA=%s\\n' >> .config && "
              "mkdir -p output && touch output/Makefile" % (_AUTH, _HTUA))
# Build only reptile_module.ko (the main module, which #includes khook's
# engine.c). The kmatryoshka wrapper reptile.ko and the loader built from
# kernel/loader/loader.c are deliberately not collected - see the kernel
# recipe's notes for their measured, below-floor counts.
_K_BUILD = ('make -C ktree M="$PWD/output" src="$PWD/kernel" '
            'ARCH=%s CC=gcc modules' % _K_ARCH)


RECIPES = {
    "Reptile_2026-08-17": Recipe(
        family="Reptile",
        version="2026-08-17",
        upstream="https://github.com/f0rb1dd3n/Reptile",
        license="none stated: the tree ships DISCLAIMER.md and no LICENSE "
                "file. The vendored userland/crypto/aes.c, "
                "userland/crypto/sha1.c and userland/transport/pel.c are "
                "Christophe Devine's, credited by upstream's README to "
                "creaktive/tsh, and are GPL by their own file headers",
        source=Source(git_url="https://github.com/f0rb1dd3n/Reptile.git",
                      git_ref="30651814619cb56d67ca6681cb937278b15b11ea"),
        build=[BuildStep(_MKDIR, cwd="userland"),
               BuildStep(_SHELL, cwd="userland"),
               BuildStep(_LISTENER, cwd="userland"),
               BuildStep(_PACKET, cwd="userland")],
        artifacts=[
            Artifact(path="userland/out/shell", component="shell"),
            Artifact(path="userland/out/listener", component="listener"),
            Artifact(path="userland/out/packet", component="packet"),
        ],
        toolchains=["linux_x86", "linux_x64"],
        # Measured, not guessed. The gate takes its ratio over functions of
        # three instructions or more and BEFORE runtime glue is dropped, so
        # these are the gate's own numbers: on x64 shell scores 25 of 68 =
        # 0.368, listener 43 of 99 = 0.434 and packet 15 of 38 = 0.395, while
        # every x86 artefact passes the 0.5 default. 0.36 sits just under the
        # lowest of those. Nothing is stripped - the literal `strip` in
        # upstream's rules is why the compile lines are issued directly - and
        # every one of the project's own functions is named; the shortfall is
        # the libc .plt, which carries no symbol for baseline.py to match the
        # way a PE import thunk does.
        min_named_ratio=0.36,
        build_flags="upstream's userland/Makefile compile lines, flag for "
                    "flag: gcc -Iinclude -O3 -fPIC -D_REPTILE_ with "
                    "shell.c and cmd.c piped through "
                    "scripts/destringify.pl, DEP_SRC "
                    "(crypto/aes.c crypto/sha1.c transport/pel.c) linked "
                    "into shell and listener, -lutil on shell and "
                    "-lreadline on listener, plus -m32/-m64; the literal "
                    "`strip` ending each rule is not run. AUTH and HTUA are "
                    "PINNED to 0x52657074 and 0x696c6521 because "
                    "scripts/random.sh derives them from /dev/urandom and "
                    "they are compiled in as immediates, so upstream's own "
                    "build is not reproducible; -DNAME=\"reptile\" is "
                    "configs/defconfig's HIDE value unchanged",
        notes="The userland half. The kernel half is built separately by the "
              "Reptile_kernel_2026-08-17 recipe (reptile_module.ko against "
              "linux-4.19.325, read with SMDA 7.0.0): a .ko is ET_REL with no "
              "program headers and every section at address 0, which SMDA "
              "4.8.0 could not lay out, but SMDA 7.0.0 relocates each section "
              "off address 0 and resolves it. The "
              "four binaries here are ordinary dynamically linked PIE "
              "executables; upstream's Makefile comments describe shell and "
              "cmd as the pair that stays on the victim machine and "
              "listener and packet as the attacker's. Counts: shell 32/27, "
              "cmd 11/8, listener 56/45, packet 29/17 symbol-carrying "
              "functions on x86/x64, with cmd x64 exactly on the "
              "eight-function floor, which is the project's own size. AUTH "
              "and HTUA are pinned rather than taken from /dev/urandom, the "
              "only departure from upstream's build path: both are visibly "
              "synthetic (ASCII Rept and ile!) so they are not mistaken for "
              "observed values, and the functions comparing against them "
              "will not match a real sample's, which carries that actor's "
              "random pair. Everything else is upstream's, with the rest of "
              "the configuration taken unchanged from configs/defconfig. "
              "userland/crypto/aes.c, userland/crypto/sha1.c and "
              "userland/transport/pel.c are Christophe Devine's Tiny SHell "
              "code, credited as such by upstream's README, and are in "
              "DEP_SRC so they are linked into shell and listener but not "
              "cmd or packet; the TinySHell family here is built from that "
              "same upstream, so those bodies are genuinely in both "
              "families - real code sharing rather than misattribution, "
              "measured and recorded rather than filtered, as with "
              "data/Hidden and Zydis.",
    ),
    "Reptile_kernel_2026-08-17": Recipe(
        family="Reptile",
        version="2026-08-17",
        upstream="https://github.com/f0rb1dd3n/Reptile",
        license="none stated: the tree ships DISCLAIMER.md and no LICENSE "
                "file. The kernel half vendors a khook hooking engine under "
                "kernel/khook (MIT by its own headers) which is #included "
                "into the module and is therefore in this artefact by "
                "construction",
        source=Source(git_url="https://github.com/f0rb1dd3n/Reptile.git",
                      git_ref="30651814619cb56d67ca6681cb937278b15b11ea"),
        extra_sources={
            "kernel": Source(url=_K_URL, sha256=_K_SHA),
        },
        build=[
            BuildStep(_K_UNPACK),
            BuildStep(_K_CONFIG),
            BuildStep(_K_PREPARE),
            BuildStep(_K_RCONFIG),
            BuildStep(_K_BUILD),
        ],
        artifacts=[
            Artifact(path="output/reptile_module.ko"),
        ],
        toolchains=["linux_x86", "linux_x64"],
        requires=["make", "gcc", "flex", "bison", "bc", "tar"],
        # A kernel module links no userland C runtime: nothing to subtract.
        drop_crt_glue=False,
        build_flags="upstream kernel/Kbuild against linux-4.19.325 built from "
                    "source (KDIR=the pinned tree, M=output, src=kernel), "
                    "ARCH=x86_64 for x64 and ARCH=i386 for x86, CC=gcc forced "
                    "on the make line; feature config from configs/defconfig "
                    "unchanged with AUTH/HTUA pinned to %s/%s; khook's "
                    "engine.c is #included by kernel/main.c and compiled in; "
                    "kernel ARCH defconfig, modules_prepare, then an "
                    "out-of-tree module build" % (_AUTH, _HTUA),
        notes="The kernel half: reptile_module.ko, the main LKM with the "
              "khook engine (#included by main.c) and every feature from "
              "configs/defconfig (backdoor, proc/dir/conn hiding, file "
              "tampering, auto-hide, give-root). 50 functions on x64 and 48 "
              "on x86, all carrying their ELF symbol (100% named), checked "
              "against readelf -sW; well above the eight-function floor. "
              "Built as a non-operational fingerprint image: compiled and "
              "disassembled for its function hashes, never signed, installed "
              "or loaded (this host's kernel is not 4.19). Pinned to "
              "linux-4.19.325 because the source uses TIF_SYSCALL_AUDIT, "
              "removed from x86 in 5.19, so it does not compile against "
              "Diamorphine's 5.19.17 pin; 4.19 is the newest kernel in "
              "upstream's own tested list. Run under the separate smda==7.0.0 "
              "pin the .ko families use; the rest of the corpus stays on "
              "smda==4.8.0 and the recorded smda_version tells them apart. "
              "AUTH/HTUA are pinned to the same synthetic values as the "
              "userland half (ASCII Rept/ile!) because scripts/random.sh "
              "derives them from /dev/urandom and they compile in as "
              "immediates. The kmatryoshka wrapper (kernel/kmatryoshka, built "
              "as reptile.ko: 2 functions, ksym_lookup_cb and init_module) "
              "and the userland loader (kernel/loader/loader.c: 3 of its own "
              "functions, custom_rol32/do_encode/main, the rest C runtime "
              "glue and .plt stubs) both fall below the eight-function floor "
              "and are not collected - the same call made for cmd in the "
              "userland half. Both were built and measured to confirm the "
              "full chain works; the rootkit's code and khook all live in "
              "reptile_module.ko, which the kmatryoshka merely packages.",
    ),
}
