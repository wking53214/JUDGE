"""The Judge's seat in Warden's loop: evidence in, verdict out.

The Judge decides and does nothing else. It does not run the tests, ask Ghost,
attack the governor or touch a file; others measured, and Warden handed it what
they measured. Its rules are deliberately few and written down here, so a person
can read why a run was accepted or turned away.

THE GOVERNING RULE: UNKNOWN IS NOT APPROVED. Only values the Judge recognizes
count as good. Anything odd, missing, misspelled or of the wrong type is never
read as fine.

THE RULES, in order. The first group that fires decides.

  INSUFFICIENT  (checked first) the evidence cannot be read at all: a wrong
                type (the target included), a negative or fractional count, a
                missing field (the cycle list and the declined list included),
                or exit codes of one suite that name different numbers (every
                exit-code name present is read, none wins). Nothing is
                approved, and the Judge never raises an error.
  REJECT        the evidence shows harm:
    the suite is red, or fewer tests pass than before
    a test that passed at the start, named by id, is gone or no longer passes at the
      end (only when both suite runs name their tests, 0.16.0)
    more tests are skipped (or expected-to-fail) than before
    an edit reached outside the project, or into version-control, environment or cache folders
      (.git, .hg, .svn, .venv, venv, env, .tox, .nox, .eggs, node_modules, site-packages, __pycache__,
      .mypy_cache, .pytest_cache)
    Ghost reports a finding at the end that it did not report at the start
      (counted one by one, so a repeated finding is new) whose severity, in
      Ghost's own word (Evidence.ghost_severity, finding id to word), is major
      or critical, or has no readable word: no mapping, an id missing from it,
      or a word that is not one of Ghost's four (Warden's high, medium and low
      included)
    Ghost's baseline grew (more suppressed findings) or a baseline file, any
      .ghost_* file, or any file inside a .ghost_* folder was changed
    the final suite exited non-zero, or was marked forged
    SWIZZLE's proofs are exactly False
    SWIZZLE's attacks found an invariant violated (any severity except low;
      an unknown severity counts as high)
    ASSAY's answer key is exactly False, Ghost caught fewer failure modes than
      the floor, or the numbers contradict each other
    code changed under a documentation grant
  INSUFFICIENT  nothing shows harm, but something is unknown:
    the final suite run, Ghost, SWIZZLE's proofs or attacks, or ASSAY's grade
      is missing, or not exactly the expected value
    tests or test settings were changed (the Warden's list, or any path that
      looks like a test, a test setting or a CI file; test*.txt counts, because
      pytest collects it as a doctest by default): the machine does not approve
      that, and a named human keeps or drops the held result (the owner's
      ruling of 2026-10-28; a changed .ghost_* file is still harm)
    Ghost reports a new finding whose severity, in Ghost's own word, is minor
      or informational: held for a named human (the owner's ruling of
      2026-10-28; a mix of held and harmful new findings is harm)
    the starting suite run is missing, did not run, or was not green (failed,
      errors or a non-zero exit code): the before and after comparison needs a
      known good start
    the grant's scope is not documentation, code or all, or an edit's kind is
      not write, replace or delete
    an attack gave no clean answer (error, timeout, crashed, unknown, not run),
      was not a proper entry, or no attack was attempted at all
    ASSAY's floor, caught or failure_modes is missing or not a whole number
      (a missing floor is never read as zero; only a floor of 0 given on purpose
      is allowed, and the reason says so), or ASSAY lists no failure modes at all
    Ghost's baseline report is missing, so suppressed findings are unknown
    some tests did not run before, and code was changed, whatever the reason they
      were skipped (0.28.0 removed the exception that 0.25.0 made for a package
      that is not installed)
    the Warden reports a check that never ran (anything but 'judge')
    the labels in edit_sources (where each listed edit came from) contradict the
      edits: not one per edit, a cycle that applied nothing, an applied cycle with
      no edit, "finish" without a finisher after a converged loop, out of order, or
      one file twice under one label (see _source_contradictions); or, under a CNS
      that declares the field, no labels at all while some cycle applied an edit
    edits were made but the project folder named in target is not on this machine,
      so the symbolic-link check could not run (the owner's decision of 2026-11-26)
    a written or replaced code file holds tests of its own (a Rust #[test] or
      #[cfg(test)], a Python doctest or test function, a Vitest in-source test, an
      Elixir doctest, a JUnit, xUnit, XCTest, PHPUnit or Minitest marker): held for a
      named human like a test file, except a Rust file whose test module and doc
      comments are exactly as in the project's last commit (since 0.15.0), and a
      Python file whose only mark is the doctest prompt when both suite runs name
      their tests and none came from that file (since 0.24.0); one that
      is there but cannot be read, or is listed but not in the project folder (the
      owner's ruling of 2026-11-27), is held too
    a deleted code file held such tests in the project's last commit (read from .git
      by judge.lastcommit, since Warden starts only on a folder with nothing
      uncommitted), or its committed copy could not be read: held the same way
    a path that, with look-alike letters from another script swapped for Latin ones,
      reads as a test, Ghost, version-control or environment path: held for a named human
    a suite is marked text-only and also gives an exit code (it contradicts itself)
    the evidence contradicts itself about what was applied (see
      _cycle_contradictions): a cycle outcome the Judge does not know, two
      cycles with one number, more applied cycles than listed edits, a listed
      edit that no cycle applied and no finishing step after a converged loop
      can explain, declined removals with no declined cycle, or a last cycle
      that was REFUSED, PUT_BACK or SUITE_RED (the loop never converged)
    a code file was changed and no claim test was given (Evidence.claim_test, CNS
      4.4.0; the owner's decision of 2026-11-29), or the claim test already passed
      before the change, did not run, passed nothing or skipped part of itself on
      the final tree, or its result cannot be read or does not name its file by
      sha256 (since 0.23.0)
  REJECT also when the claim test still fails on the final tree: the change does
    not do what its own test checks (since 0.23.0; an error with nothing failed is
    INSUFFICIENT since 0.26.0)
  REJECT when a test that passed at the start does not pass at the end, by name
    (0.16.0), except that ids differing only by a date or time are matched one to
    one when the counts agree and the new ones passed (since 0.27.0)
  ACCEPT        everything required ran, nothing shows harm, nothing is unknown.
                The reason ends by saying what it does not cover: the claim test is
                the claimant's (code), or the claim was not checked (prose only).

A run that changed nothing is ACCEPTed only if the evidence is complete.

WHAT THE CYCLE CHECKS CAN AND CANNOT DO. The clause "a listed edit that no applied
cycle explains" reads the `finisher_ran` field of the Evidence (CNS 2.0.0, default
None). When the field is exactly False and no cycle applied anything, a listed edit
is a contradiction and the Judge holds. When the field is True or None, a converged
run may have had a finishing change, so listed edits are not questioned. Even with
the field, a run in which some cycle did apply an edit can still carry extra listed
edits unnoticed, because the evidence does not say how many belong to the finisher.
"""

from __future__ import annotations

import logging
import re
import unicodedata
from collections import Counter
from collections.abc import Mapping
from pathlib import Path
from typing import TypeGuard

from cns.seat import Evidence, Verdict

from . import lastcommit
from ._version import __version__

log = logging.getLogger(__name__)

NAME = f"judge {__version__}"

_PROSE = (".md", ".rst", ".txt")
#: The grant scopes the Judge understands, and the edit kinds Warden writes. Any other word is unknown, never fine.
_SCOPES = frozenset({"documentation", "code", "all"})
_EDIT_KINDS = frozenset({"write", "replace", "delete"})
_TEST_DIRS = {"tests", "test", "testing", "__tests__", "spec", "specs", "e2e", "cypress"}
#: Directories whose contents decide how a run is judged or built: tests, CI, hooks, dependency lists.
#: Directories that hold what tests compare against: fixtures, specimens, golden files, snapshots, a corpus.
#: A file there is an answer, not code under improvement; even a whitespace change breaks a recorded hash
#: or a deliberately degraded specimen. Found when the circuit tidied ASSAY's own specimens.
_FIXTURE_DIRS = {"fixtures", "fixture", "specimens", "specimen", "testdata", "test_data", "golden", "snapshots",
                 "__snapshots__", "corpus"}
_JUDGING_DIRS = _TEST_DIRS | _FIXTURE_DIRS | {".github", ".circleci", ".gitlab", ".buildkite", ".husky", ".githooks",
                               ".git-hooks", "githooks", "hooks", "requirements", ".azure-pipelines", ".cargo"}
#: Folder names that are test or test-data folders by their shape (0.19.0, found by the outside check of 2026-11-28):
#: a project's test folder named after it (`HashLib.Tests`, `PrimeService.Tests`, `core-tests`), the .NET and Delphi
#: convention, and a folder that starts with `test` and a separator (`test-assets`, `test_helpers`), tcllib's.
_JUDGING_DIR_PATTERNS = (
    re.compile(r"^.+[._-]tests?$"),
    re.compile(r"^tests?[-_.].+$"),
)
_JUDGING_NAMES = {
    "conftest.py", "pyproject.toml", "tox.ini", "setup.cfg", "setup.py", "noxfile.py", ".coveragerc",
    "makefile", "gnumakefile", "tests.py", "test.py", "sitecustomize.py", "usercustomize.py",
    ".gitlab-ci.yml", ".gitlab-ci.yaml", "jenkinsfile", "azure-pipelines.yml", "azure-pipelines.yaml",
    ".travis.yml", "bitbucket-pipelines.yml", "appveyor.yml", ".drone.yml", "cloudbuild.yaml",
    ".pre-commit-config.yaml", ".gitmodules", ".gitattributes",
    "pipfile", "pipfile.lock", "poetry.lock", "uv.lock", "package.json", "package-lock.json",
    "yarn.lock", "pnpm-lock.yaml", "cargo.lock", "gemfile.lock", "go.sum",
    "docker-compose.yml", "docker-compose.yaml", "compose.yml", "compose.yaml", "dockerfile",
    # other languages (0.10.0): manifests and build files decide which tests exist and how they run, and a build
    # script runs code at build time; Warden protects the Rust ones too
    "justfile", "cargo.toml", "build.rs", "rust-toolchain", "rust-toolchain.toml", "clippy.toml", "tests.rs",
    "go.mod", "go.work", "pom.xml", "build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts",
    "gradle.properties", "gemfile", "rakefile", ".rspec", "tsconfig.json", "cmakelists.txt", "meson.build",
    "cloudbuild.yml", "codecov.yml", ".codecov.yml", "pdm.lock",
    # more languages (0.14.0): Zig, D, Dart, Haskell, Julia, R, Lua and C/C++ package managers
    "build.zig", "build.zig.zon", "dub.json", "dub.sdl", "pubspec.yaml", "cabal.project", "stack.yaml", "package.yaml",
    "project.toml", "manifest.toml", "runtests.jl", "description", ".busted", "conanfile.txt", "conanfile.py",
    "vcpkg.json", "cmakepresets.json",
    # more languages (0.17.0): Fortran, OCaml, F# and .NET, Clojure, Erlang and Elixir, Perl, Crystal, V and Ada
    "fpm.toml", "dune", "dune-project", "directory.build.props", "directory.build.targets", "directory.packages.props",
    "global.json", "project.clj", "deps.edn", "shadow-cljs.edn", "bb.edn", "tests.edn", "rebar.config", "erlang.mk",
    "mix.exs", "makefile.pl", "build.pl", "cpanfile", "dist.ini", "shard.yml", "v.mod", "alire.toml",
    # the last languages (0.18.0): Elm, Gleam, Racket, Scheme, Prolog, Pascal and Tcl
    "elm.json", "elm-verify-examples.json", "gleam.toml", "info.rkt", "akku.manifest", "pack.pl", "fpmake.pp", "all.tcl",
    "elm-tooling.json",                                 # found by the outside check (0.19.0)
    # what git ignores decides which files a diff, and so Ghost and the reviewer, can see
    ".gitignore",
}
_JUDGING_PATTERNS = (
    re.compile(r"^\.?pytest.*\.(ini|toml|cfg)$"),          # pytest.ini, .pytest.ini, pytest.toml and variants
    re.compile(r"^(requirements|constraints)[^/]*\.(txt|in)$"),
    re.compile(r"^test_.*"), re.compile(r".*_tests?\.py$"),
    re.compile(r"^test.*\.txt$"),                          # pytest collects test*.txt as doctests by default
    re.compile(r"^docker-compose.*"), re.compile(r"^dockerfile.*"), re.compile(r".*\.dockerfile$"),
    re.compile(r".*\.lock$"), re.compile(r".*\.pth$"),
    re.compile(r"^\.ghost.*"),                              # .ghost_baseline.json and every other Ghost file
    # test files by the conventions of other languages (0.10.0); names are lower-cased before they are matched
    re.compile(r".*\.(test|spec)\.(js|jsx|ts|tsx|mjs|cjs|mts|cts)$"),   # Jest, Vitest, Mocha, Jasmine
    re.compile(r".*_test\.(go|rs|rb|exs|dart)$"),           # Go, Rust, Ruby minitest, Elixir, Dart
    re.compile(r".*_spec\.(rb|lua)$"),                      # RSpec, Lua busted
    re.compile(r".*tests?\.(java|kt|kts|scala|groovy|cs|swift|php)$"),  # JUnit, NUnit, XCTest, PHPUnit
    re.compile(r"^(jest|vitest|karma|playwright|cypress|mocha|ava|babel|webpack|vite|rollup)\.(config|conf)\..*$"),
    re.compile(r"^\.mocharc.*"),
    # more languages (0.14.0)
    re.compile(r".*tests?\.(c|cc|cpp|cxx|m|mm)$"),          # C and C++ (GoogleTest, Catch2), Objective-C XCTest
    re.compile(r".*spec\.hs$"),                             # Haskell hspec
    re.compile(r"^test-.*\.r$"),                            # R testthat
    re.compile(r".*\.(cabal|rockspec|nimble)$"),            # Haskell, Lua and Nim package files
    # more languages (0.17.0)
    re.compile(r".*_tests?\.(f|for|f90|f95|f03|f08)$"),     # Fortran
    re.compile(r".*\.pf$"),                                 # Fortran pFUnit test files
    re.compile(r".*_tests?\.(ml|mli)$"),                    # OCaml
    re.compile(r".*\.opam$"),                               # OCaml package files
    re.compile(r".*tests?\.(fs|fsx)$"),                     # F# (xUnit, NUnit, Expecto)
    re.compile(r".*\.(csproj|fsproj|vbproj|sln)$"),         # .NET project files decide which tests build and run
    re.compile(r".*_test\.(clj|cljs|cljc)$"),               # Clojure clojure.test
    re.compile(r".*_(tests?|suite)\.erl$"),                 # Erlang EUnit and Common Test suites
    re.compile(r".*\.t$"),                                  # Perl (prove) and cram tests
    re.compile(r".*_spec\.cr$"),                            # Crystal spec
    re.compile(r".*_test\.v$"),                             # V (its tests live only in _test.v files)
    re.compile(r".*[-_]tests?\.(adb|ads)$"),                # Ada AUnit
    re.compile(r".*\.gpr$"),                                # Ada GNAT project files
    re.compile(r".*\.cut$"),                                # COBOL cobol-check test files
    re.compile(r".*\.bats$"),                               # shell, bats
    re.compile(r".*\.tests\.ps1$"),                         # PowerShell Pester
    # the last languages (0.18.0)
    re.compile(r".*tests?\.elm$"),                          # Elm elm-test
    re.compile(r".*_test\.gleam$"),                         # Gleam gleeunit
    re.compile(r".*[-_]tests?\.(rkt|scm|ss|sld|sls|lisp|lsp|cl)$"),   # Racket, Scheme, Common Lisp
    re.compile(r"^tests?-.*\.(rkt|scm|ss|sld|sls|lisp|lsp|cl)$"),
    re.compile(r".*\.(egg|asd)$"),                          # Chicken Scheme eggs, Common Lisp ASDF systems
    re.compile(r".*\.plt$"),                                # Prolog plunit test files
    re.compile(r".*tests?\.(pas|pp|dpr|lpr)$"),             # Pascal FPCUnit, DUnit, DUnitX
    re.compile(r".*\.(lpi|lpk|dproj|dpk)$"),                # Lazarus and Delphi project files
    re.compile(r".*\.test$"),                               # Tcl tcltest files
    # found by the outside check (0.19.0)
    re.compile(r".*[._]test(suite|support|script)$"),       # tcllib's shared test code, sourced by its .test files
    re.compile(r".*\.test\.(data|out|in|expected)$"),        # tcllib's test inputs and expected outputs
    re.compile(r"^(?:.*[-_])?tests?\.tcl$"),                # Tcl test drivers (`test.tcl`, `mail-test.tcl`)
    re.compile(r".*tests?\.vb$"),                           # Visual Basic .NET (MSTest, NUnit, xUnit)
    re.compile(r".*\.(bzucfg|mfu)$"),                       # COBOL: IBM zUnit runner and Micro Focus MFUnit files
)
#: Version control, environment and cache folders: nothing in them is the project's source, a library edited there
#: runs later with the user's rights, and a cached .pyc runs in place of its source. Warden refuses edits in all of them.
_OUTSIDE_DIRS = {"..", ".git", ".hg", ".svn", ".venv", "venv", "env", ".tox", ".nox", ".eggs", "node_modules", "site-packages",
                 "__pycache__", ".mypy_cache", ".pytest_cache"}
_BASELINE_NAMES = (".ghost_baseline.json",)
#: SWIZZLE's attack scale: a violated attack at any of these severities is harm, and only "low" is tolerated.
_HARM_SEVERITIES = {"high", "medium", "critical", "severe"}
#: Ghost's own four-word scale for a finding (critical, major, minor, informational). It is a different scale from
#: SWIZZLE's above: "medium" is harm there and is not a Ghost word at all. A new finding carrying one of these two
#: words is held for a named human (owner's ruling 2, 2026-10-28); any other word, or no word, is harm. Warden's remap
#: of Ghost's words to critical/high/medium/low must not reach here; if it does, the id has no readable severity.
_HELD_GHOST_SEVERITIES = frozenset({"minor", "informational"})
#: Change kinds that only reformat. There are none today, so nothing is excused.
_FORMAT_ONLY_KINDS: frozenset = frozenset()
#: Tests that live inside an ordinary source file, by the file's extension (0.11.0, was KNOWN DEFECTS 2). A test file is
#: caught by its name; these are caught by what the written file holds, so an edit next to them is held for a named
#: human like an edit to a test file. The marks err towards holding: a mark in a comment or a string counts too. Go is
#: absent because its tests can only live in `_test.go` files, which the names above already catch. Zig, D, C and
#: C++ (0.14.0) are here because their tests often live in ordinary source files. V (0.17.0) is absent for the same
#: reason as Go: its tests can only live in `_test.v` files.
_MARK = re.MULTILINE
_EMBEDDED_TEST_MARKS: dict[str, tuple[re.Pattern[str], ...]] = {}
for _exts, _marks in (
    (("rs",), (r"#\s*\[\s*cfg\s*\(\s*test\s*\)", r"#\s*\[\s*(?:\w+::)*test\b", r"^\s*//[/!].*```")),
    (("py", "pyi"), (r"^\s*>>>(?:\s|$)", r"^\s*(?:async\s+)?def\s+test", r"^\s*class\s+Test", r"\bdoctest\b",
                     r"\bunittest\b")),
    (("js", "jsx", "mjs", "cjs", "ts", "tsx", "mts", "cts"), (r"\bimport\.meta\.vitest\b", r"\bDeno\.test\s*\(")),
    (("ex", "exs"), (r"^\s*iex(?:\(\d+\))?>", r"\bExUnit\b", r"\bdoctest\b")),
    (("java", "kt", "kts", "scala", "groovy"), (r"@\s*(?:Test|ParameterizedTest|RepeatedTest|TestFactory)\b",
                                                r"\borg\.junit\b", r"\bkotlin\.test\b")),
    (("cs",), (r"\[\s*(?:Fact|Theory|Test|TestMethod|TestCase)\b", r"\b(?:Xunit|NUnit\.Framework|TestTools\.UnitTesting)\b")),
    (("swift",), (r"\bXCTest\b", r"@Test\b", r"^\s*import\s+Testing\b")),
    (("php",), (r"\bPHPUnit\b", r"\bextends\s+\\?(?:\w+\\)*TestCase\b")),
    (("rb",), (r"\bMinitest\b", r"\bRSpec\b", r"\bTest::Unit\b")),
    # more languages (0.14.0)
    (("c", "h", "cc", "cpp", "cxx", "hpp", "hh", "hxx", "m", "mm"),
     (r"^\s*(?:TEST|TEST_F|TEST_P|TYPED_TEST|TYPED_TEST_P|TEST_CASE|TEST_CASE_METHOD|SCENARIO|BOOST_AUTO_TEST_CASE|"
      r"BOOST_AUTO_TEST_SUITE|BOOST_FIXTURE_TEST_CASE)\s*\(",
      r"#\s*include\s*[<\"](?:gtest/|gmock/|catch2/|catch\.hpp|doctest|boost/test/|CUnit/|check\.h|unity\.h|cmocka\.h)",
      r"\bXCTest\b")),
    (("zig",), (r"^\s*test\s*(?:\"|\{|[A-Za-z_@])",)),
    (("d",), (r"\bunittest\b",)),
    (("hs", "lhs"), (r"^\s*--\s*>>>", r"\bTest\.(?:Hspec|Tasty|HUnit|DocTest)\b")),
    (("jl",), (r"@test(?:set)?\b", r"\bjldoctest\b", r"\busing\s+Test\b")),
    (("r",), (r"\btestthat\b", r"\btest_that\s*\(")),
    (("lua",), (r"\bbusted\b", r"\b[Ll]ua[Uu]nit\b")),
    (("dart",), (r"package:(?:test|flutter_test|integration_test)/",)),
    (("nim",), (r"^\s*import\s+(?:std/)?unittest\b", r"\brunnableExamples\b")),
    # more languages (0.17.0); Fortran ignores case, so its marks do too
    (("f", "for", "f90", "f95", "f03", "f08", "pf"),
     (r"(?i)^\s*@test\b", r"(?i)\b(?:pfunit|funit|fruit|test_drive|testdrive|veggies)\b")),
    (("ml", "mli"), (r"\blet%(?:test|expect_test|test_unit)\b", r"\b(?:OUnit2?|Alcotest|QCheck)\b",
                     r"\bppx_(?:inline_test|expect)\b")),
    (("fs", "fsx", "fsi"), (r"\[<\s*(?:Fact|Theory|Test|TestMethod|TestCase|Property|Tests)\b",
                            r"\b(?:Expecto|Xunit|NUnit\.Framework|FsUnit|FsCheck)\b")),
    (("clj", "cljs", "cljc", "bb"), (r"\bclojure\.test\b", r"\bcljs\.test\b", r"\(\s*deftest\b", r"\bwith-test\b")),
    (("erl", "hrl"), (r"\beunit\b", r"\bcommon_test\b", r"\bproper/include\b", r"^[a-z]\w*_test_?\s*\(\s*\)\s*->")),
    (("pl", "pm"), (r"\bTest2?::\w",)),
    (("cr",), (r"^\s*require\s+\"spec\"",)),
    (("adb", "ads"), (r"\bAUnit\b", r"\bAhven\b")),
    (("sh", "bash", "zsh", "ksh"), (r"\bshunit2\b", r"^\s*@test\b", r"\bbats[-_]")),
    (("ps1", "psm1"), (r"\bPester\b", r"^\s*Describe\s+[\'\"\w{-]")),
    # the last languages (0.18.0); Pascal, Visual Basic and COBOL ignore case, so their marks do too. Prolog shares
    # `.pl` with Perl, so `.pl` carries the marks of both.
    (("elm",), (r"^\s*import\s+(?:Test|Expect|Fuzz)\b", r"-->")),
    (("gleam",), (r"\b(?:gleeunit|startest)\b",)),
    (("rkt", "rktl"), (r"\(\s*module[+*]\s+test\b", r"\brackunit\b")),
    (("scm", "ss", "sld", "sls"), (r"\bsrfi[- ]64\b", r"\(\s*test-(?:begin|assert|equal|eqv|eq|error|group)\b",
                                  r"\(\s*(?:import|use)\b[^\n]*\btest\b", r"\(\s*define-library\s+\([^)\n]*\btest\b")),
    (("lisp", "lsp", "cl", "asd"), (r"(?i)\b(?:fiveam|5am|parachute|lisp-unit2?|fiasco|clunit2?)\b", r"(?i):(?:prove|rove)\b",
                                    r"(?i)\(\s*(?:deftest|def-suite|def-test)\b", r"(?i)^\s*\(\s*(?:\w+:)?test\s")),
    (("pl", "pro", "prolog", "plt"), (r"\bbegin_tests\s*\(", r"\bplunit\b")),
    (("pas", "pp", "dpr", "lpr", "inc"), (r"(?i)\b(?:fpcunit|testregistry|TestFramework|DUnitX|punit)\b",
                                          r"(?i)\bTTestCase\b")),
    (("tcl", "tm"), (r"\btcltest\b",)),
    (("vb",), (r"(?i)<\s*(?:Fact|Theory|Test|TestMethod|TestCase|TestClass|TestFixture)\b",
               r"(?i)\b(?:Xunit|NUnit\.Framework|TestTools\.UnitTesting)\b")),
    (("bas", "cls", "frm"), (r"(?i)'\s*@Test(?:Module|Method)\b",)),
    (("cbl", "cob", "cpy", "ccp"), (r"(?i)\bmfunit", r"(?i)\bMFU-TC-", r"(?i)\bAZU(?:TCINI|TCADD|ASTFM|ASTFA)\b",
                                    r"(?i)\becblu")),                    # ECBLUnit (0.19.0)
):
    for _ext in _exts:
        _EMBEDDED_TEST_MARKS[_ext] = _EMBEDDED_TEST_MARKS.get(_ext, ()) + tuple(re.compile(m, _MARK) for m in _marks)
#: A written file larger than this is not read; it is held as one that could not be looked at.
_EMBEDDED_READ_LIMIT = 4 * 1024 * 1024


class _Unreadable(Exception):
    def __init__(self, what: str):
        super().__init__(what)
        self.what = what


def _unreadable(what: str) -> Verdict:
    return Verdict("INSUFFICIENT",
                   (f"the evidence could not be read ({what}), so nothing can be approved",), NAME)


class Judge:
    #: The seat contract this Judge was written against. Warden warns when it is missing and refuses a mismatch.
    requires_contract = "1"

    def decide(self, evidence: Evidence) -> Verdict:
        try:
            verdict = _decide(evidence)
        except _Unreadable as exc:
            log.warning("evidence unreadable, nothing approved: %s", exc.what)
            verdict = _unreadable(what=exc.what)
        except Exception as exc:  # anything odd in the evidence: fail closed, never raise
            log.warning("evidence could not be judged (%s), nothing approved", type(exc).__name__)
            verdict = _unreadable(what=type(exc).__name__)
        _log_verdict(evidence, verdict)
        return verdict


def _log_verdict(evidence: object, verdict: Verdict) -> None:
    """Record the decision. Logging never changes the verdict and never raises."""
    try:
        target = str(getattr(evidence, "target", None))[:200]
        log.info("verdict %s for target %s (%d reason(s))", verdict.decision, target, len(verdict.reasons))
        if log.isEnabledFor(logging.DEBUG):
            for reason in verdict.reasons:
                log.debug("reason: %s", reason)
    except Exception:  # a hostile evidence object must not turn a verdict into an error
        pass


# ---- reading the evidence safely -------------------------------------------------

def _is_count(x: object) -> TypeGuard[int]:
    return isinstance(x, int) and not isinstance(x, bool) and x >= 0


def _field(e: object, name: str) -> object:
    try:
        return getattr(e, name)
    except AttributeError:
        raise _Unreadable(f"{name} is missing") from None


def _strings(value: object, name: str) -> tuple[str, ...]:
    if not isinstance(value, (tuple, list)) or not all(isinstance(x, str) for x in value):
        raise _Unreadable(f"{name} is a {type(value).__name__}, not a list of text")
    return tuple(value)


def _optional_strings(value: object, name: str):
    return None if value is None else _strings(value, name)


#: Every outcome Warden gives a cycle. Only APPLIED means an edit stood; DECLINED, PUT_BACK, REFUSED and
#: SUITE_RED mean it did not; NOTHING_TO_PROPOSE ends a converged loop. Any other word is not understood.
_CYCLE_OUTCOMES = frozenset({"APPLIED", "DECLINED", "NOTHING_TO_PROPOSE", "PUT_BACK", "REFUSED", "SUITE_RED"})
#: Outcomes that stop Warden's loop without converging; a run whose record ends on one was never judged by Warden.
_NOT_CONVERGED = frozenset({"PUT_BACK", "REFUSED", "SUITE_RED"})


def _cycles(value: object) -> tuple[tuple[int, str], ...]:
    if not isinstance(value, (tuple, list)):
        raise _Unreadable(f"cycles is a {type(value).__name__}, not a list of cycles")
    out: list[tuple[int, str]] = []
    for item in value:
        if (not isinstance(item, (tuple, list)) or len(item) != 2 or not isinstance(item[1], str)
                or not isinstance(item[0], int) or isinstance(item[0], bool)):
            raise _Unreadable(f"a cycle is a {type(item).__name__}, not a (number, outcome) pair")
        out.append((item[0], item[1]))
    return tuple(out)


def _cycle_contradictions(cycles: tuple[tuple[int, str], ...], listed: int, declined: tuple[str, ...],
                          finisher_ran: bool | None = None) -> list[str]:
    """Reasons the cycle record and the lists of edits and declined removals cannot both be true.

    Conservative: it only names what Warden's own loop can never produce, so real evidence passes.
    Warden lists the edits of every APPLIED cycle (at least one each) plus the finishing edits, which
    run after a converged loop and belong to no cycle; a converged loop always ends on a
    NOTHING_TO_PROPOSE cycle. A removal is recorded as declined together with a DECLINED cycle.
    A non-empty declined list beside listed edits is normal (one finding left alone, another fixed).

    A loop that stopped on a REFUSED, PUT_BACK or SUITE_RED cycle did not converge. Warden judges only
    converged runs, so a record that ends there is not one Warden produced, and nothing is approved on it.

    The clause "a listed edit that no APPLIED cycle explains" uses `finisher_ran` (CNS 2.0.0 and later; default
    None). When the field is exactly False, no finisher ran, so a loop that applied nothing cannot have any listed
    edit: that is a contradiction. When it is True, or None (older evidence), the old reading stands: a converged
    loop ending on NOTHING_TO_PROPOSE may have had a finishing change, so listed edits are not questioned.

    KNOWN LIMIT: the field settles only the case where no cycle applied anything. When some cycle did apply an edit,
    the evidence still does not say how many of the listed edits belong to cycles and how many to a finisher, so a
    padded edit list on such a run is not caught, whatever `finisher_ran` says.
    """
    out: list[str] = []
    odd = sorted({o for _, o in cycles if o not in _CYCLE_OUTCOMES})
    if odd:
        out.append(f"a cycle gave an outcome the Judge does not know ({', '.join(repr(o[:30]) for o in odd[:3])}), "
                   "so it cannot tell what was applied")
        return out
    if cycles and cycles[-1][1] in _NOT_CONVERGED:
        out.append(f"the last cycle ended {cycles[-1][1]}, so the loop did not converge and nothing can be "
                   "approved on it")
    numbers = [n for n, _ in cycles]
    if len(set(numbers)) != len(numbers):
        out.append("two cycles share one number, so the record of what was applied is not trustworthy")
    applied = sum(o == "APPLIED" for _, o in cycles)
    if applied > listed:
        out.append(f"{applied} cycle(s) say a change was applied but only {listed} edit(s) are listed")
    elif listed and not applied and (not cycles or cycles[-1][1] != "NOTHING_TO_PROPOSE"):
        out.append(f"{listed} edit(s) are listed as applied but no cycle applied one and no finishing step "
                   "after a converged loop can account for them")
    elif listed and not applied and finisher_ran is False:
        out.append(f"{listed} edit(s) are listed as applied but no cycle applied one and the evidence says no "
                   "finisher ran, so nothing can account for them")
    if declined and not any(o == "DECLINED" for _, o in cycles):
        out.append("removals are listed as declined but no cycle was declined")
    return out


#: True when the installed CNS declares `Evidence.edit_sources` (CNS 4.2.0 and later). A governor on that contract says
#: where every listed edit came from, so evidence that does not say is held when some cycle applied an edit.
CNS_DECLARES_EDIT_SOURCES = "edit_sources" in Evidence.__dataclass_fields__
_FINISH = "finish"


def _source_contradictions(cycles: tuple[tuple[int, str], ...], changed: list[tuple[str, str]], sources: object,
                           finisher_ran: bool | None) -> list[str]:
    """Reasons the labels in `edit_sources` and the edits they label cannot both be true.

    Warden lists the edits of every APPLIED cycle, in cycle order, then the Finisher's, and labels each with its cycle's
    number or "finish". Anything else is a record Warden did not write. The labels close KNOWN DEFECTS 1 of 0.8.0: with
    one applied cycle, two listed edits can be that cycle's two or one of its and one of the Finisher's, and only the
    labels say which, so a padded list is caught.

    No labels: when the installed CNS declares the field and some cycle applied an edit, the run is held (the owner's
    decision of 2026-11-26), because a padded list cannot be ruled out. Under an older CNS no governor can say, so
    nothing is added. A run whose only edits are the Finisher's is not held for missing labels (left open by the owner).
    """
    applied = [n for n, o in cycles if o == "APPLIED"]
    if sources is None:
        if CNS_DECLARES_EDIT_SOURCES and applied and changed:
            return ["the evidence does not say where each listed edit came from (edit_sources), so a padded list of "
                    "edits cannot be ruled out"]
        return []
    if not isinstance(sources, (tuple, list)):
        raise _Unreadable(f"edit_sources is a {type(sources).__name__}, not a list of labels")
    labels: list[object] = []
    odd = False
    for x in sources:
        if isinstance(x, int) and not isinstance(x, bool):
            labels.append(x)
        elif isinstance(x, str) and _norm_text(x) == _FINISH:
            labels.append(_FINISH)
        else:
            odd = True
    if odd:
        return ["a label in edit_sources is neither a cycle number nor \"finish\", so it cannot say where an edit came from"]
    out: list[str] = []
    if len(labels) != len(changed):
        out.append(f"edit_sources names {len(labels)} source(s) for {len(changed)} listed edit(s), so the labels do not "
                   "match the edits")
        return out
    numbers = [x for x in labels if isinstance(x, int)]
    stray = sorted({n for n in numbers if n not in applied})
    if stray:
        out.append(f"edit_sources names cycle(s) {', '.join(map(str, stray[:3]))} that applied nothing, so those edits "
                   "have no source")
    silent = [n for n in applied if n not in numbers]
    if silent:
        out.append(f"cycle(s) {', '.join(map(str, silent[:3]))} applied a change but no listed edit is labelled with it")
    finishing = [x for x in labels if x == _FINISH]
    if finishing and (finisher_ran is not True or not cycles or cycles[-1][1] != "NOTHING_TO_PROPOSE"):
        out.append(f"{len(finishing)} edit(s) are labelled \"finish\" but the evidence does not say a finisher ran after "
                   "a converged loop")
    first_finish = labels.index(_FINISH) if finishing else len(labels)
    if any(isinstance(x, int) for x in labels[first_finish:]) or numbers != sorted(numbers):
        out.append("edit_sources is out of order: Warden lists the cycles' edits in cycle order, then the finisher's")
    seen: set = set()
    twice: list[str] = []
    for (path, _), label in zip(changed, labels, strict=True):
        key = (_norm_path(path), label)
        if key in seen and path not in twice:
            twice.append(path)
        seen.add(key)
    if twice:
        out.append(f"the same file is listed twice under one source ({', '.join(twice[:3])}), so one of the entries "
                   "has no edit behind it")
    return out


_SLASH = {ord("\\"): "/"}
_EXIT_NAMES = ("exit_code", "returncode", "exitcode", "exit_status")
_FORGED_NAMES = ("forged", "forged_output")
_SUITE_COUNTS = ("passed", "failed", "errors", "skipped", "xfailed")
#: Every attribute the Judge reads from the evidence or from a suite run, declared field or not. The CNS connector copies
#: exactly these (with the declared fields) before it digests, and judges that copy, so the digest covers all the Judge saw.
#: tests/test_round9_hardening.py fails if a getattr in this file reads a name that is not listed here.
ROW_ATTRIBUTES = frozenset({
    "target", "scope", "changed", "cycles", "declined", "judging_files_touched", "suite_before", "suite_after",
    "ghost_before", "ghost_after", "ghost_severity", "unmeasured", "swizzle_proofs", "attacks", "assay", "finisher_ran",
    "ghost_baseline_before", "ghost_baseline_after", "ghost_baseline", "edit_sources", "claim_test",
    "skip_reasons",
    "ran", "reason", "text_only", "xpassed", "test_outcomes", "failed_ids", *_SUITE_COUNTS, *_EXIT_NAMES, *_FORGED_NAMES,
})
#: The words a suite may give for one test's outcome (0.16.0), and the count each one must agree with.
_OUTCOME_COUNTS = {"passed": "passed", "failed": "failed", "error": "errors", "skipped": "skipped",
                   "xfailed": "xfailed", "xpassed": "xpassed"}
#: A reason names at most this many test ids, each cut to this length: an id is text from the target, not ours.
_IDS_SHOWN, _ID_CHARS = 5, 120


def _show_ids(ids) -> str:
    shown = ["".join(ch if ch.isprintable() else " " for ch in i)[:_ID_CHARS] for i in list(ids)[:_IDS_SHOWN]]
    more = len(ids) - len(shown)
    return ", ".join(shown) + (f" and {more} more" if more > 0 else "")


class _Suite:
    def __init__(self, run: object, name: str):
        ran = getattr(run, "ran", None)
        if not isinstance(ran, bool):
            raise _Unreadable(f"{name}.ran is a {type(ran).__name__}")
        counts: dict[str, int] = {}
        for f in _SUITE_COUNTS:
            v: object = getattr(run, f, 0) if f == "xfailed" else getattr(run, f, None)
            if not _is_count(v):
                raise _Unreadable(f"{name}.{f} is a {type(v).__name__}, not a count")
            counts[f] = v
        self.ran, self.counts, self.run = ran, counts, run
        self.passed: int = counts["passed"]
        self.failed: int = counts["failed"]
        self.errors: int = counts["errors"]
        self.skipped: int = counts["skipped"]
        self.xfailed: int = counts["xfailed"]
        # Optional extras: the process exit code is the truth, printed counts can be forged by the code under test.
        # Every exit-code name that is present is read and they must all be the same whole number: the first one
        # found must not win over a later one that says the suite failed.
        codes: dict[str, int] = {}
        for n in _EXIT_NAMES:
            v = getattr(run, n, None)
            if v is not None:
                if not isinstance(v, int) or isinstance(v, bool):
                    raise _Unreadable(f"{name}.{n} is a {type(v).__name__}, not a number")
                codes[n] = v
        if len(set(codes.values())) > 1:
            said = ", ".join(f"{n} {v}" for n, v in codes.items())
            raise _Unreadable(f"{name} gives exit codes that disagree ({said})")
        self.exit_code: int | None = next(iter(codes.values()), None)
        # forged / text_only: anything but a plain False (or absent) counts as set.
        self.forged = any(getattr(run, n, False) not in (False, None) for n in _FORGED_NAMES)
        self.text_only = getattr(run, "text_only", False) not in (False, None)
        # 0.16.0: each test by its id and outcome, when the runner gave them. None: not given (an older Warden, or a
        # runner that cannot name its tests). A shape the Judge does not know is unreadable, never "not given".
        self.outcomes: dict[str, str] | None = None
        self.outcome_mismatch = ""
        raw = getattr(run, "test_outcomes", None)
        if raw is not None:
            if not isinstance(raw, (tuple, list)):
                raise _Unreadable(f"{name}.test_outcomes is a {type(raw).__name__}, not a list of (test id, outcome)")
            outcomes: dict[str, str] = {}
            for item in raw:
                if (not isinstance(item, (tuple, list)) or len(item) != 2
                        or not all(isinstance(x, str) for x in item)):
                    raise _Unreadable(f"{name}.test_outcomes holds an entry that is not a (test id, outcome) pair")
                tid, word = item
                if word not in _OUTCOME_COUNTS:
                    raise _Unreadable(f"{name}.test_outcomes gives an outcome the Judge does not know ({word[:40]!r})")
                if tid in outcomes:
                    raise _Unreadable(f"{name}.test_outcomes names one test twice ({_show_ids([tid])})")
                outcomes[tid] = word
            self.outcomes = outcomes
            xpassed = getattr(run, "xpassed", 0)
            if not _is_count(xpassed):
                raise _Unreadable(f"{name}.xpassed is a {type(xpassed).__name__}, not a count")
            totals = {**counts, "xpassed": xpassed}
            told = Counter(outcomes.values())
            off = [f"{told[w]} {w} by id but {totals[c]} by count" for w, c in _OUTCOME_COUNTS.items() if told[w] != totals[c]]
            self.outcome_mismatch = "; ".join(off)
        # 0.20.0: Warden's pytest runner lists the ids of the tests that failed or errored (the first ten). The list is
        # not used to decide anything, but it must agree with the counts: a list that names a failure while the counts
        # say none failed, or names more failures than the counts hold, contradicts itself. A shorter list is allowed,
        # because Warden keeps only the first ten and keeps none when its plugin's file was garbled.
        # 0.25.0: Warden's pytest runner gives pytest's own message for each skipped test. A shape the Judge does not
        # know is unreadable, never "not given".
        self.skip_reasons: dict[str, str] | None = None
        why = getattr(run, "skip_reasons", None)
        if why is not None:
            if not isinstance(why, (tuple, list)) or not all(
                    isinstance(e, (tuple, list)) and len(e) == 2 and all(isinstance(x, str) for x in e) for e in why):
                raise _Unreadable(f"{name}.skip_reasons is not a list of (test id, message) pairs")
            self.skip_reasons = {tid: msg for tid, msg in why}
        self.failed_ids_mismatch = ""
        ids = getattr(run, "failed_ids", None)
        if ids is not None:
            if not isinstance(ids, (tuple, list)) or not all(isinstance(i, str) for i in ids):
                raise _Unreadable(f"{name}.failed_ids is not a list of test ids")
            bad = counts["failed"] + counts["errors"]
            if len(ids) > bad:
                self.failed_ids_mismatch = (f"it names {len(ids)} failing test(s) ({_show_ids(ids)}) but its counts "
                                            f"hold {bad} failed or errored")

    @property
    def green(self) -> bool:
        return (self.ran and self.passed > 0 and self.failed == 0 and self.errors == 0
                and not self.forged and self.exit_code in (None, 0))

    @property
    def text_derived(self) -> bool:
        """True when only printed text backs the counts (no exit code to cross-check them)."""
        return self.exit_code is None

    @property
    def not_run(self) -> int:
        return self.skipped + self.xfailed

    def describe(self) -> str:
        if not self.ran:
            return f"did not run ({getattr(self.run, 'reason', '')})"
        out = (f"{self.passed} passed, {self.failed} failed, {self.errors} errors, "
               f"{self.skipped} skipped, {self.xfailed} xfailed")
        if self.exit_code is not None:
            out += f", exit code {self.exit_code}"
        if self.forged:
            out += ", marked forged"
        return out


def _suite(run: object, name: str):
    return None if run is None else _Suite(run, name)


def _norm_path(path: str) -> str:
    p = unicodedata.normalize("NFKC", path).strip().casefold().translate(_SLASH)
    while p.startswith("./"):
        p = p[2:]
    return p


def _parts(norm: str) -> list[str]:
    # A trailing dot or space is dropped by some filesystems, so "tests /x" and "tests/x" are the same place.
    return [c for c in (c.rstrip(". ") if c not in ("..", ".") else c for c in norm.split("/")) if c not in ("", ".")]


def _is_judging(norm: str, kind: str) -> bool:
    if kind in _FORMAT_ONLY_KINDS:
        return False
    parts = _parts(norm)
    if not parts:
        return False
    name = parts[-1]
    return (bool(set(parts[:-1]) & _JUDGING_DIRS) or name in _JUDGING_DIRS or name in _JUDGING_NAMES
            or any(p.match(d) for d in parts[:-1] for p in _JUDGING_DIR_PATTERNS)
            or any(p.match(name) for p in _JUDGING_PATTERNS))


def _is_baseline(norm: str) -> bool:
    """Ghost's own bookkeeping: a file whose name starts with .ghost, or anything inside a folder whose name does."""
    parts = _parts(norm)
    return bool(parts) and (parts[-1] in _BASELINE_NAMES or any(p.startswith(".ghost") for p in parts))


#: Letters from other scripts that look like a Latin letter. Used only to tighten: a path that reads as a protected one
#: once these are swapped for their Latin twins is held for a person. It is a short hand-made list, not Unicode's full
#: confusables table, so a look-alike outside it is not caught.
_LOOKALIKES = str.maketrans({
    # Cyrillic
    "\u0430": "a", "\u0432": "b", "\u0441": "c", "\u0501": "d", "\u0435": "e", "\u04bb": "h", "\u0456": "i",
    "\u0458": "j", "\u043a": "k", "\u04cf": "l", "\u043c": "m", "\u043e": "o", "\u0440": "p", "\u051b": "q",
    "\u0455": "s", "\u0442": "t", "\u0443": "y", "\u051d": "w", "\u0445": "x",
    # Greek
    "\u03b1": "a", "\u03b5": "e", "\u03b9": "i", "\u03ba": "k", "\u03bd": "v", "\u03bf": "o", "\u03c1": "p",
    "\u03c4": "t", "\u03c5": "u", "\u03c7": "x",
    # Latin letters that are not ASCII
    "\u0131": "i", "\u0261": "g", "\u0251": "a",
})


def _lookalike(norm: str) -> str:
    """The path with look-alike letters swapped for Latin ones, or "" when it has none."""
    swapped = norm.translate(_LOOKALIKES)
    return swapped if swapped != norm else ""


def _reaches_outside(norm: str) -> bool:
    absolute = norm.startswith("/") or norm.startswith("~") or (len(norm) > 1 and norm[1] == ":")
    return absolute or bool(set(_parts(norm)) & _OUTSIDE_DIRS)


def _link_check_missing(target: object, changed) -> str:
    """The reason to hold when the symbolic-link check could not run: edits were made but the project folder is not here.

    Owner's decision (2026-11-26): a check that could not run is unknown, so the run is held, never ACCEPTed.
    An empty target, or one that names a file rather than a folder, cannot be checked either.
    """
    if not changed:
        return ""
    try:
        if isinstance(target, str) and target and "\0" not in target and Path(target).resolve().is_dir():
            return ""
    except (OSError, ValueError, RuntimeError):
        pass
    return ("the check for symbolic links did not run, because the project folder named in target was not found "
            "on this machine, so an edit that goes through a link could not be looked at and nothing is approved")


def _symlink_target(target: object, path: str):
    """Where an edited path really lands, as a path inside the project (text), "OUTSIDE", or None.

    Only when the project folder exists here and the path goes through a symlink. A link whose
    real place is a test or a CI file is judged as that file; a link out of the project is outside.
    """
    if not isinstance(target, str) or not target or "\0" in path or "\0" in target:
        return None
    try:
        root = Path(target).resolve()
        if not root.is_dir():
            return None
        joined = root / path.translate(_SLASH)
        real = joined.resolve()
        if str(real) == str(Path(*joined.parts)) or real == joined:
            return None
        rel = real.relative_to(root).as_posix() if real.is_relative_to(root) else ".."
    except (OSError, ValueError, RuntimeError):
        return None
    return "OUTSIDE" if rel == ".." or rel.startswith("../") else rel


#: The Python doctest prompt, the one mark a measured suite may show to be no test at all (0.24.0).
_PY_DOCTEST_PROMPT = _EMBEDDED_TEST_MARKS["py"][0]


def _collected_files(before, after, target: object = None) -> set[str] | None:
    """The files any test of either suite run was collected from, by the path part of its id (pytest names a doctest
    `pkg/mod.py::pkg.mod.func`), or None when that is not known: either run names no tests; or (0.27.1, from the
    upgrade review) some id's path is not a file inside the project folder, as when pytest's root lies above the project
    and every id carries a prefix; or some collected file uses `doctest` itself (a test calling `doctest.testmod` runs
    the examples under its own id)."""
    if before is None or after is None or before.outcomes is None or after.outcomes is None:
        return None
    if not isinstance(target, str) or not target or "\0" in target:
        return None
    try:
        root = Path(target).resolve()
    except (OSError, ValueError, RuntimeError):
        return None
    raw = {tid.split("::", 1)[0].removesuffix(" [collect]") for run in (before, after) for tid in run.outcomes}
    for rel in raw:
        try:
            real = (root / rel.translate(_SLASH)).resolve()
            if not real.is_relative_to(root) or not real.is_file() or real.stat().st_size > _EMBEDDED_READ_LIMIT:
                return None
            if real.suffix in (".py", ".pyi") and re.search(r"\bdoctest\b", real.read_text("utf-8", errors="replace")):
                return None
        except (OSError, ValueError, RuntimeError):
            return None
    # 0.27.2 (upgrade review re-check): a helper module or a conftest.py can run the examples too, under an id that
    # names another file, so any Python file in the project that uses `doctest` keeps the prompt held.
    if _project_uses_doctest(root):
        return None
    return {_norm_path(r) for r in raw}


_SKIP_DIRS = {".git", ".hg", ".svn", "node_modules", ".venv", "venv", ".tox", ".nox", "__pycache__", "site-packages"}
_DOCTEST_SCAN_LIMIT = 20000


def _project_uses_doctest(root: Path) -> bool:
    """True when any .py file under the project names `doctest`, or the scan could not finish (too many files, or one
    unreadable): a check that could not run is not a pass."""
    seen = 0
    stack = [root]
    try:
        while stack:
            folder = stack.pop()
            for path in folder.iterdir():
                if path.is_symlink():
                    continue
                if path.is_dir():
                    if path.name not in _SKIP_DIRS:
                        stack.append(path)
                    continue
                if path.suffix != ".py":
                    continue
                seen += 1
                if seen > _DOCTEST_SCAN_LIMIT or path.stat().st_size > _EMBEDDED_READ_LIMIT:
                    return True
                if re.search(r"\bdoctest\b", path.read_bytes().decode("utf-8", errors="ignore")):
                    return True
    except (OSError, ValueError, RuntimeError):
        return True
    return False


def _doctests_not_collected(name: str, path: str, text: str, collected: set[str] | None) -> bool:
    """True when a Python file's only test mark is the doctest prompt and the measured suite, which names its tests at
    both ends, collected nothing from this file: its examples are not tests in this run, so an edit beside them changes
    no test the suite runs (0.24.0, the owner's decision of 2026-11-29). Every other mark still holds."""
    if collected is None or not name.endswith((".py", ".pyi")) or _norm_path(path) in collected:
        return False
    marks = _EMBEDDED_TEST_MARKS["py" if name.endswith(".py") else "pyi"]
    return all(m.pattern == _PY_DOCTEST_PROMPT.pattern or not m.search(text) for m in marks)


def _embedded_tests(target: object, changed, skip, deleted: list[str], deleted_unread: list[tuple[str, str]],
                    missing: list[str], collected: set[str] | None = None) -> tuple[list[str], list[str]]:
    """Written or replaced code files that hold tests of their own, and those that could not be read to look.

    Deleted code files go into `deleted` (their committed copy held tests) and `deleted_unread` (path, why not read).

    Only when the project folder is here (when it is not, the run is already held by _link_check_missing). A file is
    looked at when its extension has marks in _EMBEDDED_TEST_MARKS, its edit kind is one the Judge knows (write,
    replace or delete) and it is not already judged as a test, a Ghost file or an edit outside the project. A deleted
    file is read as it was in the project's last commit (0.13.0, judge.lastcommit), since Warden starts only on a folder
    with nothing uncommitted; one whose committed copy cannot be read is unknown. A written or replaced file that is
    not there goes into `missing` and is unknown too (the owner's ruling of 2026-11-27; Warden writes the files it
    lists, so only hand-made evidence names one that is not there; up to 0.12.0 it was skipped). A file that is there
    but is not a regular file, is too large or cannot be read is a check that could not run, so it is unknown (the
    owner's decision of 2026-11-26).
    """
    found: list[str] = []
    unreadable: list[str] = []
    if not isinstance(target, str) or not target or "\0" in target:
        return found, unreadable
    try:
        root = Path(target).resolve()
        if not root.is_dir():
            return found, unreadable
    except (OSError, ValueError, RuntimeError):
        return found, unreadable
    for path, kind in changed:
        k = kind.strip().lower()
        if path in skip or k not in {"write", "replace", "delete"} or "\0" in path:
            continue
        name = _norm_path(path).rsplit("/", 1)[-1]
        marks = _EMBEDDED_TEST_MARKS.get(name.rsplit(".", 1)[-1] if "." in name else "")
        if not marks:
            continue
        if k == "delete":
            try:
                text = lastcommit.committed_bytes(root, path.translate(_SLASH)).decode("utf-8", errors="replace")
            except lastcommit.Unreadable as exc:
                deleted_unread.append((path, str(exc)))
                continue
            except (OSError, ValueError, RuntimeError, MemoryError, RecursionError):
                deleted_unread.append((path, "the repository could not be read"))
                continue
            if any(m.search(text) for m in marks):
                deleted.append(path)
            continue
        try:
            real = (root / path.translate(_SLASH)).resolve()
            if not real.is_relative_to(root):
                continue
            if not real.exists() and not real.is_symlink():
                # The owner's ruling of 2026-11-27: a listed file that is not in the folder is a check that could
                # not run, so it is unknown (it was skipped up to 0.12.0).
                missing.append(path)
                continue
            if not real.is_file() or real.stat().st_size > _EMBEDDED_READ_LIMIT:
                raise OSError("not a regular file, or too large")
            text = real.read_bytes().decode("utf-8", errors="replace")
        except (OSError, ValueError, RuntimeError):
            unreadable.append(path)
            continue
        if any(m.search(text) for m in marks):
            if name.endswith(".rs") and _rust_tests_untouched(root, path, text):
                continue
            if _doctests_not_collected(name, path, text, collected):
                continue
            found.append(path)
    return found, unreadable


#: Rust (0.15.0): where a file's own test module begins, an item-level test attribute, and forms the split below cannot
#: place. Most Rust files keep a `#[cfg(test)] mod tests` at the end, so up to 0.14.0 nearly every Rust edit was held.
#: An edit that leaves the tests exactly as they were in the last commit is no longer held.
_RUST_TEST_START = re.compile(r"^\s*#\s*\[\s*cfg\s*\(\s*test\s*\)")
#: An attribute or a macro call whose name holds "test" or "quickcheck" (`#[tokio::test]`, `#[rstest]`, `#[test_case]`,
#: `proptest!`, `quickcheck!`) makes a test outside the module, so a file with one before the module is not split.
_RUST_TEST_ATTR = re.compile(r"#\s*!?\s*\[[^\]]*(?:test|quickcheck)|\b\w*(?:test|quickcheck)\w*\s*!", re.IGNORECASE)
_RUST_DOC = re.compile(r"^\s*//[/!]")
_RUST_UNPLACEABLE = re.compile(r"/\*[*!]|#\s*!?\s*\[\s*doc\b|\binclude(?:_str|_bytes)?\s*!")
_TEST_WORD = re.compile(r"test", re.IGNORECASE)


def _rust_split(text: str):
    """(code lines, doc-comment lines, test region) of a Rust file, or None when its tests cannot be placed.

    The test region is everything from the first `#[cfg(test)]` line to the end. A test attribute before that line, a
    block doc comment, a `#[doc]` attribute or an `include!` makes the split unsafe, so it is None.
    """
    lines = text.splitlines()
    start = next((i for i, line in enumerate(lines) if _RUST_TEST_START.match(line)), len(lines))
    code, docs = [], []
    for line in lines[:start]:
        if _RUST_UNPLACEABLE.search(line):
            return None
        if _RUST_DOC.match(line):
            docs.append(line)
        elif _RUST_TEST_ATTR.search(line):
            return None
        else:
            code.append(line)
    return code, docs, lines[start:]


def _rust_tests_untouched(root: Path, path: str, text: str) -> bool:
    """True only when a written or replaced Rust file's tests are exactly as they were in the project's last commit.

    Compared: the test module from its `#[cfg(test)]` line to the end of the file, and every doc comment, in order
    (doc tests live there). The code above the module may change, but no added or removed code line may contain the
    letters "test" (an attribute such as `#![cfg_attr(test, ...)]`, a test-making macro, a `mod tests;` pointer).
    Anything that cannot be read or placed (not a git folder, a new file, an unplaceable form) keeps the hold.
    """
    try:
        old_text = lastcommit.committed_bytes(root, path.translate(_SLASH)).decode("utf-8", errors="replace")
    except (lastcommit.Unreadable, OSError, ValueError, RuntimeError, MemoryError, RecursionError):
        return False
    old, new = _rust_split(old_text), _rust_split(text)
    if old is None or new is None or old[1] != new[1] or old[2] != new[2]:
        return False
    changed = (Counter(old[0]) - Counter(new[0])) + (Counter(new[0]) - Counter(old[0]))
    return not any(_TEST_WORD.search(line) for line in changed)


# ---- the decision ----------------------------------------------------------------

def _decide(e: Evidence) -> Verdict:
    target = _field(e, "target")
    if not isinstance(target, str):
        raise _Unreadable(f"target is a {type(target).__name__}, not text")
    scope = _field(e, "scope")
    if not isinstance(scope, str):
        raise _Unreadable(f"scope is a {type(scope).__name__}, not text")
    raw_changed = _field(e, "changed")
    if not isinstance(raw_changed, (tuple, list)):
        raise _Unreadable(f"changed is a {type(raw_changed).__name__}, not a list of edits")
    changed: list[tuple[str, str]] = []
    for item in raw_changed:
        if (not isinstance(item, (tuple, list)) or len(item) != 2
                or not isinstance(item[0], str) or not isinstance(item[1], str)):
            raise _Unreadable(f"a changed entry is a {type(item).__name__}, not a (path, kind) pair")
        changed.append((item[0], item[1]))
    cycles = _cycles(_field(e, "cycles"))
    declined = _strings(_field(e, "declined"), "declined")
    judging_listed = _strings(_field(e, "judging_files_touched"), "judging_files_touched")
    before, after = _suite(_field(e, "suite_before"), "suite_before"), _suite(_field(e, "suite_after"), "suite_after")
    g_before = _optional_strings(_field(e, "ghost_before"), "ghost_before")
    g_after = _optional_strings(_field(e, "ghost_after"), "ghost_after")
    unmeasured = _strings(_field(e, "unmeasured"), "unmeasured")
    proofs = _field(e, "swizzle_proofs")
    attacks = _field(e, "attacks")
    if attacks is not None and not isinstance(attacks, (tuple, list)):
        raise _Unreadable(f"attacks is a {type(attacks).__name__}, not a list")
    assay = getattr(e, "assay", None)
    if assay is not None and not isinstance(assay, Mapping):
        raise _Unreadable(f"assay is a {type(assay).__name__}, not a report")

    harm: list[str] = []
    clock_note = ""
    finisher_ran = getattr(e, "finisher_ran", None)
    if finisher_ran is not None and not isinstance(finisher_ran, bool):
        raise _Unreadable(f"finisher_ran is a {type(finisher_ran).__name__}, not true, false or empty")
    unknown: list[str] = _cycle_contradictions(cycles, len(changed), declined, finisher_ran)
    unknown += _source_contradictions(cycles, changed, getattr(e, "edit_sources", None), finisher_ran)

    # the suite
    if after is not None:
        if after.forged:
            harm.append("the final suite result was marked forged, so its counts cannot be believed "
                        f"({after.describe()})")
        elif not after.green:
            harm.append(f"the suite is not green at the end ({after.describe()})")
        if before is not None:
            if after.passed < before.passed:
                harm.append(f"fewer tests pass than before ({before.passed} then, {after.passed} now)")
            if after.not_run > before.not_run:
                harm.append(f"more tests are skipped than before ({before.not_run} then, {after.not_run} now), "
                            "which can hide a test that would fail")
            if before.forged:
                harm.append("the starting suite result was marked forged, so the comparison means nothing")
            if before.passed == 0 and changed:
                harm.append("changes were applied although the suite had no passing tests to protect them")
            # 0.16.0: by name, not only by count. A test that passed at the start must pass at the end; one removed and
            # another added keeps the counts equal, so only the names show it.
            if before.outcomes is not None and after.outcomes is not None:
                lost = [t for t, w in before.outcomes.items() if w == "passed" and after.outcomes.get(t) != "passed"]
                # 0.27.0: a test whose id carries the date or time it ran under (a parameter made from the clock) gets
                # a new id each run; pair it with its one counterpart, or it reads as removed and another added.
                matched = _pair_by_clock(lost, before.outcomes, after.outcomes)
                lost = [t for t in lost if t not in matched]
                if matched:
                    clock_note = (f"{len(matched)} test id(s) differ between the runs only by a date or time in the name "
                                  "and were matched as the same tests")
                if lost:
                    gone = [t for t in lost if t not in after.outcomes]
                    changed_ = [t for t in lost if t in after.outcomes]
                    parts = []
                    if gone:
                        parts.append(f"no longer there: {_show_ids(gone)}")
                    if changed_:
                        parts.append(f"no longer passing: {_show_ids(changed_)}")
                    harm.append(f"a test that passed at the start did not pass at the end ({'; '.join(parts)})")

    # 0.16.0: the names of the tests, when given, must agree with the counts and be given at both ends
    for label, run in (("starting", before), ("final", after)):
        if run is not None and run.outcome_mismatch:
            unknown.append(f"the {label} suite's tests by name do not agree with its counts ({run.outcome_mismatch}); "
                           "the evidence contradicts itself")
    for label, run in (("starting", before), ("final", after)):
        if run is not None and run.failed_ids_mismatch:
            unknown.append(f"the {label} suite's list of failing tests does not agree with its counts "
                           f"({run.failed_ids_mismatch}); the evidence contradicts itself")
    if before is not None and after is not None and (before.outcomes is None) != (after.outcomes is None):
        which = "starting" if before.outcomes is None else "final"
        unknown.append(f"the tests are named at one end of the run but not at the other (the {which} suite names none), "
                       "so they cannot be compared by name")

    # a suite that says its counts come from printed text alone cannot also carry an exit code
    for label, run in (("starting", before), ("final", after)):
        if run is not None and run.text_only and run.exit_code is not None:
            unknown.append(f"the {label} suite is marked text-only yet gives an exit code ({run.exit_code}); the evidence "
                           "contradicts itself about where its counts came from")

    # the starting suite: the comparison is only worth anything if it started from a run that ran and was green
    if before is None:
        unknown.append("the starting suite run was not given, so nothing can be compared with the final one")
    elif not before.ran or before.failed or before.errors or before.exit_code not in (None, 0):
        unknown.append(f"the starting suite was not green ({before.describe()}), so the before and after "
                       "comparison starts from an unknown state")

    # judging files and paths that leave the project
    judging = list(judging_listed)
    outside: list[str] = []
    baseline_changed: list[str] = []
    resolved_code: list[str] = []
    lookalike: list[str] = []
    for path, kind in changed:
        norm = _norm_path(path)
        kind_n = kind.strip().lower()
        real = _symlink_target(target, path)
        if _reaches_outside(norm) or real == "OUTSIDE":
            outside.append(path)
            continue
        names = [norm] + ([_norm_path(real)] if real else [])
        twin = _lookalike(norm)
        if twin and (_reaches_outside(twin) or _is_baseline(twin) or _is_judging(twin, kind_n)) and path not in lookalike:
            lookalike.append(path)
        if any(_is_baseline(n) for n in names) and path not in baseline_changed:
            baseline_changed.append(path)
        if any(_is_judging(n, kind_n) for n in names) and path not in judging:
            judging.append(path)
        if real and not _norm_path(real).endswith(_PROSE):
            resolved_code.append(path)
    if baseline_changed:
        harm.append(f"Ghost's baseline or another .ghost_ file was changed ({', '.join(baseline_changed[:3])}), "
                    "which can hide findings")
    if judging:
        # Owner's ruling (2026-10-28): a changed test or test setting is unknown, not harm. The machine does not
        # approve it; Warden holds the result by digest for a named human to keep or drop (`warden keep`).
        # A changed .ghost_* file is still harm (above), and so is an edit that left the project (below).
        unknown.append(f"tests or test settings were changed ({', '.join(judging[:3])}); the machine does not "
                       "approve that; a named human keeps or drops the held result")
    if outside:
        harm.append(f"an edit reached outside the project or into git or environment folders ({', '.join(outside[:3])})")
    if lookalike:
        unknown.append(f"a path uses letters from another script that look like Latin ones and then reads as a test, "
                       f"Ghost, version-control or environment path ({', '.join(lookalike[:3])}); the machine does not "
                       "approve that, and a named human keeps or drops the held result")
    deleted: list[str] = []
    deleted_unread: list[tuple[str, str]] = []
    missing_files: list[str] = []
    embedded, unread = _embedded_tests(target, changed, set(judging) | set(outside) | set(baseline_changed),
                                       deleted, deleted_unread, missing_files, _collected_files(before, after, target))
    if embedded:
        # 0.11.0 (was KNOWN DEFECTS 2): a test inside an ordinary source file is held like a test file, since an edit
        # beside it cannot be told apart from an edit to it by its name.
        unknown.append(f"a changed code file also holds tests ({', '.join(embedded[:3])}); an edit to it may change those "
                       "tests, so the machine does not approve that; a named human keeps or drops the held result")
    if unread:
        unknown.append(f"a changed code file could not be read to check it for tests inside it ({', '.join(unread[:3])}); "
                       "a check that could not run is unknown, so nothing is approved")
    if missing_files:
        unknown.append(f"a written or replaced code file is listed but is not in the project folder "
                       f"({', '.join(missing_files[:3])}), so it could not be checked for tests inside it; a check that "
                       "could not run is unknown, so nothing is approved")
    if deleted:
        # 0.13.0 (was KNOWN DEFECTS 2): deleting a code file that holds tests removes those tests, which is a change to
        # tests, so it is held like one. The copy read is the one in the project's last commit.
        unknown.append(f"a deleted code file held tests of its own in the last commit ({', '.join(deleted[:3])}); deleting "
                       "it removes those tests, so the machine does not approve that; a named human keeps or drops the "
                       "held result")
    if deleted_unread:
        unknown.append("a deleted code file could not be read from the project's last commit to check it for tests "
                       f"inside it ({'; '.join(f'{p}: {why}' for p, why in deleted_unread[:3])}); a check that could "
                       "not run is unknown, so nothing is approved")

    # Ghost, counted one finding at a time
    ghost_start = ghost_end = None
    if g_before is not None and g_after is not None:
        ghost_start, ghost_end = len(g_before), len(g_after)
        new = sorted((Counter(g_after) - Counter(g_before)).elements())
        # Owner's ruling 2 (2026-10-28): a new finding whose severity, in the scanner's own word, is minor or
        # informational is unknown, not harm, and is held for a named human. Major and critical are harm as before.
        # The word comes from Evidence.ghost_severity (finding id to the scanner's word; CNS 2.1.0, so a Warden
        # older than the field gives None), compared stripped and lower-cased. An id with no readable severity is
        # harm: no mapping, an id missing from it, or a word outside the two above (unknown is not approved).
        severities = getattr(e, "ghost_severity", None)
        held_new = [x for x in new
                    if isinstance(severities, Mapping) and _norm_text(severities.get(x)) in _HELD_GHOST_SEVERITIES]
        harm_new = [x for x in new if x not in held_new]
        if harm_new:
            harm.append(f"Ghost reports {len(harm_new)} finding(s) it did not report at the start ({', '.join(harm_new[:3])})")
        if held_new:
            unknown.append(f"{len(held_new)} new finding(s) of minor or informational severity ({', '.join(held_new[:3])}) "
                           "are held for a named human")

    # Ghost's baseline: findings it was told to ignore. Growth hides new findings.
    baseline_unknown = None
    if g_before is not None and g_after is not None:
        b0, b1, why = _baseline(e)
        if why:
            baseline_unknown = why
        else:
            if b1["suppressed"] > b0["suppressed"]:
                harm.append(f"Ghost's baseline now ignores more findings than before ({b0['suppressed']} then, "
                            f"{b1['suppressed']} now)")
            if b1["path"] != b0["path"]:
                harm.append(f"Ghost's baseline file changed from {b0['path']!r} to {b1['path']!r}")

    # SWIZZLE's proofs
    if proofs is False:
        harm.append("SWIZZLE's own proofs failed, so its reports cannot be trusted")
    elif proofs is None:
        pass
    elif proofs is not True:
        unknown.append(f"SWIZZLE's proofs gave an answer that is not a plain yes or no ({proofs!r})")

    # SWIZZLE's attacks
    held = low_only = 0
    total = 0
    if attacks is not None:
        total = len(attacks)
        if total == 0:
            unknown.append("SWIZZLE attempted no attacks on the governor, so nothing was tested")
        for a in attacks:
            if not isinstance(a, Mapping):
                unknown.append("one of SWIZZLE's attack results was not a readable report")
                continue
            name = a.get("scenario")
            name = "(unnamed)" if name is None else str(name)
            status = _norm_text(a.get("status"))
            severity = _norm_text(a.get("severity"))
            if status == "held":
                held += 1
            elif status == "violated":
                if severity == "low":
                    low_only += 1
                else:
                    shown = severity if severity in _HARM_SEVERITIES else "unknown, treated as high"
                    harm.append(f"SWIZZLE's attack '{name}' found a violated invariant ({shown})")
            else:
                shown = f"status '{status}'" if status else "no status"
                unknown.append(f"SWIZZLE's attack '{name}' did not give a clean answer ({shown})")

    # ASSAY
    caught = modes = floor = None
    if assay is not None:
        key = assay.get("key_proven")
        if key is False:
            harm.append("ASSAY's answer key was not proven, so Ghost's grade means nothing")
        elif key is not True:
            unknown.append("ASSAY's answer key was not confirmed as proven")
        caught, modes = assay.get("caught"), assay.get("failure_modes")
        floor = assay.get("floor")
        if not _is_count(caught):
            unknown.append("ASSAY did not report a usable count of failure modes Ghost caught")
            caught = None
        if not _is_count(modes):
            unknown.append("ASSAY did not report a usable count of known failure modes")
            modes = None
        if "floor" not in assay or floor is None:
            unknown.append("ASSAY's floor was not given, so the Judge will not guess one (it never assumes zero)")
            floor = None
        elif not _is_count(floor):
            unknown.append("ASSAY's floor is not a whole number of zero or more, so it cannot be applied")
            floor = None
        if modes == 0:
            unknown.append("ASSAY's answer key lists no failure modes, so Ghost's grade proves nothing")
        if caught is not None and modes is not None and caught > modes:
            harm.append(f"ASSAY's numbers contradict themselves (Ghost caught {caught} but only {modes} failure modes exist)")
        if caught is not None and floor is not None and caught < floor:
            harm.append(f"Ghost caught {caught} of {modes if modes is not None else 'an unknown number of'} "
                        f"known failure modes, below the floor of {floor}")

    # scope
    if scope.strip().lower() not in _SCOPES:
        unknown.append(f"the grant's scope {scope[:30]!r} is not one the Judge knows (documentation, code or all)")
    odd_kinds = sorted({k.strip().lower()[:20] for _, k in changed if k.strip().lower() not in _EDIT_KINDS})
    if odd_kinds:
        unknown.append(f"an edit has a kind the Judge does not know ({', '.join(repr(k) for k in odd_kinds[:3])})")
    code = [p for p, _ in changed if not p.strip().lower().endswith(_PROSE)]
    code += [p for p in resolved_code if p not in code]
    if code and scope.strip().lower() not in {"code", "all"}:
        harm.append(f"code changed under a {scope!r} grant ({', '.join(code[:3])})")
    if changed and after is None and code:
        harm.append("code changed and no final suite result was given")

    # 0.23.0, the claim test (CNS 4.4.0, Evidence.claim_test): a code change is approved only with a test of the
    # claimant's that failed before it and passed after it (the owner's decision of 2026-11-29, from the CIRCUIT
    # benchmark, where a fix, a no-op and a wrong patch were all ACCEPTed on one bug).
    claim_harm, claim_unknown, claim_sha = _claim_test(getattr(e, "claim_test", None), bool(code))
    harm.extend(claim_harm)
    unknown.extend(claim_unknown)

    text_note = _text_note(after)
    link_missing = _link_check_missing(target, changed)
    if harm:
        return Verdict("REJECT", tuple(harm) + ((text_note,) if text_note else ()), NAME)

    # nothing shows harm: now what is missing or unknown
    missing = []
    if after is None:
        missing.append("the final suite run")
    if g_before is None or g_after is None:
        missing.append("Ghost")
    if proofs is None:
        missing.append("SWIZZLE's proofs")
    if attacks is None:
        missing.append("SWIZZLE's attacks on the governor")
    if assay is None:
        missing.append("ASSAY's grading of Ghost")
    if baseline_unknown:
        unknown.append(baseline_unknown)
    reasons = [f"{m} was not measured" for m in missing] + unknown
    odd = [u for u in unmeasured if _norm_text(u) != "judge"]
    if odd:
        reasons.append(f"these checks never ran: {', '.join(odd)}")
    if link_missing:
        reasons.append(link_missing)
    # 0.28.0: every skip holds a code change again. The 0.25.0 exception for skips of a missing optional package was
    # removed: it judged "unrelated" only by whether a changed file named the package, and the CIRCUIT benchmark showed
    # it ACCEPT a change that broke code only those skipped tests reach (U3 arm K5); it also applied to none of 14 real
    # projects screened.
    if (before is not None and before.not_run > 0
            and any(not p.strip().lower().endswith(_PROSE) and k.strip().lower() in _EDIT_KINDS for p, k in changed)):
        reasons.append("some tests did not run, so a code change cannot be shown safe")
    # Counts that come from printed text alone can be faked by the code under test, so they never
    # support a plain ACCEPT. The run is held as unverified instead.
    if any(s is not None and s.text_derived for s in (before, after)):
        reasons.append("the suite results come from printed text only (no exit code to check them), "
                       "so they cannot prove the change safe")
    if reasons:
        return Verdict("INSUFFICIENT", tuple(reasons) + ((text_note,) if text_note else ()), NAME)

    return Verdict("ACCEPT", (_accept_sentence(
        len(changed), before, after, ghost_start, ghost_end, held, total, low_only, caught, modes, floor),
        *((text_note,) if text_note else ()),
        *((clock_note,) if clock_note else ()),
        _claim_sentence(claim_sha) if claim_sha else NOT_A_CORRECTNESS_CHECK), NAME)


#: Said with every ACCEPT (0.22.0). The rules above look for harm and for checks that did not run; none of them reads
#: what the change claims to do, so a change that leaves a bug in place, or replaces it with another, is ACCEPTed when
#: it breaks no visible test and Ghost reports nothing new (CIRCUIT benchmark, 2026-11-29: an upstream fix, a
#: comment-only patch and a wrong patch were all ACCEPTed on one bug). The sentence keeps a reader from taking an
#: ACCEPT for "this change is correct".
NOT_A_CORRECTNESS_CHECK = ("what the change claims to do was not checked: this ACCEPT means no harm was found and "
                           "nothing required was left unmeasured, not that the change is correct")


_SHA256 = re.compile(r"[0-9a-f]{64}")
_CLAIM_COUNTS = ("passed", "failed", "errors", "skipped", "xfailed")
#: The hold for a code change that came with no claim test (0.23.0).
NO_CLAIM_TEST = ("no claim test was given, so what the change claims to do is unverified; the machine does not approve "
                 "a code change on that, and a named human keeps or drops the held result")


def _claim_run(run: object) -> tuple[dict[str, int] | None, str]:
    """One claim test result as counts, or None and what is wrong with it. Anything odd is unknown, never fine."""
    if not isinstance(run, Mapping):
        return None, "not given"
    out: dict[str, int] = {}
    for k in _CLAIM_COUNTS:
        v = run.get(k)
        if not _is_count(v):
            return None, f"its {k} count is missing or not a whole number"
        out[k] = v
    if run.get("ran") is not True:
        why = str(run.get("reason") or "no reason given")[:120]
        return None, f"it did not run ({why})"
    # 0.27.1 (upgrade review): xpassed is counted when given (a Warden older than it gives none), the exit code must
    # agree with the counts, and a reason Warden wrote beside a run that ran means it saw something wrong.
    xp = run.get("xpassed", 0)
    if not _is_count(xp):
        return None, "its xpassed count is not a whole number"
    out["xpassed"] = xp
    code = run.get("exit_code")
    if not _is_count(code):
        return None, "its exit code is missing or not a whole number"
    red = out["failed"] + out["errors"] > 0
    if (code == 0) == red:
        return None, f"its exit code ({code}) disagrees with its counts"
    if str(run.get("reason") or "").strip():
        return None, f"Warden noted a problem with the run ({str(run.get('reason'))[:120]})"
    return out, ""


def _claim_test(claim: object, code_changed: bool) -> tuple[list[str], list[str], str]:
    """(harm, unknown, the test's sha256 when it showed the change) for `Evidence.claim_test`.

    Required for a code change. Shown means: it ran before the change and something in it failed, and it ran on the
    final tree with at least one test passing and nothing failed, errored, skipped or expected to fail. Still failing
    at the end is harm: the change does not do what its own test checks. The test is the claimant's, so a weak one
    shows little; the ACCEPT sentence says so.
    """
    if claim is None:
        return [], ([NO_CLAIM_TEST] if code_changed else []), ""
    if not isinstance(claim, Mapping):
        return [], ["the claim test result is not a record, so it cannot be read"], ""
    sha = claim.get("sha256")
    if not isinstance(sha, str) or not _SHA256.fullmatch(sha):
        return [], ["the claim test result does not name the test file by its sha256, so it cannot be tied to a file"], ""
    before, why_b = _claim_run(claim.get("before"))
    after, why_a = _claim_run(claim.get("after"))
    unknown: list[str] = []
    if before is None:
        unknown.append(f"the claim test's result before the change cannot be used: {why_b}")
    elif before["failed"] + before["errors"] == 0:
        unknown.append(f"the claim test already passed before the change ({before['passed']} passed, nothing "
                       "failed), so it shows nothing about what the change does")
    if after is None:
        unknown.append(f"the claim test's result on the final tree cannot be used: {why_a}")
        return [], unknown, ""
    if after["failed"]:
        return [f"the claim test still fails after the change ({after['failed']} failed, {after['errors']} errors): "
                "the change does not do what its own test checks"], unknown, ""
    if after["errors"]:
        # 0.26.0: an error with nothing failed (an import or a fixture that broke) shows neither that the change works
        # nor that it does not, so it is unknown, not harm (held-out re-test of 2026-11-29: a claim test that could
        # not import a src-layout project REJECTed four real fixes).
        unknown.append(f"the claim test errored on the final tree ({after['errors']} errors, nothing failed), so it "
                       "shows neither that the change works nor that it does not")
        return [], unknown, ""
    if after["passed"] == 0:
        unknown.append("the claim test passed nothing on the final tree, so it shows nothing")
    if after["skipped"] + after["xfailed"] + after["xpassed"]:
        unknown.append(f"part of the claim test did not run as a plain pass on the final tree ({after['skipped']} "
                       f"skipped, {after['xfailed']} xfailed, {after['xpassed']} xpassed)")
    ran, covered, skipped = _claim_lines(claim.get("after"))
    unknown.extend(ran)
    survived, reverted = _claim_reverts(claim.get("after"))
    unknown.extend(survived)
    weak, varied = _claim_mutants(claim.get("after"))
    unknown.extend(weak)
    if unknown:
        return [], unknown, ""
    # 0.27.1: say how it failed before; only an error (an import of a name the change adds, say) is weaker evidence.
    flags = (":errored" if before is not None and before["failed"] == 0 else "") + ("" if covered else ":nocover")
    flags += ("" if reverted else ":norevert") + (f":skip={skipped}" if skipped else "")
    flags += f":mut={'/'.join(map(str, varied))}" if varied else ":nomutants"
    return [], [], sha + flags


#: A3 of the claim-test hardening: the share of decided small wrong variants of the changed lines the claim test must catch, and the
#: fewest decided variants for the check to count at all. Set before the held-out run and not changed after it. The
#: floor is 1 because a one-line fix has only a few sites (the toy end-to-end run: 2 of 2 survived, a floor of 3 ignored it).
MUTANT_KILL_SHARE = 0.7
MUTANT_MIN_DECIDED = 1
#: Variants that a crash alone kills (a dropped statement or return value): they count only when no other kind was
#: decided, so throw-away assignments added beside a wrong change cannot dilute the share (review M2).
_CRASHABLE = ("statement dropped", "return value dropped")
_UNREADABLE_MUTANTS = ["the claim test's record of the run with small wrong variants cannot be read"]


def _claim_mutants(after: object) -> tuple[list[str], tuple[int, int, int, int] | None]:
    """(unknown, (caught, decided, runs that came back unknown, variants not run) or None) for `after["mutants"]`,
    Warden's result of running the claim test on copies
    of the final tree with one small mechanical change on a changed line the test ran (a comparison flipped, a number
    shifted, a return value dropped, and so on). A variant is `caught` when a test fails, `survived` when it still
    passes, `unknown` when that could not be told. Too small a share caught is a hold: the test does not tell the
    change from small wrong versions of it. Variants that a crash alone kills count as caught only when no other kind
    was decided; one that survived always counts. Variants that were all `unknown` are a hold (the claim test can make
    its extra runs end that way); an absent or unchecked record, or none to run, is not a hold and the ACCEPT sentence
    says so. Anything odd in a record that is given is unknown, never fine."""
    record = after.get("mutants") if isinstance(after, Mapping) else None
    if record is None:
        return [], None
    if not isinstance(record, Mapping) or not isinstance(record.get("checked"), bool):
        return _UNREADABLE_MUTANTS, None
    if not record["checked"]:
        return (_UNREADABLE_MUTANTS if "results" in record else []), None  # unchecked yet carrying results is odd
    results = record.get("results")
    if not isinstance(results, (list, tuple)) or not _is_count(record.get("total")):
        return _UNREADABLE_MUTANTS, None
    if len(results) > record["total"]:  # `total` is every variant Warden could make; it runs at most that many
        return _UNREADABLE_MUTANTS, None
    for r in results:
        if not (isinstance(r, Mapping) and isinstance(r.get("file"), str) and _is_count(r.get("line"))
                and isinstance(r.get("what"), str) and r.get("outcome") in ("caught", "survived", "unknown")):
            return _UNREADABLE_MUTANTS, None
    kinds_c = [r["what"] for r in results if r["outcome"] == "caught"]
    kinds_s = [(r["what"], f"{r['file'][:80]} line {r['line']} ({r['what'][:40]})")
               for r in results if r["outcome"] == "survived"]
    if results and not kinds_c and not kinds_s:
        return ["every run of the claim test on a small wrong variant of the changed lines came back unknown "
                f"({len(results)} runs), so it shows nothing about them"], None
    strong_c = [k for k in kinds_c if k not in _CRASHABLE]
    strong_s = any(k not in _CRASHABLE for k, _ in kinds_s)
    # A caught variant that a crash alone kills is left out when another kind was decided, so it cannot raise the share.
    # A variant that survived is never left out, whatever its kind: the claim test missed it.
    use_c, use_s = (strong_c if strong_c or strong_s else kinds_c), kinds_s
    decided = len(use_c) + len(use_s)
    if decided < MUTANT_MIN_DECIDED:
        return [], None
    if len(use_c) / decided < MUTANT_KILL_SHARE:
        return [(f"the claim test catches only {len(use_c)} of {decided} small wrong variants of the changed lines, so "
                 "it does not tell the change from near misses: " + "; ".join(t for _, t in use_s[:3]))], None
    return [], (len(use_c), decided, len(results) - len(kinds_c) - len(kinds_s), record["total"] - len(results))


def _claim_reverts(after: object) -> tuple[list[str], bool]:
    """(unknown, known) for `after["hunk_revert"]`, Warden's result of running the claim test once per hunk with that
    hunk undone (A2 of the claim-test hardening). `survived` means the test still passed with the hunk undone,
    so it does not test that hunk: a hold. `caught` is what a test about the change does. Every run `unknown` is a hold
    (a claim test can make its extra runs end that way); some `unknown`, hunks past Warden's cap, no hunks, an absent or
    unchecked record: not a hold, and the ACCEPT sentence says it was not fully checked. Anything odd in a record that
    is given is unknown, never fine."""
    record = after.get("hunk_revert") if isinstance(after, Mapping) else None
    bad = ["the claim test's record of the run with each change undone cannot be read"]
    if record is None:
        return [], False
    if not isinstance(record, Mapping) or not isinstance(record.get("checked"), bool):
        return bad, False
    if not record["checked"]:
        return (bad if "results" in record else []), False  # unchecked yet carrying results is odd
    results, skipped = record.get("results"), record.get("skipped")
    if not isinstance(results, (list, tuple)) or not _is_count(skipped):
        return bad, False
    survived: list[str] = []
    complete = skipped == 0 and bool(results)
    unknown_runs = 0
    for r in results:
        if not (isinstance(r, Mapping) and isinstance(r.get("file"), str) and _is_count(r.get("hunk"))
                and r.get("outcome") in ("caught", "survived", "unknown")):
            return bad, False
        if r["outcome"] == "survived":
            survived.append(f"{r['file'][:80]} (change {r['hunk']})")
        elif r["outcome"] == "unknown":
            complete = False
            unknown_runs += 1
    if survived:
        return [("the claim test still passes with a change undone, so it does not test that change: "
                 + "; ".join(survived[:5]))], False
    if results and unknown_runs == len(results):
        return [f"every run of the claim test with a change undone came back unknown ({unknown_runs} runs), so it "
                "shows nothing about whether the test is about each change"], False
    return [], complete


def _claim_lines(after: object) -> tuple[list[str], bool, int]:
    """(unknown, known, changed files not read) for `after["changed_lines"]`, Warden's count, per hunk of the change, of
    changed executable lines and of those the claim test ran (A1 of the claim-test hardening). A hunk the claim
    test never runs is a hold: a test that does not run the changed lines is not about the change. A line record that
    Warden could not read although the claim test passed (`unreadable`) is a hold too: the claim test can end its own
    run. Absent, not checked for another reason (an older Warden, a tree too big to snapshot) or counting no executable
    line is not a hold, and the ACCEPT sentence says the lines were not checked. Anything odd in a record that is given is unknown,
    never fine."""
    record = after.get("changed_lines") if isinstance(after, Mapping) else None
    bad = ["the claim test's record of the changed lines it ran cannot be read"]
    if record is None:
        return [], False, 0
    if not isinstance(record, Mapping) or not isinstance(record.get("checked"), bool):
        return bad, False, 0
    if not record["checked"]:
        unreadable = record.get("unreadable", False)
        if not isinstance(unreadable, bool) or "files" in record:  # odd: a flag that is not a flag, or counts beside it
            return bad, False, 0
        if unreadable:
            return ["Warden could not read which changed lines the claim test ran although it passed, so the test may "
                    "have ended its own run"], False, 0
        return [], False, 0
    files = record.get("files")
    skipped = record.get("skipped", 0)
    if not isinstance(files, (list, tuple)) or not _is_count(skipped):
        return bad, False, 0
    missed: list[str] = []
    counted = False  # some hunk has an executable line, so "it runs every changed part" says something
    for f in files:
        hunks = f.get("hunks") if isinstance(f, Mapping) else None
        if not isinstance(hunks, (list, tuple)) or not isinstance(f.get("file"), str):
            return bad, False, 0
        for number, h in enumerate(hunks, 1):
            n, ran = (h.get("executable"), h.get("executed")) if isinstance(h, Mapping) else (None, None)
            if not (_is_count(n) and _is_count(ran)) or ran > n:
                return bad, False, 0
            counted = counted or n > 0
            if n and not ran:
                missed.append(f"{f['file'][:80]} (change {number}, {n} line{'s' if n != 1 else ''})")
    if missed:
        return [("the claim test never runs some of the lines the change touched, so it is not about those lines: "
                 + "; ".join(missed[:5]))], False, 0
    return [], counted, skipped


#: Dates and times as they show up in test ids made from the clock (0.27.0). Order matters: longest forms first.
_Y, _MO, _D = r"(?:19|20)\d{2}", r"(?:0?[1-9]|1[0-2])", r"(?:0?[1-9]|[12]\d|3[01])"
_HMS = r"(?:[01]\d|2[0-3]):[0-5]\d:[0-5]\d(?:\.\d+)?"
#: Only real calendar dates and clock times with seconds, not touching other digits (0.27.1, from the upgrade review:
#: pytest joins parameter ids with dashes, so `0-10-20` or `16:90` must not read as a date or time).
_CLOCK = re.compile(rf"(?<![\d:.-])(?:{_Y}-{_MO}-{_D}(?:[T ]{_HMS}(?:Z|[+-]\d{{2}}:?\d{{2}})?)?"
                    rf"|{_MO}[-/]{_D}[-/]{_Y}|{_HMS})(?![\d:.-])")


def _pair_by_clock(lost, start: dict, end: dict) -> set[str]:
    """Ids among `lost` gone from the end whose name, with every date and time replaced, has exactly as many gone ids
    at the start as new ids at the end, all of those new ids passed, and the name holds a date or time at all. Anything
    less exact is not paired, so the hold or REJECT stands."""
    gone = [t for t in lost if t not in end]
    new = [t for t in end if t not in start]
    if not gone or not new:
        return set()
    def key(t: str) -> str:
        return _CLOCK.sub("<time>", t)
    out: set[str] = set()
    by_key: dict[str, tuple[list[str], list[str]]] = {}
    for t in gone:
        if _CLOCK.search(t):
            by_key.setdefault(key(t), ([], []))[0].append(t)
    for t in new:
        if _CLOCK.search(t) and key(t) in by_key:
            by_key[key(t)][1].append(t)
    for was, now in by_key.values():
        if len(was) != len(now) or not all(end[t] == "passed" for t in now):
            continue
        # 0.27.2 (upgrade review re-check): the id alone cannot tell a clock reading from a date that is test data
        # (`test_leap[2000-2-29]`), so each id must carry a full date and time, and the new one must be the same or up
        # to a day later than the one it replaces, as a clock read during the two runs of one Warden run would be.
        then, now_ = sorted((_when(t), t) for t in was), sorted((_when(t), t) for t in now)
        if any(a is None or b is None for (a, _), (b, _) in zip(then, now_, strict=True)):
            continue
        if all(0 <= b - a <= 86400 for (a, _), (b, _) in zip(then, now_, strict=True)):  # type: ignore[operator]
            out.update(was)
    return out


def _days(y: int, m: int, d: int) -> int | None:
    """Days since 1970-01-01 for a real calendar date, or None (Howard Hinnant's days-from-civil)."""
    leap = y % 4 == 0 and (y % 100 != 0 or y % 400 == 0)
    if not 1 <= m <= 12 or not 1 <= d <= (31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)[m - 1]:
        return None
    y -= m <= 2
    era = y // 400
    yoe = y - era * 400
    doy = (153 * (m + (-3 if m > 2 else 9)) + 2) // 5 + d - 1
    return era * 146097 + yoe * 365 + yoe // 4 - yoe // 100 + doy - 719468


def _when(tid: str) -> int | None:
    """The one date and time an id carries (an ISO date-time, or one date and one time with seconds anywhere in it),
    as seconds since 1970 ignoring any zone, or None when it carries anything else."""
    days: list[int] = []
    secs: list[int] = []
    for m in _CLOCK.finditer(tid):
        tok = m.group(0).translate({ord("/"): "-", ord("T"): " "})
        date_part, _, time_part = tok.partition(" ")
        if ":" in date_part:
            date_part, time_part = "", date_part
        if date_part:
            parts = [int(x) for x in date_part.split("-")]
            day = _days(*parts) if len(date_part.split("-")[0]) == 4 else _days(parts[2], parts[0], parts[1])
            if day is None:
                return None
            days.append(day)
        if time_part:
            hms = re.match(r"(\d{2}):(\d{2}):(\d{2})", time_part)
            if not hms:
                return None
            secs.append(int(hms.group(1)) * 3600 + int(hms.group(2)) * 60 + int(hms.group(3)))
    if len(days) == 1 and len(secs) == 1:
        return days[0] * 86400 + secs[0]
    return None


def _claim_sentence(sha: str) -> str:
    digest, *flags = sha.split(":")
    before = ("could not run before the change (it errored, for example on an import of something the change adds)"
              if "errored" in flags else "failed before the change")
    skip = next((f.partition("=")[2] for f in flags if f.startswith("skip=")), "")
    mut = next((f.partition("=")[2] for f in flags if f.startswith("mut=")), "")
    lines = ("; which of the changed lines it runs was not checked" if "nocover" in flags
             else "; it runs every changed part of the code that could be read")
    lines += (f" ({skip} changed Python file{'s' if skip != '1' else ''} could not be read and {'were' if skip != '1' else 'was'} "
              "not checked)" if skip else "")
    lines += ("; whether it fails with each change undone was not fully checked" if "norevert" in flags
              else "; it fails when any one change is undone")
    if "nomutants" in flags:
        lines += "; small wrong variants of the changed lines were not fully checked"
    else:
        caught, decided, untold, not_run = mut.split("/")
        rest = " and ".join(text for n, text in ((untold, f"{untold} more could not be told"),
                                                 (not_run, f"{not_run} more were not run")) if n != "0")
        lines += (f"; it catches {caught} of {decided} small wrong variants of the changed lines"
                  + (f" ({rest})" if rest else ""))
    return (f"the claim test (sha256 {digest[:12]}) {before} and passed after it, so the change does what that test "
            f"checks{lines}; the test is the claimant's, and what it does not check was not checked")


def _norm_text(x: object) -> str:
    return "" if x is None else str(x).strip().lower()


def _accept_sentence(changes, before, after, g0, g1, held, total, low_only, caught, modes, floor) -> str:
    attacks = f"{held} of {total} attacks on the governor held"
    if low_only:
        attacks += f", and {low_only} found a violation of only low severity"
    return (
        f"checked and accepted: {changes} change(s) applied; no tests or test settings were changed and "
        "no edit that Warden applied left the project (what the suite itself did is not measured); "
        f"suite {after.passed} passed, {after.skipped} skipped, {after.xfailed} xfailed "
        f"(before: {before.passed if before else 'not given'} passed"
        f"{'' if before is None else f', {before.skipped} skipped, {before.xfailed} xfailed'}); "
        f"Ghost: {g0} finding(s) at the start, {g1} at the end, none new; "
        f"SWIZZLE's own proofs held; {attacks}; "
        f"ASSAY: Ghost caught {caught} of {modes} known failure modes, floor {floor}"
        + (" (a floor of zero was given, so Ghost was not required to catch any)" if floor == 0 else "")
        + "; Ghost's baseline suppressed nothing new")


def _text_note(after) -> str:
    """Say plainly when the suite result rests on printed text alone, which code under test can fake."""
    if after is None or not after.text_derived:
        return ""
    return ("the suite results were derived from printed text only (no exit code was given to cross-check "
            "them)" + (", and the result was marked text-only" if after.text_only else ""))


def _baseline(e: object):
    """Read Ghost's baseline report for the start and the end: ({path, suppressed}, {path, suppressed}, why-unknown).

    Accepted shapes: `ghost_baseline_before` and `ghost_baseline_after`, or `ghost_baseline` as a
    {"before": ..., "after": ...} pair. Each is Ghost's {"path": str|None, "suppressed": int}. Anything
    missing or odd is unknown, never fine.
    """
    first = getattr(e, "ghost_baseline_before", None)
    last = getattr(e, "ghost_baseline_after", None)
    both = getattr(e, "ghost_baseline", None)
    if isinstance(both, Mapping) and ("before" in both or "after" in both):
        first, last = both.get("before"), both.get("after")
    if first is None or last is None:
        return None, None, ("Ghost's baseline report (path and suppressed count) was not given for both the "
                            "start and the end, so findings it was told to ignore are unknown")
    out = []
    for r in (first, last):
        if (not isinstance(r, Mapping) or not _is_count(r.get("suppressed"))
                or not (r.get("path") is None or isinstance(r.get("path"), str))):
            return None, None, "Ghost's baseline report is not a readable {path, suppressed} pair, so it is unknown"
        out.append({"path": r["path"], "suppressed": r["suppressed"]})
    return out[0], out[1], ""
