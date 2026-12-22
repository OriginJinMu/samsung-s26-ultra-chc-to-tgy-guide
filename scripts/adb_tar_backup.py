#!/usr/bin/env python3
"""
ADB UTF-8 tar 流式全量备份脚本（解决 Windows CP936/GBK 下 adb pull 中文路径报错）

用法示例:
    python adb_tar_backup.py --adb D:\\Samsung\\01_Tools\\platform-tools\\adb.exe ^
        --out D:\\Samsung\\03_ADB_Backup\\backup_files ^
        --folders DCIM Pictures Download Documents Movies Music
"""
import argparse
import datetime
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time

ILLEGAL_RE = re.compile(r'[<>:"|?*]')


def log(msg: str, fp=None):
    line = f"[{datetime.datetime.now().strftime('%H:%M:%S')}] {msg}"
    print(line, flush=True)
    if fp:
        fp.write(line + "\n")
        fp.flush()


def to_long_path(path: str) -> str:
    abs_p = os.path.abspath(path)
    if os.name == "nt" and not abs_p.startswith("\\\\?\\"):
        return "\\\\?\\" + abs_p
    return abs_p


def sanitize_rel_path(raw_name: str):
    name = raw_name.replace("\\", "/")
    while name.startswith("./"):
        name = name[2:]
    name = name.lstrip("/")
    if not name or name == ".":
        return None, False
    parts = []
    changed = False
    for seg in name.split("/"):
        if seg in ("", "."):
            continue
        if seg == "..":
            return None, False
        new_seg = ILLEGAL_RE.sub("_", seg)
        stripped = new_seg.rstrip(" .")
        if stripped != new_seg:
            new_seg = stripped if stripped else "_"
        if new_seg != seg:
            changed = True
        parts.append(new_seg)
    if not parts:
        return None, False
    return os.path.join(*parts), changed


def wait_for_device(adb: str, fp=None, timeout_sec: int = 20) -> bool:
    subprocess.run([adb, "start-server"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        r = subprocess.run([adb, "get-state"], capture_output=True, text=True, errors="replace")
        if r.stdout.strip() == "device":
            return True
        time.sleep(2)
    r = subprocess.run([adb, "devices", "-l"], capture_output=True, text=True, errors="replace")
    log(f"ERROR: device not ready.\n{r.stdout}{r.stderr}", fp)
    return False


def get_phone_stats(adb: str, folder: str):
    c_res = subprocess.run(
        [adb, "shell", f"find '/sdcard/{folder}' -type f 2>/dev/null | wc -l"],
        capture_output=True, text=True, errors="replace",
    )
    b_res = subprocess.run(
        [adb, "shell", f"find '/sdcard/{folder}' -type f -exec stat -c %s {{}} + 2>/dev/null | awk '{{s+=$1}} END {{print s+0}}'"],
        capture_output=True, text=True, errors="replace",
    )
    try:
        cnt = int(c_res.stdout.strip().splitlines()[-1])
    except Exception:
        cnt = -1
    try:
        bts = int(b_res.stdout.strip().splitlines()[-1])
    except Exception:
        bts = -1
    return cnt, bts


def stream_folder(adb: str, out_root: str, folder: str, fp=None):
    target_dir = os.path.join(out_root, folder)
    if os.path.exists(target_dir):
        shutil.rmtree(to_long_path(target_dir), ignore_errors=True)
    os.makedirs(to_long_path(out_root), exist_ok=True)

    phone_cnt, phone_bytes = get_phone_stats(adb, folder)
    if phone_cnt == 0:
        log(f"[SKIP] {folder} (0 files on device)", fp)
        return {"folder": folder, "status": "OK", "errors": 0}

    log(f"--- START {folder} (phone: {phone_cnt} files, {phone_bytes/1048576:.2f} MB) ---", fp)
    t0 = time.time()
    proc = subprocess.Popen(
        [adb, "exec-out", "tar", "-cf", "-", "-C", "/sdcard", folder],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )

    extracted_files = 0
    extracted_bytes = 0
    sanitized_paths = []
    errors = []

    try:
        with tarfile.open(fileobj=proc.stdout, mode="r|", encoding="utf-8", errors="surrogateescape") as tf:
            for member in tf:
                rel, changed = sanitize_rel_path(member.name)
                if not rel:
                    continue
                if changed:
                    sanitized_paths.append((member.name, rel))
                dst_long = to_long_path(os.path.join(out_root, rel))
                try:
                    if member.isdir():
                        os.makedirs(dst_long, exist_ok=True)
                    elif member.isfile():
                        os.makedirs(os.path.dirname(dst_long), exist_ok=True)
                        src = tf.extractfile(member)
                        if src is None:
                            errors.append(f"extractfile returned None: {member.name}")
                            continue
                        with src, open(dst_long, "wb") as out_f:
                            shutil.copyfileobj(src, out_f, length=1024 * 1024)
                        try:
                            os.utime(dst_long, (member.mtime, member.mtime))
                        except Exception:
                            pass
                        extracted_files += 1
                        extracted_bytes += member.size
                        if extracted_files % 200 == 0:
                            elapsed = time.time() - t0
                            rate = (extracted_bytes / 1048576) / max(elapsed, 0.1)
                            log(f"  progress {folder}: {extracted_files}/{phone_cnt} files, {extracted_bytes/1048576:.1f} MB ({rate:.1f} MB/s)", fp)
                except Exception as exc:
                    errors.append(f"{member.name}: {exc}")
    except Exception as exc:
        errors.append(f"STREAM ERROR on {folder}: {exc}")

    stderr_out = proc.stderr.read().decode("utf-8", errors="replace").strip() if proc.stderr else ""
    rc = proc.wait()
    elapsed = time.time() - t0
    rate = (extracted_bytes / 1048576) / max(elapsed, 0.1)
    status = "OK" if (rc == 0 and not errors and extracted_files == phone_cnt and extracted_bytes == phone_bytes) else "CHECK"
    log(
        f"[{status}] {folder} | rc={rc} | {elapsed:.1f}s ({rate:.1f} MB/s) | "
        f"phone={phone_cnt} ({phone_bytes} B) | extracted={extracted_files} ({extracted_bytes} B) | "
        f"sanitized={len(sanitized_paths)} | errors={len(errors)}",
        fp,
    )
    if stderr_out:
        log(f"  STDERR({folder}): {stderr_out[:500]}", fp)
    return {"folder": folder, "status": status, "errors": len(errors)}


def main():
    parser = argparse.ArgumentParser(description="UTF-8 tar stream backup from Android /sdcard via ADB")
    parser.add_argument("--adb", default=r"D:\Samsung\01_Tools\platform-tools\adb.exe", help="Path to adb executable")
    parser.add_argument("--out", default=r"D:\Samsung\03_ADB_Backup\backup_files", help="Local backup directory")
    parser.add_argument("--log", default=r"D:\Samsung\03_ADB_Backup\backup_log_tar.txt", help="Log file path")
    parser.add_argument("--folders", nargs="+", default=["DCIM", "Pictures", "Download", "Documents", "Movies", "Music"])
    args = parser.parse_args()

    os.makedirs(os.path.dirname(os.path.abspath(args.log)), exist_ok=True)
    with open(args.log, "w", encoding="utf-8") as fp:
        log("=== ADB TAR STREAM BACKUP STARTED ===", fp)
        if not wait_for_device(args.adb, fp):
            sys.exit(2)
        results = [stream_folder(args.adb, args.out, folder, fp) for folder in args.folders]
        total_err = sum(r["errors"] for r in results)
        log(f"=== FINISHED | total_errors={total_err} ===", fp)
        if total_err > 0:
            sys.exit(1)


if __name__ == "__main__":
    main()
