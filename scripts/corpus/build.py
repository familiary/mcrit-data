"""Run a recipe's build steps against one toolchain."""

import os
import re
import shlex
import shutil
import subprocess

from . import config
from .toolchain import get_toolchain


class BuildError(RuntimeError):
    pass


_PLACEHOLDER = re.compile(r"\{(\w+)\}")


def _substitute(text, placeholders):
    """Expand ``{key}`` placeholders in one pass.

    One pass matters: replacing key by key meant a value that happened to
    contain "{cc}" - a path, a flag - was itself rewritten by a later key.
    Unknown placeholders are left alone, because build steps legitimately
    contain braces of their own.
    """
    return _PLACEHOLDER.sub(
        lambda match: placeholders.get(match.group(1), match.group(0)), text)


def _shell_path(value):
    """Quote a filesystem path for interpolation into a ``shell=True`` command.

    REPO_ROOT and MCRIT_DATA_WORK_DIR are not under this tooling's control and
    may contain spaces, which would split the command into two words. Only the
    value is quoted, not the whole argument, because recipes glue suffixes on
    ("{repo}/scripts/...", "-I{absl}"); both sh and the Windows argv parser
    join adjacent quoted and unquoted runs back into a single word.
    """
    if os.name != "nt":
        return shlex.quote(value)
    # cmd.exe expands %VAR% even inside double quotes, and a literal double
    # quote cannot be escaped in this position at all, so such a path cannot
    # be made safe - fail rather than run a command that means something else.
    if '"' in value or "%" in value:
        raise BuildError("path %r contains a character that cannot be quoted "
                         "for cmd.exe; move the checkout or set "
                         "MCRIT_DATA_WORK_DIR somewhere without %% or \"" % value)
    return '"%s"' % value if re.search(r"[\s&|<>^(),;=]", value) else value


def check_requirements(recipe):
    missing = [tool for tool in recipe.requires if shutil.which(tool) is None]
    if missing:
        raise BuildError("missing required tools: %s" % ", ".join(missing))


def host_tool_versions(recipe):
    """{tool: version line} for every tool in ``recipe.host_tools``.

    The first non-empty line the command prints, stdout before stderr, the
    way Toolchain.version reads a compiler banner. A command that is missing,
    fails, or prints nothing is a BuildError: the point of declaring the tool
    is that its version ends up in provenance, and a build that cannot say
    which one it used should not produce records that look complete.
    """
    versions = {}
    for tool, argv in sorted(recipe.host_tools.items()):
        try:
            out = subprocess.run(list(argv), capture_output=True, text=True,
                                 check=True)
        except (OSError, subprocess.CalledProcessError) as error:
            raise BuildError("cannot read the version of host tool %s (%s): %s"
                             % (tool, " ".join(argv), error))
        lines = [line.strip() for line in (out.stdout + "\n" + out.stderr)
                 .splitlines() if line.strip()]
        if not lines:
            raise BuildError("host tool %s printed no version (%s)"
                             % (tool, " ".join(argv)))
        versions[tool] = lines[0]
    return versions


def check_vendored_sources(recipe, source_root):
    """Fail if a declared vendored file is missing or not the declared one.

    A VendoredComponent names a file and its digest in the pinned source.
    Checking that against the tree actually built is what keeps the
    declaration from describing a file a source bump has changed or removed.

    The file matches if its bytes do, or if they do once CRLF is folded to
    LF. Declared digests are of upstream's file as published, and git on the
    Windows runners checks sources out with core.autocrlf=true, so a file
    committed with LF arrives there with CRLF and a different digest - which
    failed every MSVC build of a recipe with a declaration. Folding is only
    the fallback, because some upstreams publish CRLF themselves (7-Zip's
    C/Blake2s.c) and their declared digest is of those bytes. Any other
    change to the file still fails.
    """
    import hashlib

    problems = []
    for component in recipe.vendored_components:
        path = os.path.join(source_root, component.source_path)
        try:
            with open(path, "rb") as handle:
                content = handle.read()
        except OSError:
            problems.append("%s is not in the source tree" % component.source_path)
            continue
        digest = hashlib.sha256(content).hexdigest()
        if digest != component.source_sha256 and b"\r\n" in content:
            folded = hashlib.sha256(content.replace(b"\r\n", b"\n")).hexdigest()
            if folded == component.source_sha256:
                digest = folded
        if digest != component.source_sha256:
            problems.append("%s has sha256 %s, the recipe declares %s"
                            % (component.source_path, digest,
                               component.source_sha256))
    if problems:
        raise BuildError("vendored_components do not match the source: "
                         + "; ".join(problems))


def run_build(recipe, toolchain_id, source_root, log_path, dependencies=None):
    """Execute every build step, then confirm the declared artefacts exist.

    A step that exits non-zero aborts the build unless it is marked
    ``allow_failure``; a declared artefact that is missing afterwards is an
    error even when every step reported success, because a build system that
    silently skips a target is exactly the failure mode this guards against.
    """
    toolchain = get_toolchain(toolchain_id)
    placeholders = toolchain.placeholders()
    dependencies = dependencies or {}
    # A dependency key silently winning over a toolchain placeholder would
    # rewrite every {cc} or {arch} in the recipe to a checkout path, and the
    # build would fail somewhere far away from the cause.
    shadowed = sorted(set(dependencies) & set(placeholders))
    if shadowed:
        raise BuildError("extra_sources key(s) %s shadow toolchain placeholders; "
                         "rename them" % ", ".join(shadowed))

    # Paths, kept unquoted here because these expansions land in cwd, in
    # artefact paths and in env values, none of which go through a shell.
    paths = {
        "source_root": source_root,
        # Lets a recipe call a helper that ships with this tooling, e.g. the
        # shellcode extractor, without hardcoding where the repository lives.
        "repo": config.REPO_ROOT,
        # Documented in recipe.BuildStep: where a step may drop output that is
        # not part of the source tree.
        "out": config.ARTIFACT_DIR,
    }
    # Pinned dependency archives/checkouts, addressable by their recipe key.
    paths.update(dependencies)
    placeholders.update(paths)
    shell_placeholders = dict(placeholders)
    shell_placeholders.update({k: _shell_path(v) for k, v in paths.items()})

    env = dict(os.environ)
    env.update(toolchain.build_env())

    with open(log_path, "w") as log:
        log.write("# toolchain: %s (%s)\n" % (toolchain.id, toolchain.cc))
        for step in recipe.build:
            command = _substitute(step.command, shell_placeholders)
            cwd = os.path.join(source_root, _substitute(step.cwd, placeholders))
            step_env = dict(env)
            step_env.update({k: _substitute(v, placeholders) for k, v in step.env.items()})
            log.write("\n$ (%s) %s\n" % (step.cwd, command))
            log.flush()
            result = subprocess.run(command, shell=True, cwd=cwd, env=step_env,
                                    stdout=log, stderr=subprocess.STDOUT)
            if result.returncode != 0 and not step.allow_failure:
                raise BuildError("build step failed (exit %d): %s\n  see %s"
                                 % (result.returncode, command, log_path))

    produced = []
    for artifact in recipe.artifacts:
        path = os.path.join(source_root, _substitute(artifact.path, placeholders))
        if not os.path.isfile(path):
            raise BuildError("build reported success but artefact is missing: %s\n  see %s"
                             % (path, log_path))
        if os.path.getsize(path) == 0:
            raise BuildError("build produced an empty artefact: %s" % path)
        # A declared PDB is resolved here rather than by the caller, so it goes
        # through the same substitution the artefact path does. It was not, and
        # a BlackBone.pdb under build\{msbuild_platform}\ was handed to SMDA
        # with the placeholder still in it - which SMDA has no way to report,
        # so the build looked fine and produced 1837 anonymous functions.
        pdb_path = ""
        if artifact.pdb:
            pdb_path = os.path.join(source_root, _substitute(artifact.pdb, placeholders))
            if not os.path.isfile(pdb_path):
                raise BuildError(
                    "artefact %s declares a PDB that the build did not produce: "
                    "%s\n  without it the report carries no symbols\n  see %s"
                    % (artifact.path, pdb_path, log_path))
        produced.append((artifact, path, pdb_path))
    return produced
