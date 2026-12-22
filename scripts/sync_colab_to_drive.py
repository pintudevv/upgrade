"""Pull/push files between active colab-rust L4 runtime (Jupyter Contents API) and Google Drive."""
import argparse
import json
import os
import pathlib
import sys
import time
import urllib.parse
import urllib.request

sys.path.insert(0, str(pathlib.Path(__file__).parent))
from drive_sync import ShimBridge

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
LOCAL_DATA = pathlib.Path(os.environ.get("UPGRADE_DATA_DIR", str(REPO_ROOT / "data")))


def make_headers(token: str) -> dict:
    return {
        "X-Colab-Client-Agent": "vscode",
        "X-Colab-Runtime-Proxy-Token": token,
    }


def fetch_colab_file(base_url: str, token: str, remote_path: str) -> str | None:
    path_clean = remote_path.lstrip("/")
    if not path_clean.startswith("content/"):
        path_clean = "content/" + path_clean
    url = base_url.rstrip("/") + "/api/contents/" + urllib.parse.quote(path_clean) + "?content=1"
    req = urllib.request.Request(url, headers=make_headers(token))
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data.get("content")
    except Exception as e:
        print(f"fetch_colab_file({remote_path}) err: {e}", flush=True)
        return None


def put_colab_file(base_url: str, token: str, remote_path: str, content: str):
    path_clean = remote_path.lstrip("/")
    if not path_clean.startswith("content/"):
        path_clean = "content/" + path_clean
    # Ensure parent dir exists
    parts = path_clean.split("/")[:-1]
    for i in range(1, len(parts) + 1):
        durl = base_url.rstrip("/") + "/api/contents/" + urllib.parse.quote("/".join(parts[:i]))
        dreq = urllib.request.Request(durl, data=json.dumps({"type": "directory"}).encode("utf-8"), headers={**make_headers(token), "Content-Type": "application/json"}, method="PUT")
        try:
            urllib.request.urlopen(dreq, timeout=15).read()
        except Exception:
            pass
    url = base_url.rstrip("/") + "/api/contents/" + urllib.parse.quote(path_clean)
    payload = json.dumps({"type": "file", "format": "text", "content": content}).encode("utf-8")
    req = urllib.request.Request(url, data=payload, headers={**make_headers(token), "Content-Type": "application/json"}, method="PUT")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.status


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base-url", default="")
    ap.add_argument("--token", default="")
    ap.add_argument("--push-cf", action="store_true")
    ap.add_argument("--watch", type=int, default=0, help="Poll and sync every N seconds")
    ap.add_argument("--only-pass8", action="store_true")
    ap.add_argument("--only-cf", action="store_true")
    args = ap.parse_args()

    base_url = args.base_url
    token = args.token
    bridge = ShimBridge()
    try:
        if not base_url or not token:
            srvs = bridge.rpc("listServers", {}).get("servers", [])
            if not srvs:
                print("No active Colab servers")
                return
            ci = srvs[-1]["connectionInformation"]
            base_url = ci["baseUrl"]
            token = ci.get("token", "")

        if args.push_cf:
            for fn in ("pilot50_manifest.json", "pilot50_pool.jsonl", "pilot50_samples.jsonl"):
                lp = LOCAL_DATA / "codeforces_pilot" / fn
                if lp.exists():
                    st = put_colab_file(base_url, token, f"codeforces_pilot/{fn}", lp.read_text(encoding="utf-8"))
                    print(f"Pushed {fn} -> Colab ({st})", flush=True)
            return

        targets = [
            ("codeforces_pilot/pilot50_manifest.json", LOCAL_DATA / "codeforces_pilot" / "pilot50_manifest.json", "upgrade/data/codeforces_pilot/pilot50_manifest.json"),
            ("codeforces_pilot/pilot50_pool.jsonl", LOCAL_DATA / "codeforces_pilot" / "pilot50_pool.jsonl", "upgrade/data/codeforces_pilot/pilot50_pool.jsonl"),
            ("codeforces_pilot/pilot50_samples.jsonl", LOCAL_DATA / "codeforces_pilot" / "pilot50_samples.jsonl", "upgrade/data/codeforces_pilot/pilot50_samples.jsonl"),
            ("step5_v1/repair_pairs.jsonl", LOCAL_DATA / "step5_v1" / "repair_pairs.jsonl", "upgrade/data/step5_v1/repair_pairs.jsonl"),
            ("step5_v1/repair_attempts.jsonl", LOCAL_DATA / "step5_v1" / "repair_attempts.jsonl", "upgrade/data/step5_v1/repair_attempts.jsonl"),
            ("step5_v1/sft_train.jsonl", LOCAL_DATA / "step5_v1" / "sft_train.jsonl", "upgrade/data/step5_v1/sft_train.jsonl"),
            ("step5_v1/sft_summary.json", LOCAL_DATA / "step5_v1" / "sft_summary.json", "upgrade/data/step5_v1/sft_summary.json"),
            ("step5_v1/eval_humaneval_fair.jsonl", LOCAL_DATA / "step5_v1" / "eval_humaneval_fair.jsonl", "upgrade/eval/step5_v1_humaneval_fair.jsonl"),
            ("step5_v1/eval_rust10_fair.jsonl", LOCAL_DATA / "step5_v1" / "eval_rust10_fair.jsonl", "upgrade/eval/step5_v1_rust10_fair.jsonl"),
            ("step5_v1/eval_summary_fair.json", LOCAL_DATA / "step5_v1" / "eval_summary_fair.json", "upgrade/eval/step5_v1_summary_fair.json"),
            ("pass8_eval/he_pass8_4bit_base.jsonl", LOCAL_DATA / "pass8_eval" / "he_pass8_4bit_base.jsonl", "upgrade/eval/he_pass8_4bit_base.jsonl"),
            ("pass8_eval/he_pass8_4bit_grpo_v1.jsonl", LOCAL_DATA / "pass8_eval" / "he_pass8_4bit_grpo_v1.jsonl", "upgrade/eval/he_pass8_4bit_grpo_v1.jsonl"),
            ("pass8_eval/he_pass8_summary.json", LOCAL_DATA / "pass8_eval" / "he_pass8_summary.json", "upgrade/eval/he_pass8_summary.json"),
        ]
        if args.only_pass8:
            targets = [
                ("pass8_eval/he_pass8_4bit_base.jsonl", LOCAL_DATA / "pass8_eval" / "he_pass8_4bit_base.jsonl", "upgrade/eval/he_pass8_4bit_base.jsonl"),
                ("pass8_eval/he_pass8_4bit_grpo_v1.jsonl", LOCAL_DATA / "pass8_eval" / "he_pass8_4bit_grpo_v1.jsonl", "upgrade/eval/he_pass8_4bit_grpo_v1.jsonl"),
                ("pass8_eval/he_pass8_summary.json", LOCAL_DATA / "pass8_eval" / "he_pass8_summary.json", "upgrade/eval/he_pass8_summary.json"),
            ]
        elif args.only_cf:
            targets = [
                ("cf_expansion/cf_manifest.json", LOCAL_DATA / "codeforces_1000_1300" / "cf_manifest.json", "upgrade/data/codeforces_1000_1300/cf_manifest.json"),
                ("cf_expansion/cf_pool.jsonl", LOCAL_DATA / "codeforces_1000_1300" / "cf_pool.jsonl", "upgrade/data/codeforces_1000_1300/cf_pool.jsonl"),
                ("cf_expansion/cf_samples.jsonl", LOCAL_DATA / "codeforces_1000_1300" / "cf_samples.jsonl", "upgrade/data/codeforces_1000_1300/cf_samples.jsonl"),
                ("cf_expansion/cf_summary.json", LOCAL_DATA / "codeforces_1000_1300" / "cf_summary.json", "upgrade/data/codeforces_1000_1300/cf_summary.json"),
            ]
        while True:
            for remote_p, local_p, drive_p in targets:
                try:
                    content = fetch_colab_file(base_url, token, remote_p)
                    if content is None:
                        continue
                    local_p.parent.mkdir(parents=True, exist_ok=True)
                    if local_p.exists() and local_p.read_text(encoding="utf-8") == content:
                        continue
                    local_p.write_text(content, encoding="utf-8")
                    res = bridge.rpc("driveUpload", {"srcPath": str(local_p.resolve()), "drivePath": drive_p})
                    print(f"Synced {remote_p} -> Drive ({res.get('bytes')} bytes)", flush=True)
                except Exception as e:
                    print(f"Sync warn ({remote_p}): {e}", flush=True)
            if args.watch <= 0:
                break
            time.sleep(args.watch)
            try:
                srvs = bridge.rpc("listServers", {}).get("servers", [])
                if srvs:
                    ci = srvs[-1]["connectionInformation"]
                    base_url = ci["baseUrl"]
                    token = ci.get("token", "")
            except Exception as e:
                print(f"listServers warn: {e}", flush=True)
    finally:
        bridge.close()


if __name__ == "__main__":
    main()
