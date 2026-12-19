"""m0nad/Diamorphine (mcrit-data issue #174) - the LKM rootkit, .ko x86/x64.

Diamorphine is a loadable-kernel-module rootkit for Linux 2.6.x-6.x: it hides
processes, files and the module itself, and grants root through a signal to a
magic PID. A single translation unit, `diamorphine.c`, with a header and no
vendored code. It has been seen in the wild - Gen Digital's reporting attaches
a 5.19.17 build to a real intrusion, which is the kernel pinned below.

**This is the first `.ko` the corpus has been able to build, and it needs
saying why the earlier attempt could not.** `scripts/corpus/README.md` records
that attempt in full: Diamorphine does compile cleanly (`obj-m :=
diamorphine.o`, `KDIR ?=` honoured), but when it was built against a 6.8
kernel and read with the corpus's pinned SMDA (4.8.0) the report was wrong in
a way that passed every gate. Two separate problems stacked up:

* **Layout.** A `.ko` is `ET_REL`: no program headers, every section at
  address 0. SMDA 4.8.0 had no layout to resolve symbols against, so it either
  found nothing or attached names to the wrong bodies.
* **`__pfx_` pads.** A 6.x kernel is built `-fpatchable-function-entry` for
  kCFI, so each function is preceded by a 16-byte `__pfx_` pad that carries its
  own symbol. SMDA 4.8.0 merged pad with body and kept the pad's name, filing
  `resolve_sym`'s code under `__pfx_resolve_sym` while the real bodies came
  back unnamed.

Both are addressed here, and neither by changing the project:

* **SMDA 7.0.0 resolves the `ET_REL` layout.** Each section at address 0 is
  relocated to a distinct base, so functions land on their real prologues and
  the ELF symbol table names them. This recipe is therefore run under a
  separate `smda==7.0.0` pin; the committed corpus stays on `smda==4.8.0` and
  nothing else is re-fingerprinted. The recorded `smda_version` in this
  family's provenance is `7.0.0`, which is how a reader tells the two apart.
* **The 5.19.17 pin has no `__pfx_` pads at all.** kCFI call padding
  (`CONFIG_CALL_PADDING`/`CONFIG_FINEIBT`) arrived in 6.1; 5.19.17 is built
  without it (`CONFIG_RETHUNK=y` is the only mitigation touching the entry
  area, and it emits no prefix symbol). So the pad problem does not arise for
  the pinned kernel, and the layout fix is the whole of what was needed.

Verified on the built modules against `readelf -sW`: every function SMDA names
corresponds to a real `FUNC` symbol at its own distinct offset, with no
`__pfx_` name and no two bodies merged. `init_module`/`cleanup_module` are
aliases of `diamorphine_init`/`diamorphine_cleanup` at the same address; SMDA
reports each body once under the primary name, which is why the module's 15
`FUNC` symbols become 13 distinct functions.

**Kernel pin.** linux-5.19.17, from kernel.org, pinned by sha256 and built
from source rather than from installed headers - the earlier attempt could not
install 5.19.17 headers on its host and had to fall back to 6.8, which is what
exposed the pad problem. The tarball is an `extra_source` so its version and
digest are recorded. The module is built for `ARCH=x86_64` (linux_x64) and
`ARCH=i386` (linux_x86) from the one source tree; Diamorphine's source carries
`defined(CONFIG_X86) || defined(CONFIG_X86_64)` paths for both. The kernel's
own arch Makefile supplies the ABI flags, so `CC=gcc` is forced on the make
line to override the `CC="gcc -m32"` the pipeline exports for linux_x86.

**Measured.** 13 functions on each architecture, every one carrying its ELF
symbol (100% named): resolve_sym, get_syscall_table_bf, find_task,
is_invisible, hacked_getdents64, hacked_getdents, give_root, module_show,
module_hide, hacked_kill, diamorphine_init, diamorphine_cleanup and the
syscall-table alias helper. Well above the eight-function floor, so no override
is needed. No compiler-runtime filter is applied: a kernel module links no
userland C runtime, so `drop_crt_glue` is off rather than measured-and-empty.

**Non-operational by construction, like the rest of this corpus's implants.**
The module is compiled and disassembled for its function fingerprints; it is
never signed, installed or loaded, and this host cannot load it in any case
(its running kernel is not 5.19.17).

**Licence.** BSD 3-clause (`LICENSE.txt`, Copyright 2014 Victor N. Ramos
Mello); the module declares `MODULE_LICENSE("Dual BSD/GPL")`.
"""

from ..recipe import Artifact, BuildStep, Recipe, Source


# The evidence-supported kernel (Gen Digital's 5.19.17 sample). Pinned by
# digest and fetched as source; see fetch.download.
_KERNEL_URL = ("https://cdn.kernel.org/pub/linux/kernel/v5.x/"
               "linux-5.19.17.tar.xz")
_KERNEL_SHA = "c93bb384a97ad1f0a4f18e442ce0291242722f78023eca658b22344541f09489"

# linux_x64 (bitness 64) -> ARCH=x86_64, linux_x86 (bitness 32) -> ARCH=i386.
# One source tree serves both; the build runs once per toolchain, so the one
# shell conditional below is what makes a single recipe cover both arches.
_ARCH = "$([ {bitness} = 64 ] && echo x86_64 || echo i386)"

# Unpack the pinned kernel beside the module source, configure it for the
# target arch and prepare it for out-of-tree module builds, then build the
# module with KDIR pointing at that tree. `M="$PWD"` is the module source root
# (the step's cwd); the extracted kernel sits in ./ktree and is not part of it.
_UNPACK = "rm -rf ktree && mkdir ktree && tar xf {kernel} -C ktree --strip-components=1"
_CONFIG = "make -C ktree ARCH=%s defconfig" % _ARCH
_PREPARE = 'make -C ktree ARCH=%s -j"$(nproc)" modules_prepare' % _ARCH
_BUILD = 'make -C ktree M="$PWD" ARCH=%s CC=gcc modules' % _ARCH


RECIPES = {
    "Diamorphine_2026-11-03": Recipe(
        family="Diamorphine",
        version="2026-11-03",
        upstream="https://github.com/m0nad/Diamorphine",
        license="BSD 3-clause (LICENSE.txt, Copyright 2014 Victor N. Ramos "
                "Mello); the module declares MODULE_LICENSE(\"Dual BSD/GPL\")",
        source=Source(
            git_url="https://github.com/m0nad/Diamorphine.git",
            git_ref="7f0aaf1a60797558330b2a30f45017a255da38ef"),
        extra_sources={
            "kernel": Source(url=_KERNEL_URL, sha256=_KERNEL_SHA),
        },
        build=[
            BuildStep(_UNPACK),
            BuildStep(_CONFIG),
            BuildStep(_PREPARE),
            BuildStep(_BUILD),
        ],
        artifacts=[
            Artifact(path="diamorphine.ko"),
        ],
        toolchains=["linux_x86", "linux_x64"],
        # make, gcc and the kernel's host-tool build dependencies. libelf-dev
        # (objtool) and the OpenSSL headers (module-signing host tools) are
        # libraries rather than binaries, so they cannot be checked here; a
        # host missing them fails at modules_prepare with the compiler's own
        # error naming the header.
        requires=["make", "gcc", "flex", "bison", "bc", "tar"],
        # A kernel module links no userland C runtime, so there is no glue
        # baseline to subtract - the filter is off rather than run empty.
        drop_crt_glue=False,
        build_flags="upstream Makefile (obj-m := diamorphine.o) against "
                    "linux-5.19.17 built from source, KDIR pointed at the "
                    "pinned tree; ARCH=x86_64 for x64 and ARCH=i386 for x86, "
                    "CC=gcc forced on the make line so the kernel's arch "
                    "Makefile owns the ABI flags; kernel ARCH defconfig, "
                    "modules_prepare, then an out-of-tree M= module build",
        notes="Linux LKM rootkit, a single translation unit with no vendored "
              "code. Built as a non-operational fingerprint image: the "
              ".ko is compiled and disassembled, never signed, installed or "
              "loaded. The first .ko in this corpus - see the docstring and "
              "scripts/corpus/README.md for why the earlier attempt could "
              "not be committed (SMDA 4.8.0 could not resolve ET_REL layout, "
              "and a 6.8 kernel's kCFI __pfx_ pads took the names) and why "
              "both problems are gone here: SMDA 7.0.0 relocates each "
              "section off address 0 so functions land on real prologues, "
              "and the 5.19.17 pin predates kCFI call padding so there are "
              "no __pfx_ pads. Run under a separate smda==7.0.0 pin; the rest "
              "of the corpus stays on smda==4.8.0 and the recorded "
              "smda_version is how the two are told apart. 13 functions on "
              "each architecture, all carrying their ELF symbol, checked "
              "against readelf -sW. Kernel pinned by sha256 and fetched as "
              "source. 5.19.17 is the kernel in Gen Digital's reported "
              "sample.",
    ),
}
