"""Compiling the C kernels next to their sources, with OpenMP where a compiler for it is available.

On Linux the system compiler `cc` takes -fopenmp.  Apple's clang does not, so on macOS a kernel is first built with
Homebrew's LLVM clang (`brew install llvm`) or with Apple's clang and Homebrew's libomp (`brew install libomp`),
whichever is installed, and otherwise without OpenMP, which runs it on one thread.  The environment variable
CDIST_CC names a compiler to try first, with -fopenmp.

Next to each library a file LIB.build records how it was built.  A library is rebuilt when its source is newer, when
that file is missing, or when the OpenMP compilers found have changed since (installing LLVM or libomp later takes
effect at the next start).  A build is used only if it also loads, so a library linked against an OpenMP runtime that
is missing at run time falls through to the next command.  Builds hold a lock and rename a finished temporary file into
place, so processes that start together compile once and never load a half-written library."""
from __future__ import annotations

import fcntl
import glob
import os
import subprocess
import sys

_PREFIXES = ("/opt/homebrew/opt", "/usr/local/opt")     # Homebrew on Apple silicon and on Intel


def _sdks():
    return [["-isysroot", s] for s in sorted(glob.glob("/Library/Developer/CommandLineTools/SDKs/MacOSX.sdk"))] + [[]]


def toolchains():
    """The OpenMP compilers that attempts() will try, as one string; a change triggers a rebuild."""
    found = []
    if os.environ.get("CDIST_CC"):
        found.append("CDIST_CC=" + os.environ["CDIST_CC"])
    if sys.platform == "darwin":
        for prefix in _PREFIXES:
            for path in (os.path.join(prefix, "llvm", "bin", "clang"), os.path.join(prefix, "libomp", "include", "omp.h")):
                if os.path.exists(path):
                    found.append(path)
    return ";".join(found)


def attempts(src, out, plain=False):
    """Compiler commands in the order they are tried.  On Linux, plain=True adds a build without OpenMP at the end
    (on macOS that build always comes last)."""
    base = ["-O3", "-shared", "-fPIC", src, "-o", out]
    cc = os.environ.get("CDIST_CC")
    tries = []
    if sys.platform == "darwin":
        sdks = _sdks()
        if cc:
            tries += [[cc, *base, "-fopenmp", *s] for s in sdks]
        for prefix in _PREFIXES:
            llvm = os.path.join(prefix, "llvm")
            if os.path.exists(os.path.join(llvm, "bin", "clang")):
                lib = os.path.join(llvm, "lib")
                tries += [[os.path.join(llvm, "bin", "clang"), *base, "-fopenmp", "-L" + lib, "-Wl,-rpath," + lib, *s]
                          for s in sdks]
        for prefix in _PREFIXES:
            omp = os.path.join(prefix, "libomp")
            if os.path.exists(os.path.join(omp, "include", "omp.h")):
                inc, lib = os.path.join(omp, "include"), os.path.join(omp, "lib")
                tries += [["cc", *base, "-Xpreprocessor", "-fopenmp", "-I" + inc, "-L" + lib, "-lomp",
                           "-Wl,-rpath," + lib, *s] for s in sdks]
        tries += [["cc", *base, *s] for s in sdks]
    else:
        if cc:
            tries += [[cc, *base, "-march=native", "-fopenmp"], [cc, *base, "-fopenmp"]]
        tries += [["cc", *base, "-march=native", "-fopenmp"], ["cc", *base, "-fopenmp"]]
        if plain:
            tries.append(["cc", *base])
    return tries


def _fresh(src, out, stamp):
    if not (os.path.exists(out) and os.path.exists(stamp)) or os.path.getmtime(out) < os.path.getmtime(src):
        return False
    with open(stamp) as f:
        return f.readline().rstrip("\n") == "toolchains: " + toolchains()


def build(src, out, plain=False, force=False):
    """Compile src into the shared library out unless it is up to date, and return out."""
    stamp = out + ".build"
    if not force and _fresh(src, out, stamp):
        return out
    with open(out + ".lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if not force and _fresh(src, out, stamp):
            return out
        tmp = "%s.%d.tmp" % (out, os.getpid())
        err = None
        try:
            for cmd in attempts(src, tmp, plain):
                try:
                    r = subprocess.run(cmd, capture_output=True, text=True)
                except FileNotFoundError as exc:
                    err = str(exc)
                    continue
                if r.returncode == 0:
                    # a library that links but cannot load (an OpenMP runtime missing at run time) is not used
                    probe = subprocess.run([sys.executable, "-c", "import ctypes, sys; ctypes.CDLL(sys.argv[1])", tmp],
                                           capture_output=True, text=True)
                    if probe.returncode != 0:
                        err = "built with %s but could not load: %s" % (cmd[0], probe.stderr.strip()[-300:])
                        continue
                    os.replace(tmp, out)
                    with open(stamp, "w") as f:
                        f.write("toolchains: %s\ncommand: %s\n" % (toolchains(), " ".join(cmd).replace(tmp, out)))
                    return out
                err = r.stderr
        finally:
            if os.path.exists(tmp):
                os.remove(tmp)
    raise RuntimeError("could not build %s: %s" % (os.path.basename(src), err))


def has_openmp(out):
    """Whether the library out was built with OpenMP, from its build file (None if there is none)."""
    try:
        with open(out + ".build") as f:
            return "-fopenmp" in f.read()
    except OSError:
        return None
