"""Check effective Docker settings and write a public marker in a temporary directory."""

import errno
import json
import os
from pathlib import Path
import socket
from tempfile import TemporaryDirectory


CGROUP = Path("/sys/fs/cgroup")
OUTPUT = Path("/work/workspace/out")


def check_write(directory):
    try:
        with TemporaryDirectory(dir=directory) as path:
            marker = Path(path) / "marker.txt"
            marker.write_text("day24-public-fixture", encoding="ascii")
            return {"marker_matches": marker.read_text(encoding="ascii") == "day24-public-fixture"}
    except OSError as error:
        return {"errno": error.errno, "name": errno.errorcode[error.errno], "message": error.strerror}


def main():
    status = dict(
        line.split(":\t", 1)
        for line in Path("/proc/self/status").read_text().splitlines()
        if ":\t" in line
    )
    limits = {
        name: (CGROUP / name).read_text().strip()
        for name in ("pids.max", "memory.max", "memory.swap.max", "cpu.max")
    }
    filesystem = {
        "root_readonly": bool(os.statvfs("/").f_flag & os.ST_RDONLY),
        "tmp_write": check_write("/tmp"),
        "output_write": check_write(OUTPUT),
        "output_capacity_bytes": os.statvfs(OUTPUT).f_blocks * os.statvfs(OUTPUT).f_frsize,
    }
    print(json.dumps({
        "filesystems": filesystem,
        "network_interfaces": sorted(name for _, name in socket.if_nameindex()),
        "cgroup_limits": limits,
        "uid": os.getuid(),
        "effective_capabilities": status["CapEff"],
        "no_new_privileges": status["NoNewPrivs"] == "1",
    }, indent=2))


if __name__ == "__main__":
    main()
