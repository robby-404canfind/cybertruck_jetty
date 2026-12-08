"""Prepare a private copy of the course Mars world from a pinned upstream revision."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile
from xml.etree import ElementTree as ET

REVISION = "537e3ad5ebef292d6c3cdad5f254c8add72d6435"
REPOSITORY = "https://github.com/mgonzs13/ros2_rover.git"


def prepare(source, output):
    models = source / "rover_gazebo" / "models"
    tree = ET.parse(source / "rover_gazebo" / "worlds" / "mars.world")
    world = tree.find("world")
    world.find("scene/background").text = "0.792157 0.588235 0.258824 1"
    physics = world.find("physics")
    gravity = physics.find("gravity")
    physics.remove(gravity)
    world.insert(0, gravity)
    physics.set("name", "mars_physics")
    needed = set()
    for entry in world.findall("include"):
        name = entry.findtext("uri").removeprefix("model://")
        if name == "sun":
            world.remove(entry)
            continue
        needed.add(name)
        pose = entry.find("pose")
        if pose is not None and len(pose.text.split()) == 3:
            pose.text += " 0 0 0"
    for name in sorted(needed):
        target = output / name
        shutil.copytree(models / name, target)
        manifest = ET.parse(target / "model.config")
        for item in manifest.findall("sdf"):
            model = ET.parse(target / item.text.strip()).getroot()
            item.set("version", model.get("version", "1.6"))
        manifest.write(target / "model.config", encoding="utf-8", xml_declaration=True)
    for original in source.glob("LICENSE*"):
        if original.is_file():
            shutil.copy2(original, output / original.name)
    (output / "UPSTREAM.txt").write_text(f"{REPOSITORY}\n{REVISION}\n")
    tree.write(output / "mars.sdf", encoding="utf-8", xml_declaration=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, help="Existing ros2_rover checkout at the course revision")
    parser.add_argument("--dest", type=Path, default=Path.home()/".local/share/cybertruck_jetty/mars")
    args = parser.parse_args()
    dest = args.dest.expanduser().resolve()
    if dest.exists():
        parser.exit(0 if (dest/"UPSTREAM.txt").is_file() and (dest/"mars.sdf").is_file() and
                    (dest/"UPSTREAM.txt").read_text().splitlines() == [REPOSITORY, REVISION] else 1,
                    f"Directory already exists: {dest}\n")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as temp:
        temp = Path(temp)
        source = args.source
        if source is None:
            source = temp/"upstream"
            subprocess.run(["git","clone","--filter=blob:none","--sparse","--no-checkout",REPOSITORY,str(source)],check=True)
            subprocess.run(["git","-C",str(source),"sparse-checkout","set","rover_gazebo"],check=True)
            subprocess.run(["git","-C",str(source),"checkout","--detach",REVISION],check=True)
        rev = subprocess.check_output(["git","-C",str(source),"rev-parse","HEAD"],text=True).strip()
        if rev != REVISION:
            parser.error(f"Expected upstream revision {REVISION}, found {rev}")
        stage = temp/"world"
        stage.mkdir()
        prepare(source,stage)
        stage.rename(dest)
    print(dest/"mars.sdf")


if __name__ == "__main__":
    main()
