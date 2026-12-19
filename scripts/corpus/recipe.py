"""Declarative description of a reference build.

A recipe says where upstream source comes from, how to turn it into PE/ELF
binaries, and how the resulting artefacts should be labelled in the corpus.
Recipes carry no logic of their own so that every project goes through the
exact same fetch/build/disassemble/export code path.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Source:
    """Where the unmodified upstream source comes from.

    Exactly one of ``url`` (release tarball/zip) or ``git_url`` is used. A
    tarball is pinned by ``sha256``; a clone is pinned by ``git_ref``, which
    must be a tag or a full commit hash so the checkout is reproducible.
    """

    url: Optional[str] = None
    sha256: Optional[str] = None
    git_url: Optional[str] = None
    git_ref: Optional[str] = None
    # Directory inside the archive that holds the source, if it is not the
    # single top level directory the archive unpacks to.
    strip_prefix: Optional[str] = None


@dataclass
class BuildStep:
    """One shell command, run inside the unpacked source tree.

    ``cwd`` is relative to the source root. ``env`` is merged on top of the
    toolchain environment. Placeholders of the form ``{cc}``, ``{cxx}``,
    ``{prefix}``, ``{bitness}``, ``{arch}``, ``{cflags}``, ``{out}`` are
    substituted from the toolchain and the artefact directory.
    """

    command: str
    cwd: str = "."
    env: Dict[str, str] = field(default_factory=dict)
    # A step may legitimately fail (e.g. an optional "make clean" on a tree
    # that was never built). Everything else aborts the recipe.
    allow_failure: bool = False


@dataclass
class Artifact:
    """A binary the build is expected to produce, and how to label it.

    ``path`` is relative to the source root. ``component`` mirrors the SMDA
    metadata field used throughout the corpus to distinguish several binaries
    belonging to the same project/version.
    """

    path: str
    component: str = ""
    # Overrides the recipe-level family, for projects that vendor a second
    # upstream project whose code should not be attributed to the host family.
    family: Optional[str] = None
    is_library: bool = True
    # A position-independent code blob rather than a PE/ELF image. Raw bytes
    # carry no container header, so the bitness has to be stated and the base
    # address is arbitrary; SMDA disassembles it as a buffer, which is the
    # same route the aPLib reports in this repository took.
    is_blob: bool = False
    bitness: Optional[int] = None
    base_addr: int = 0x400000
    # Overrides the recipe-level build_flags, for a recipe whose artefacts
    # were not all produced the same way - donut ships both a GCC-built
    # generator and MSVC-compiled loader blobs.
    build_flags: Optional[str] = None
    # Path to a PDB, relative to the source root. MSVC keeps symbols in a
    # separate PDB rather than in a COFF symbol table the way MinGW does, so
    # without one SMDA can only name exported functions - a VX-API DLL that
    # exports nothing came back with 1 of 4147 functions named.
    pdb: Optional[str] = None


@dataclass
class VendoredComponent:
    """Third-party code compiled into a family's artefacts under its name.

    Some projects carry another project's source in their own tree - libsodium
    ships the BLAKE2b reference and the Argon2 reference, OpenSSL and 7-Zip
    derived BLAKE2 code, argon2 and EquiX a copy of BLAKE2b - and nothing in a
    report says so: every function is filed under the host family. A
    declaration here is written into each matching provenance entry as
    ``vendored_components``, so a reader who finds the same body under two
    families can see that it was put there on purpose.

    It lives on the recipe rather than only in data/, because provenance is
    rewritten from the recipe on every build (package.write_provenance
    replaces whole entries) and refresh_provenance.py re-derives it, so a
    record kept anywhere else is silently lost on the next rebuild.

    ``source_path`` is relative to the source root and ``source_sha256`` is
    the digest of that file in the pinned source; the pipeline checks it
    against the tree it built, so a declaration cannot outlive the file it
    describes. ``notes`` is what is written for every artefact;
    ``notes_by_arch`` ("x86"/"x64") replaces it for one architecture, for a
    measurement that was taken on each image separately. ``components``
    limits the declaration to artefacts with those component names (OpenSSL
    vendors BLAKE2 into libcrypto, not libssl); empty means every artefact.
    """

    name: str
    source_path: str
    source_sha256: str
    upstream: str
    notes: str = ""
    notes_by_arch: Dict[str, str] = field(default_factory=dict)
    components: List[str] = field(default_factory=list)

    def applies_to(self, artifact):
        return not self.components or artifact.component in self.components

    def provenance(self, arch):
        """The record written under ``vendored_components`` for one image."""
        record = {
            "name": self.name,
            "source_path": self.source_path,
            "source_sha256": self.source_sha256,
            "upstream": self.upstream,
        }
        notes = self.notes_by_arch.get(arch, self.notes)
        if notes:
            record["notes"] = notes
        return record


@dataclass
class Recipe:
    """A project/version/toolchain combination to add to the corpus."""

    # Corpus family name; also the data/<family>/ directory.
    family: str
    version: str
    source: Source
    build: List[BuildStep]
    artifacts: List[Artifact]
    # Toolchain ids from corpus.toolchain, e.g. ["mingw13_x86", "mingw13_x64"].
    toolchains: List[str]
    # Additional pinned sources a build needs, as {placeholder: Source}. Each
    # is fetched and verified like the main source, and the placeholder
    # expands to the downloaded archive (or checkout) path inside build steps.
    # Dependencies that are statically linked into the artefact have to come
    # through here, or their version and digest go unrecorded.
    extra_sources: Dict[str, Source] = field(default_factory=dict)
    # Free-form provenance recorded next to the generated data.
    upstream: str = ""
    license: str = ""
    notes: str = ""
    # Packages of this build that must be installed on the host, checked up
    # front so a recipe fails before spending time on a download.
    requires: List[str] = field(default_factory=list)
    # Drop MinGW C runtime glue that every DLL links in, so it is not
    # mis-attributed to this family. See corpus.baseline.
    drop_crt_glue: bool = True
    # Regular expressions (re.search) over SMDA's function names. A function
    # whose name matches any of them is removed from the report, after the
    # glue baseline has been applied, and counted in the artefact's
    # provenance as excluded_function_count so kept + excluded is still the
    # image total.
    #
    # This exists for statically linked code that cannot be kept out of the
    # image and is not the recipe's family: a Rust cdylib carries the
    # precompiled core and alloc whatever the crate does, and the linker
    # policy of this corpus (no section folding or unreferenced-code
    # elimination) keeps all of it. The baseline cannot remove it because
    # that is measured from C probes; a name pattern can. Use a pattern that
    # states what the family IS (a negative lookahead on its own namespace)
    # rather than listing what it is not, so a runtime symbol nobody
    # anticipated is excluded by default instead of filed under the project.
    exclude_functions: List[str] = field(default_factory=list)
    # Minimum share of functions that must carry a recovered symbol before the
    # build is accepted. Lower it only for projects that genuinely cannot keep
    # symbols; 0 disables the check.
    min_named_ratio: float = 0.5
    # Minimum number of functions this recipe's artefacts must yield, in place
    # of config.MIN_USEFUL_FUNCTIONS. None means that floor applies.
    #
    # The floor exists to catch a build accident - an empty stub, the wrong
    # artefact picked up - and eight is above every such accident and below
    # every real project anyone had tried. Then a real project turned up
    # below it: 4g3nt47/Obfuscator has seven functions, all seven of them
    # present and correct, and no driver can raise that because there is no
    # library API to instantiate.
    #
    # So this is only ever for a project that genuinely contains that few
    # functions, and the number set has to be the count that was measured in
    # the artefact, stated in the recipe. It must never be used to make a
    # defective build pass: a truncated or stub build fails this floor for
    # exactly the reason the floor is there, and lowering it to admit one is
    # how this corpus would start shipping build accidents as reference data.
    # Set it to what the project has, not to what the build produced.
    min_functions: Optional[int] = None
    # What actually governs optimization for this build, recorded as
    # provenance: most upstream build systems set their own flags and ignore
    # the CFLAGS this tooling exports.
    build_flags: str = "upstream default"
    # Third-party code the source tree carries and the artefacts compile in;
    # see VendoredComponent.
    vendored_components: List[VendoredComponent] = field(default_factory=list)
    # Host tools whose version the build depends on but the recipe does not
    # install - the compiler is recorded already, an assembler such as nasm
    # is not - as {name: argv of a command that prints its version}. The
    # pipeline runs each before building and records the first line it
    # prints under ``host_tools`` in every entry the build writes. A tool
    # that cannot report its version fails the build rather than going
    # unrecorded.
    host_tools: Dict[str, List[str]] = field(default_factory=dict)

    def vendored_provenance(self, artifact, arch):
        """``vendored_components`` for one artefact and arch, or None."""
        records = [component.provenance(arch)
                   for component in self.vendored_components
                   if component.applies_to(artifact)]
        return records or None

    def slug(self, toolchain_id, artifact, arch=None):
        """Corpus filename stem, following the data/libzlib naming scheme:

        ``<family>_<version>_<toolchain>_<arch>_<component>``

        ``family`` is the artefact's, not the recipe's, so the stem always
        names the directory the artefact is filed under.

        ``arch`` comes from the disassembled binary rather than the toolchain,
        because a build system can drive both cross compilers itself and emit
        32- and 64-bit output from a single run.
        """
        from .toolchain import get_toolchain

        toolchain = get_toolchain(toolchain_id)
        # A blob was compiled by whoever committed it upstream. Naming it after
        # the toolchain that merely ran the extraction would be a lie baked
        # into the filename, so those are labelled by their real compiler.
        producer = "msvc" if artifact.is_blob else toolchain.short_id
        # The artefact's own family, which is what the pipeline files it under
        # (data/<artifact.family or recipe.family>/). Naming the stem after the
        # recipe's family instead put an artefact attributed to a vendored
        # project in that project's directory under a filename claiming the
        # host project - the one case Artifact.family exists for.
        family = artifact.family or self.family
        parts = [family, self.version, producer, arch or toolchain.arch]
        component = artifact.component or _basename_component(artifact.path)
        parts.append(component)
        slug = "_".join(p for p in parts if p)
        # The stem becomes a filename and then a URL in the README table. A
        # space truncates a markdown link and a parenthesis closes it early,
        # so a version like "GCC 13.2 (mingw-w64)" yields a row that points
        # nowhere - which is worth failing the build over rather than
        # discovering in rendered markdown.
        hostile = set(slug) & set(' ()[]<>"\'`|#?%')
        if hostile:
            raise ValueError(
                "%r is not usable as a filename or a URL: remove %s from the "
                "family, version or component" % (slug, "".join(sorted(hostile))))
        return slug


def _basename_component(path):
    import os

    return os.path.basename(path)
