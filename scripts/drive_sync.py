"""Sync files/folders with Google Drive using colab-rust's authenticated OAuth shim."""
import argparse
import json
import os
import pathlib
import subprocess
import sys
import time

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
COLAB_RUST_DIR = pathlib.Path(os.environ.get("COLAB_RUST_DIR", str(REPO_ROOT.parent / "colab-rust")))


class ShimBridge:
    def __init__(self):
        self.proc = subprocess.Popen(
            ["node", "shim/host.js"],
            cwd=str(COLAB_RUST_DIR),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
        )
        time.sleep(2.5)
        self._rid = 0

    def rpc(self, method: str, params: dict) -> dict:
        self._rid += 1
        rid = self._rid
        assert self.proc.stdin and self.proc.stdout
        self.proc.stdin.write(json.dumps({"id": rid, "method": method, "params": params}) + "\n")
        self.proc.stdin.flush()
        while True:
            line = self.proc.stdout.readline()
            if not line:
                raise RuntimeError("shim/host.js closed stdout unexpectedly")
            try:
                v = json.loads(line)
            except Exception:
                continue
            if v.get("id") == rid:
                if "error" in v:
                    raise RuntimeError(v["error"])
                return v.get("result", {})

    def close(self):
        self.proc.terminate()


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    up = sub.add_parser("upload")
    up.add_argument("src", help="Local file path")
    up.add_argument("drive_path", help="Drive path like upgrade/data/rust_pool/pool_v1.jsonl")

    dl = sub.add_parser("download")
    dl.add_argument("file_id", help="Google Drive file ID")
    dl.add_argument("dest", help="Local destination path")

    ls = sub.add_parser("list")
    ls.add_argument("parent_id", nargs="?", default="1fQb4RLJseHXjgezHngKcxnSv2bwFmIB7")

    args = ap.parse_args()
    bridge = ShimBridge()
    try:
        if args.cmd == "upload":
            res = bridge.rpc("driveUpload", {"srcPath": str(pathlib.Path(args.src).resolve()), "drivePath": args.drive_path})
            print(json.dumps(res))
        elif args.cmd == "download":
            res = bridge.rpc("driveDownload", {"fileId": args.file_id, "destPath": str(pathlib.Path(args.dest).resolve())})
            print(json.dumps(res))
        elif args.cmd == "list":
            res = bridge.rpc("driveList", {"parentId": args.parent_id})
            print(json.dumps(res, indent=2))
    finally:
        bridge.close()


if __name__ == "__main__":
    main()
