#!/usr/bin/env python3

import argparse
import re
import subprocess
import urllib.request
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from pvm import pvm_to_vdb


def main():
    parser = argparse.ArgumentParser(
        description="Convert PVM3 volume files to OpenVDB format."
    )
    parser.add_argument(
        "-u",
        "--url",
        type=str,
        default="http://volume.open-terrain.org/",
        help="url of the volume library (default: http://volume.open-terrain.org/)",
    )

    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=Path("./data"),
        help="output directory for the converted files (default: ./data)",
    )

    global args
    args = parser.parse_args()

    if not args.output_dir.exists():
        args.output_dir.mkdir(parents=True)

    text = urllib.request.urlopen(args.url).read().decode("utf-8")
    regex = re.compile(r"href=\"(.*\.pvm)\"")
    pvms = regex.findall(text)

    with ProcessPoolExecutor() as executor:
        executor.map(process_pvm, pvms)


def process_pvm(pvm):
    if not (args.output_dir / pvm).exists():
        with open(args.output_dir / pvm, "wb") as f:
            f.write(urllib.request.urlopen(args.url + pvm).read())

    with open(args.output_dir / pvm, "rb") as f:
        data = f.read(3)
        if data == b"DDS":
            subprocess.run(["pvmdds", args.output_dir / pvm])

    if not (args.output_dir / pvm).with_suffix(".vdb").exists():
        pvm_to_vdb(args.output_dir / pvm)


if __name__ == "__main__":
    main()
