import argparse
import os
import subprocess
import tempfile
import zipfile
from pathlib import Path


def replace(jar, changes, target):
    with zipfile.ZipFile(jar) as source, zipfile.ZipFile(target, "w") as dest:
        if any(name.upper().endswith((".RSA", ".DSA", ".EC", ".SF")) for name in source.namelist()):
            raise ValueError(f"Refusing to modify signed JAR: {jar.name}")
        for entry in source.infolist():
            data = changes.pop(entry.filename) if entry.filename in changes else source.read(entry)
            dest.writestr(entry, data)
        for name, data in changes.items():
            dest.writestr(name, data, compress_type=zipfile.ZIP_DEFLATED)


def class_string(value):
    return len(value).to_bytes(2, "big") + value


def rebuild(libs, grim, hub, out):
    if grim.name != "grimac-bukkit-2.3.75-5a12216.jar" or hub.name != "DeluxeHub-3.8.6.jar":
        raise ValueError("Expected GrimAC 2.3.75 build 5a12216 and DeluxeHub 3.8.6")
    if any((out / jar.name).resolve() == jar.resolve() for jar in (grim, hub)):
        raise ValueError("Choose an output directory separate from the input JARs")

    hub_class = "net/zithium/deluxehub/DeluxeHubPlugin.class"
    with zipfile.ZipFile(hub) as source:
        data = source.read(hub_class)
    old = class_string(b"org.spigotmc.SpigotConfig")
    if data.count(old) != 1:
        raise ValueError("Expected the original DeluxeHub Spigot check")
    patched = data.replace(old, class_string(b"org.bukkit.Server$Spigot"))

    mapper = "ac/grim/grimac/shaded/incendo/cloud/bukkit/internal/BukkitBrigadierMapper.class"
    with zipfile.ZipFile(grim) as source:
        source.getinfo(mapper)
    libraries = [p for p in libs.rglob("*.jar") if not p.name.startswith("paper-api-")]
    paper, = libs.rglob("paper-api-26.4.1.build.74-alpha.jar")
    cp = os.pathsep.join(map(str, [grim, paper, *libraries]))
    out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as classes:
        src = Path(__file__).with_name("BukkitBrigadierMapper.java")
        subprocess.run(["javac", "-proc:none", "-classpath", cp, "-d", classes, src], check=True)
        changed = {p.relative_to(classes).as_posix(): p.read_bytes() for p in Path(classes).rglob("*.class")}
        if mapper not in changed:
            raise ValueError("Missing compiled Brigadier mapper")
        with tempfile.TemporaryDirectory(dir=out) as staging:
            replace(hub, {hub_class: patched}, Path(staging) / hub.name)
            replace(grim, changed, Path(staging) / grim.name)
            for jar in (hub, grim):
                (Path(staging) / jar.name).replace(out / jar.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Adapt GrimAC and DeluxeHub for Paper 26.4.1")
    parser.add_argument("libs", type=Path, help="Paper server libraries directory")
    parser.add_argument("grim", type=Path, help="Original GrimAC JAR")
    parser.add_argument("hub", type=Path, help="Original DeluxeHub JAR")
    parser.add_argument("out", type=Path, help="Output directory for both patched JARs")
    rebuild(**vars(parser.parse_args()))
