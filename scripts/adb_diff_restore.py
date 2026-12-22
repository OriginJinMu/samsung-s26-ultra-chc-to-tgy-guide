#!/usr/bin/env python3
"""
ADB 零重复差量补回脚本：
先对比本地 ADB 备份与手机 /sdcard/ 同名目录，跳过隐藏缓存/回收站文件，
仅将手机上真正缺失的用户文件打成纯英文临时 PAX UTF-8 tar 包推送解压并校验。

用法示例:
    python adb_diff_restore.py --adb D:\\Samsung\\01_Tools\\platform-tools\\adb.exe ^
        --backup D:\\Samsung\\03_ADB_Backup\\backup_files --dry-run
    python adb_diff_restore.py --adb D:\\Samsung\\01_Tools\\platform-tools\\adb.exe ^
        --backup D:\\Samsung\\03_ADB_Backup\\backup_files
"""
import argparse
import os
import subprocess
import sys
import tarfile


def scan_local(local_root: str):
    local_files = {}
    for root, _, files in os.walk(local_root):
        for fn in files:
            full = os.path.join(root, fn)
            rel = os.path.relpath(full, local_root).replace("\\", "/")
            local_files[rel] = os.path.getsize(full)
    return local_files


def scan_remote(adb: str, top_dirs):
    quoted = " ".join('"' + d + '"' for d in top_dirs)
    cmd = f'cd /sdcard && for d in {quoted}; do [ -d "$d" ] && find "$d" -type f -exec stat -c "%s|%n" {{}} +; done'
    p = subprocess.run([adb, "exec-out", "sh", "-c", cmd], capture_output=True)
    remote = {}
    for line in p.stdout.decode("utf-8", errors="replace").splitlines():
        if "|" not in line:
            continue
        sz_s, rel = line.split("|", 1)
        try:
            remote[rel] = int(sz_s)
        except ValueError:
            pass
    return remote


def main():
    parser = argparse.ArgumentParser(description="Zero-duplicate diff restore to Android /sdcard via ADB")
    parser.add_argument("--adb", default=r"D:\Samsung\01_Tools\platform-tools\adb.exe")
    parser.add_argument("--backup", default=r"D:\Samsung\03_ADB_Backup\backup_files")
    parser.add_argument("--temp-tar", default=r"D:\Samsung\03_ADB_Backup\_missing_diff.tar")
    parser.add_argument("--include-hidden", action="store_true", help="Also restore dotfiles/cache dirs (default: skip)")
    parser.add_argument("--dry-run", action="store_true", help="Only report diff without pushing")
    args = parser.parse_args()

    state = subprocess.run([args.adb, "get-state"], capture_output=True).stdout.decode("utf-8", errors="replace").strip()
    if state != "device":
        print(f"ERROR: device not ready (state={state})")
        sys.exit(2)

    local_files = scan_local(args.backup)
    top_dirs = sorted(d for d in os.listdir(args.backup) if os.path.isdir(os.path.join(args.backup, d)))
    remote_files = scan_remote(args.adb, top_dirs)

    missing = []
    skipped_hidden = 0
    for rel, lsz in sorted(local_files.items()):
        if rel in remote_files:
            continue
        if not args.include_hidden and any(seg.startswith(".") for seg in rel.split("/")):
            skipped_hidden += 1
            continue
        missing.append((rel, lsz))

    total_mb = sum(s for _, s in missing) / 1048576
    print(f"LOCAL={len(local_files)} REMOTE={len(remote_files)} MISSING={len(missing)} ({total_mb:.2f} MB) SKIPPED_HIDDEN={skipped_hidden}")
    if not missing or args.dry_run:
        if args.dry_run:
            for rel, sz in missing[:30]:
                print(f"  MISSING: {sz:>10} B  {rel}")
        return

    # 使用纯英文临时 tar + adb push + 远端 tar -xf，规避 Windows CP936 及 toybox tar stdin seek 报错
    remote_tmp = "/sdcard/_missing_diff.tar"
    try:
        with tarfile.open(args.temp_tar, mode="w", format=tarfile.PAX_FORMAT, encoding="utf-8") as tf:
            for rel, _ in missing:
                tf.add(os.path.join(args.backup, rel.replace("/", os.sep)), arcname=rel, recursive=False)
        print(f"Created temp tar: {os.path.getsize(args.temp_tar)/1048576:.2f} MB")

        pr = subprocess.run([args.adb, "push", args.temp_tar, remote_tmp], capture_output=True)
        print(pr.stdout.decode("utf-8", errors="replace").strip())
        if pr.returncode != 0:
            print(pr.stderr.decode("utf-8", errors="replace").strip())
            sys.exit(1)

        ex = subprocess.run([args.adb, "shell", f"tar -xf {remote_tmp} -C /sdcard && rm -f {remote_tmp}"], capture_output=True)
        if ex.returncode != 0:
            print(ex.stderr.decode("utf-8", errors="replace").strip())
            sys.exit(1)
    finally:
        if os.path.exists(args.temp_tar):
            os.remove(args.temp_tar)

    # 校验所有补回文件字节大小完全一致
    after = scan_remote(args.adb, sorted({rel.split("/", 1)[0] for rel, _ in missing}))
    still_missing = [rel for rel, _ in missing if rel not in after]
    size_mismatch = [rel for rel, lsz in missing if rel in after and after[rel] != lsz]
    print(f"VERIFY: still_missing={len(still_missing)} size_mismatch={len(size_mismatch)}")
    if still_missing or size_mismatch:
        sys.exit(1)
    print("RESTORE_COMPLETE_VERIFIED_OK")


if __name__ == "__main__":
    main()
