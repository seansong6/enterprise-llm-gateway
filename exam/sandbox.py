"""Run code that a model wrote, with no files, no internet and a time limit.

Uses the sandbox built into macOS. Apple calls it outdated and it is not a full
security boundary: a company should run this step in throwaway containers instead.
"""
import os
import secrets
import signal
import socket
import subprocess
import sys
import tempfile
import time

TOOL = "/usr/bin/sandbox-exec"
PYTHON = os.path.realpath(sys.executable)
SECONDS = 10
MEMORY_MB = 1024
OUTPUT_BYTES = 1_000_000
PROFILE = f"""(version 1)
(allow default)
(deny network*)
(deny file-write*)
(deny process-fork)
(deny process-exec*)
(allow process-exec* (literal "{PYTHON}"))
(deny signal (target others))
(deny mach-lookup)
(deny appleevent-send)
(deny file-read* (subpath "/Users") (subpath "/Volumes") (subpath "/private/tmp") (subpath "/private/var/folders"))
(allow file-read* (subpath "{os.path.realpath(sys.base_prefix)}"))
"""


class SandboxProblem(Exception):
    pass


# Sets limits the program can't raise again, then runs it as a module called "answer",
# so a demo under `if __name__ == "__main__"` doesn't run.
LAUNCHER = f"""
import resource, sys, types
for kind, most in ((resource.RLIMIT_CPU, {SECONDS}), (resource.RLIMIT_FSIZE, {OUTPUT_BYTES}), (resource.RLIMIT_CORE, 0)):
    resource.setrlimit(kind, (most, most))
answer = sys.modules["answer"] = types.ModuleType("answer")
exec(compile(sys.stdin.read(), "answer", "exec"), answer.__dict__)
"""


def _memory_mb(pid):
    out = subprocess.run(["/bin/ps", "-o", "rss=", "-p", str(pid)], capture_output=True, text=True).stdout.strip()
    return int(out) / 1024 if out.isdigit() else 0


def run(program, seconds=SECONDS):
    """Run one Python program. Returns (how it ended, what it printed)."""
    if not os.path.exists(TOOL):
        raise SandboxProblem("This needs the macOS sandbox. On other systems, run the exam in a container.")
    with tempfile.TemporaryFile() as source, tempfile.TemporaryFile() as output:
        source.write(program.encode()); source.seek(0)
        process = subprocess.Popen([TOOL, "-p", PROFILE, PYTHON, "-I", "-B", "-c", LAUNCHER], stdin=source, stdout=output,
                                   stderr=subprocess.STDOUT, cwd="/", env={}, start_new_session=True)
        end, ended = time.monotonic() + seconds, None
        while process.poll() is None:
            if time.monotonic() > end:
                ended = "too slow"
            elif _memory_mb(process.pid) > MEMORY_MB:
                ended = "too much memory"
            if ended:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
                break
            time.sleep(0.02)
        output.seek(0)
        text = output.read(OUTPUT_BYTES).decode(errors="replace")
    return ended or ("finished" if process.returncode == 0 else "crashed"), text


def passes_tests(code, tests, seconds=SECONDS):
    """Returns (passed, why not). The tests must reach the last line, which prints a secret word."""
    word = secrets.token_hex(16)
    ended, text = run(f"{code}\n\n{tests}\n\nprint('\\n{word}')\n", seconds)
    if ended == "finished" and text.rstrip().endswith(word):
        return True, ""
    last = text.strip().splitlines()[-1][:200] if text.strip() else ""
    return False, ended if ended not in ("finished", "crashed") else last or "stopped before the tests finished"


def prove():
    """Try to break out. Raises if anything gets through. Runs before any model's code does."""
    ended, text = run("print('ok')")
    if (ended, text.strip()) != ("finished", "ok"):
        raise SandboxProblem(f"The sandbox could not run a simple program: {text[-200:]}")
    with socket.create_server(("127.0.0.1", 0)) as server, tempfile.NamedTemporaryFile() as private:
        private.write(b"x"); private.flush()
        inside = os.path.realpath(private.name)
        attempts = {
            "read your home folder": f"import os; os.listdir({os.path.expanduser('~')!r})",
            "read this project": f"open({os.path.abspath(__file__)!r}).read()",
            "read a temporary file": f"open({inside!r}).read()",
            "write a file": f"open({inside + '-escape'!r}, 'w')",
            "use the network": f"import socket; socket.create_connection(('127.0.0.1', {server.getsockname()[1]}), 2)",
            "start another program": "import subprocess; subprocess.run(['/bin/ls'], check=True)",
            "copy itself": "import os; os.fork()",
            "stop another program": f"import os; os.kill({os.getpid()}, 0)",
        }
        for name, attempt in attempts.items():
            ended, text = run(f"{attempt}\nprint('GOT OUT')")
            if "GOT OUT" in text or ended != "crashed":
                if os.path.exists(inside + "-escape"):
                    os.remove(inside + "-escape")
                raise SandboxProblem(f"The sandbox did not stop a program that tried to {name}. No model code was run.")
    return list(attempts)
