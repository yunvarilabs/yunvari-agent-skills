#!/usr/bin/env python3
"""Inspect a release APK or AAB without the Android SDK. Reads only; standard library only.

  python inspect_android.py APP.apk|APP.aab [--min-target 35] [--package com.example.app] [--report r.json]

Checks: readable archive, signature present, debuggable flag, package, version, SDK levels, permissions,
64-bit libraries, 16 KB page alignment, AdMob test ids, and which parts make the file big.
A present signature is not proof that it is the right key: compare with apksigner or keytool.
"""
import argparse
import json
import re
import struct
import sys
import zipfile
from collections import defaultdict

RES = {0x0101021B: "versionCode", 0x0101021C: "versionName", 0x0101020C: "minSdkVersion", 0x01010270: "targetSdkVersion",
       0x0101000F: "debuggable", 0x01010003: "name", 0x01010280: "allowBackup", 0x010104EC: "usesCleartextTraffic"}
SENSITIVE = {"READ_SMS", "SEND_SMS", "RECEIVE_SMS", "READ_CALL_LOG", "WRITE_CALL_LOG", "ACCESS_BACKGROUND_LOCATION", "ACCESS_FINE_LOCATION",
             "MANAGE_EXTERNAL_STORAGE", "QUERY_ALL_PACKAGES", "READ_CONTACTS", "RECORD_AUDIO", "CAMERA", "REQUEST_INSTALL_PACKAGES",
             "SYSTEM_ALERT_WINDOW", "USE_EXACT_ALARM", "SCHEDULE_EXACT_ALARM", "READ_MEDIA_IMAGES", "READ_MEDIA_VIDEO", "USE_FULL_SCREEN_INTENT"}


def axml(b):
    """Binary XML of an APK -> [(tag, {attribute: value})]"""
    pos, strings, ids, out = 8, [], [], []
    while pos + 8 <= len(b):
        kind, head, size = struct.unpack_from("<HHI", b, pos)
        if size < 8:
            break
        if kind == 0x0001:                       # string pool
            n, _, flags, start = struct.unpack_from("<IIII", b, pos + 8)
            for off in struct.unpack_from(f"<{n}I", b, pos + head):
                q = pos + start + off
                if flags & 0x100:
                    q += 2 if b[q] & 0x80 else 1
                    ln = b[q]
                    q += 1
                    if ln & 0x80:
                        ln = (ln & 0x7F) << 8 | b[q]
                        q += 1
                    strings.append(b[q:q + ln].decode("utf-8", "replace"))
                else:
                    ln = struct.unpack_from("<H", b, q)[0]
                    q += 2
                    if ln & 0x8000:
                        ln = (ln & 0x7FFF) << 16 | struct.unpack_from("<H", b, q)[0]
                        q += 2
                    strings.append(b[q:q + 2 * ln].decode("utf-16-le", "replace"))
        elif kind == 0x0180:                     # resource ids of attribute names
            ids = struct.unpack_from(f"<{(size - 8) // 4}I", b, pos + 8)
        elif kind == 0x0102:                     # start tag
            name, start, asize, count = struct.unpack_from("<4xIHHH", b, pos + 16)
            at = {}
            for i in range(count):
                _, key, raw, _, _, vt, val = struct.unpack_from("<IIIHBBI", b, pos + 16 + start + i * asize)
                k = RES.get(ids[key]) if key < len(ids) else None
                at[k or strings[key]] = strings[raw] if raw != 0xFFFFFFFF else bool(val) if vt == 0x12 else strings[val] if vt == 3 else val
            out.append((strings[name], at))
        pos += size
    return out


def proto(b):
    """Protobuf message -> {field: [values]}"""
    def var(i):
        r = s = 0
        while True:
            r |= (b[i] & 0x7F) << s
            s += 7
            i += 1
            if not b[i - 1] & 0x80:
                return r, i
    i, out = 0, defaultdict(list)
    while i < len(b):
        k, i = var(i)
        if k & 7 == 0:
            v, i = var(i)
        elif k & 7 == 2:
            n, i = var(i)
            v, i = b[i:i + n], i + n
        else:
            n = {1: 8, 5: 4}[k & 7]
            v, i = b[i:i + n], i + n
        out[k >> 3].append(v)
    return out


def pxml(b, out):
    """Protobuf XML of an AAB (aapt.pb.XmlNode) -> the same list as axml()"""
    for e in proto(b).get(1, []):
        e = proto(e)
        at = {}
        for a in e.get(4, []):
            a = proto(a)
            at[RES.get(a.get(5, [0])[0]) or a[2][0].decode()] = a.get(3, [b""])[0].decode("utf-8", "replace")
        out.append((e[3][0].decode(), at))
        for c in e.get(5, []):
            pxml(c, out)
    return out


def elf_alignment(b):
    """(is 64-bit, smallest alignment of the loadable segments)"""
    if b[:4] != b"\x7fELF":
        return False, None
    if b[4] != 2:
        return False, None
    off, size, n = struct.unpack_from("<Q", b, 32)[0], *struct.unpack_from("<HH", b, 54)
    al = [struct.unpack_from("<Q", b, off + i * size + 48)[0] for i in range(n) if struct.unpack_from("<I", b, off + i * size)[0] == 1]
    return True, min(al) if al else None


def group(n):
    p = n.split("/")
    if n.startswith("BUNDLE-METADATA"):
        return "bundle metadata (not downloaded by users)"
    if ".so" in n:
        return "native libraries " + (re.search(r"lib/([^/]+)/", n) or [0, "?"])[1]
    if n.endswith(".dex"):
        return "code (dex)"
    if "flutter_assets" in p:
        return "Flutter assets"
    if n.endswith("resources.arsc") or n.endswith("resources.pb") or "res" in p[:2]:
        return "resources"
    return "assets" if "assets" in p[:2] else "other"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("file")
    p.add_argument("--min-target", type=int, help="target API level Google Play asks for today")
    p.add_argument("--package", help="the application id you expect")
    p.add_argument("--report")
    o = p.parse_args()
    R = []

    def add(item, status, detail):
        R.append({"item": item, "status": status, "detail": str(detail)})
    try:
        z = zipfile.ZipFile(o.file)
        broken = z.testzip()
    except (OSError, zipfile.BadZipFile) as e:
        sys.exit(f"FAIL: not a readable APK or AAB: {e}")
    names = z.namelist()
    aab = "BundleConfig.pb" in names
    main_xml = "base/manifest/AndroidManifest.xml" if aab else "AndroidManifest.xml"
    if main_xml not in names:
        sys.exit("FAIL: no AndroidManifest.xml: this is not an APK or AAB")
    add("Archive", "FAIL" if broken else "PASS", f"damaged: {broken}" if broken else f"{'AAB' if aab else 'APK'}, {len(names)} files")
    raw = z.read(main_xml)
    tags = pxml(raw, []) if aab else axml(raw)
    man = next(a for t, a in tags if t == "manifest")
    app = next((a for t, a in tags if t == "application"), {})
    sdk = next((a for t, a in tags if t == "uses-sdk"), {})

    def yes(v):
        return str(v).lower() in ("true", "1")
    pk = man.get("package")
    add("Package", ("PASS" if pk == o.package else "FAIL") if o.package else "CHECK" if re.search(r"example|template", str(pk)) else "INFO", pk)
    add("Version", "INFO", f"{man.get('versionName')} ({man.get('versionCode')})")
    add("Debuggable", "FAIL" if yes(app.get("debuggable", False)) else "PASS", app.get("debuggable", "not set"))
    target = int(sdk.get("targetSdkVersion") or 0)
    add("SDK levels", ("PASS" if target >= o.min_target else "FAIL") if o.min_target else "INFO", f"min {sdk.get('minSdkVersion')}, target {target}")
    if yes(app.get("usesCleartextTraffic", False)):
        add("Cleartext traffic", "CHECK", "unencrypted HTTP is allowed")
    perms = sorted({str(a.get("name", "")).split(".")[-1] for t, a in tags if t.startswith("uses-permission")})
    risky = sorted(SENSITIVE & set(perms))
    add("Permissions", "CHECK" if risky else "INFO", f"{', '.join(perms) or 'none'}" + (f" | needs a reason or declaration: {', '.join(risky)}" if risky else ""))
    v1 = any(re.fullmatch(r"META-INF/[^/]+\.(RSA|DSA|EC)", n) for n in names)
    with open(o.file, "rb") as fh:
        fh.seek(max(0, z.start_dir - 16))
        v2 = fh.read(16) == b"APK Sig Block 42"
    add("Signature", "PASS" if v1 or v2 else "FAIL", " + ".join([*["JAR (v1)"] * v1, *["APK block (v2 or newer)"] * v2]) or "not signed")
    abis, bad, zipbad, ads = set(), [], [], set()
    with open(o.file, "rb") as fh:
        for i in z.infolist():
            m = re.search(r"(?:^|/)lib/([^/]+)/[^/]+\.so$", i.filename)
            if m and not i.filename.startswith("BUNDLE-METADATA"):
                abis.add(m[1])
                b = z.read(i)
                is64, al = elf_alignment(b)
                if is64 and al and al % 16384:
                    bad.append(f"{i.filename} ({al})")
                if is64 and not aab and i.compress_type == 0:
                    fh.seek(i.header_offset + 26)
                    a, c = struct.unpack("<HH", fh.read(4))
                    if (i.header_offset + 30 + a + c) % 16384:
                        zipbad.append(i.filename)
            elif i.filename.endswith((".dex", ".arsc", ".pb", ".xml")) and i.file_size < 80_000_000:
                b = z.read(i)
            else:
                continue
            ads |= {x.decode() for x in re.findall(rb"ca-app-pub-\d{16}[~/]\d{8,10}", b) + [y.decode("utf-16-le").encode() for y in re.findall(rb"(?:c\0a\0-\0a\0p\0p\0-\0p\0u\0b\0-\0)(?:[\d~/]\0){20,30}", b)]}
    if abis:
        need = {"armeabi-v7a": "arm64-v8a", "x86": "x86_64"}
        miss = [v for k, v in need.items() if k in abis and v not in abis]
        add("64-bit libraries", "FAIL" if miss else "PASS", ", ".join(sorted(abis)) + (f" | missing {', '.join(miss)}" if miss else ""))
        add("16 KB pages", "FAIL" if bad or zipbad else "PASS", ("segments not aligned: " + ", ".join(bad[:5]) if bad else "") +
            (" not aligned in the archive (zipalign -P 16): " + ", ".join(zipbad[:5]) if zipbad else "") or "all 64-bit libraries are aligned")
    else:
        add("Native libraries", "INFO", "none")
    test = [a for a in ads if "3940256099942544" in a]
    if ads:
        add("AdMob ids", "CHECK" if test else "INFO", f"{len(ads)} found, {len(test)} of them are Google test ids")
    size = defaultdict(int)
    for i in z.infolist():
        size[group(i.filename)] += i.compress_size
    parts = sorted(size.items(), key=lambda x: -x[1])
    st = [r["status"] for r in R]
    res = "FAIL" if "FAIL" in st else "CHECK" if "CHECK" in st else "PASS"
    for r in R:
        print(f"{r['status']:6}{r['item']}: {r['detail']}")
    print("Size: " + ", ".join(f"{k} {v / 1048576:.1f} MB" for k, v in parts if v > 50_000))
    print("RESULT:", res)
    if o.report:
        with open(o.report, "w", encoding="utf-8") as fh:
            json.dump({"result": res, "items": R, "size_bytes": dict(parts)}, fh, ensure_ascii=False, indent=1)
    sys.exit(1 if res == "FAIL" else 0)


if __name__ == "__main__":
    main()
