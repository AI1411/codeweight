import os
import subprocess as sp
import tempfile
from pathlib import Path

exe = Path(__file__).resolve().with_name("codeweight")


def run(*args, code=0, **opts):
    p = sp.run([exe, *args], capture_output=True, text=True, timeout=10, **opts)
    assert p.returncode == code, (p.returncode, p.stdout, p.stderr)
    return p.stdout + p.stderr


with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    import json

    run(".", code=2)

    def install(path, name, v):
        f = Path(path)
        f.mkdir(parents=True)
        (f / "package.json").write_text(json.dumps(dict(name=name, version=v)))

    a = "node_modules/@scope/a"
    b = a + "/node_modules/b"
    c = "node_modules/b"
    install(a, "@scope/a", "1")
    install(b, "b", "2")
    install(c, "b", "1")
    Path("node_modules/link").symlink_to("/tmp")
    total = sum(f.stat().st_size for f in Path(".").rglob("package.json"))
    assert f"({total} B)" in run(".")
    Path("package-lock.json").write_text(
        json.dumps(
            dict(
                lockfileVersion=3,
                packages={
                    "": {"dependencies": {"b": "^1"}},
                    a: {"dependencies": {"b": "^2"}},
                    b: {"version": "2"},
                    c: {"version": "1"},
                },
            )
        )
    )
    s = run(".")
    assert (
        "Multiple versions: b" in s
        and "via root (^1)" in s
        and "via " + a + " (^2)" in s
    )
    Path(b + "/package.json").write_text("bad")
    assert "Partial" in run(".", code=1)
    install("node_modules/other/node_modules/b", "b", "1")
    Path("node_modules/other/package.json").write_text('{"name":"other","version":"1"}')
    Path(b + "/package.json").write_text('{"name":"b","version":"1"}')
    assert "Multiple versions: b" not in run(".")
    Path("package-lock.json").write_text('{"lockfileVersion":1}')
    assert "unknown" in run(".")
    with tempfile.TemporaryDirectory() as external:
        snap = Path(external) / "prev.json"
        run(".", "--save", "inside", code=2)
        run(".", "--save", snap)
        run(".", "--save", snap, code=2)
        Path(c + "/extra").write_bytes(bytes(9))
        assert "Net +9 B" in run(".", "--compare", snap)
        snap.write_text('{"formatVersion":2}')
        run(".", "--compare", snap, code=2)
        snap.write_text('{"formatVersion":1,"complete":false,"entries":[]}')
        run(".", "--compare", snap, code=2)
    Path("package.json").write_text(
        json.dumps({"dependencies": {"@scope/a": "1", "b": "1", "maybe": "1"}})
    )
    Path("main.ts").write_text("import '@scope/a/sub'; require('b'); require(name)")
    s = run(".", "--unused")
    assert (
        "Uncertain maybe" in s
        and "Uncertain @scope/a" not in s
        and "Uncertain b" not in s
    )
print("CLI checks passed")

with tempfile.TemporaryDirectory() as d:
    os.chdir(d)
    install("node_modules/pkg", "pkg", "1")
    Path("package-lock.json").write_text(
        json.dumps(
            dict(
                lockfileVersion=3,
                packages={
                    "": {"dependencies": {"pkg": "^1"}},
                    "node_modules/pkg": {"version": "1"},
                },
            )
        )
    )
    assert "root -> node_modules/pkg (^1)" in run(".", "--why", "pkg")
    assert "100.0%" in run(".", "--top", "1")
    Path("package.json").write_text('{"dependencies":{"pkg":"1"}}')
    Path("a.js").write_text("require(variable)")
    assert "Dynamic reference a.js 1" in run(".", "--unused", "--explain")
    assert "Try --save" in run(".", "--save", "inside", code=2)
    with tempfile.TemporaryDirectory() as outside:
        f = Path(outside) / "before.json"
        run(".", "--save", f)
        assert "file exists" in run(".", "--save", f, code=2)
        Path("node_modules/pkg/f").write_text("xx")
        assert "changed pkg +2 B" in run(".", "--compare", f, "--sort", "growth")
