"""Do muc am thanh phu Da Lat: voi moi cue chinh, do dinh/rms trong cua so quanh cue o ban sfx2 so voi ban nhac (chua co sfx), va do vung nghi."""
import re, subprocess, sys
import imageio_ffmpeg
EXE = imageio_ffmpeg.get_ffmpeg_exe()
G = "stories/da-lat-so-khach/giong/"
def vd(path, t0, d):
    r = subprocess.run([EXE, "-ss", f"{max(t0,0):.2f}", "-t", f"{d:.2f}", "-i", path, "-vn", "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    m = re.search(r"mean_volume: (-?[\d.]+|-inf) dB", r); x = re.search(r"max_volume: (-?[\d.]+|-inf) dB", r)
    return float(m.group(1)), float(x.group(1))
rows = []
for ln in open("phan-tich-ngach-moi/bang-cue-lat.txt", encoding="utf-8"):
    m = re.match(r"C(\d) canh\s+(\d+)\s+([\d.]+)s\s+(\S+)\s+neo '(\S+)'.*lan (\d)/(\d)", ln)
    if m: rows.append((int(m[1]), int(m[2]), float(m[3]), m[4], m[5], int(m[6])))
want = [(1,15,"go"),(1,15,"chuong_dh"),(1,3,"but_may"),(1,5,"keu_cua"),(1,9,"lo_suoi"),(1,12,"buoc"),(2,3,"suong_tham"),(2,9,"gio"),(2,11,"lo_suoi"),(2,14,"buoc"),
        (3,4,"chia_khoa"),(3,5,"khoa"),(3,15,"gio"),(3,6,"am"),(4,4,"nghen"),(4,6,"chuong_dh"),(4,8,"buoc"),(4,12,"khoc"),(4,14,"keo_cat"),(4,16,"rung"),(1,1,"tho_dai"),(4,13,"cuoi")]
print("cue | cua so | sfx2 mean/max | nhac mean/max")
for ch, sc, kind in want:
    r = next((x for x in rows if x[0]==ch and x[1]==sc and x[3]==kind and x[5]==1), None)
    if not r: print("khong co", ch, sc, kind); continue
    t = r[2]; d = 0.6 if kind in ("go","buoc","chia_khoa","khoa","keo_cat","tho_dai","cuoi","nghen") else 2.5
    a = vd(f"{G}video-chuong{ch}-sfx2.mp4", t-0.05, d); b = vd(f"{G}video-chuong{ch}-nhac.mp4", t-0.05, d)
    print(f"C{ch} canh{sc} {kind:<10} @{t:.2f}s +{d}s | {a[0]:6.1f}/{a[1]:6.1f} | {b[0]:6.1f}/{b[1]:6.1f} | tang max {a[1]-b[1]:+.1f} dB mean {a[0]-b[0]:+.1f} dB")
print("--- vung nghi / giong (chuong 1, ban nhac vs sfx2)")
for ch, t0, d, lab in [(1, 2.5+1.4, 3.0, "giong ke"), (4, 2.5+0.1, 1.2, "bia ch4 nen"), (1, 0.0, 2.5, "bia ch1")]:
    a = vd(f"{G}video-chuong{ch}-sfx2.mp4", t0, d); b = vd(f"{G}video-chuong{ch}-nhac.mp4", t0, d)
    print(f"{lab}: sfx2 {a[0]}/{a[1]}  nhac {b[0]}/{b[1]}")

print("--- toan bo cue lan 1: cua so ngan 0.35 s (tieng ngan) hoac 2 s (nen keo dai); 'nghi' = ban nhac khong co giong o do (max < -17 dB)")
SUS = {"gio","suong_tham","tim","xe","den_long","but_may","nuoc_rot","nuoc_xoay","am","khoc","lau","giay","rung","keu_cua","lo_suoi","lo_tat","dong_ho","chim"}
from collections import defaultdict
agg = defaultdict(list)
for ch, sc, t, kind, tok, k in rows:
    if k != 1: continue
    d = 2.0 if kind in SUS else 0.35
    a = vd(f"{G}video-chuong{ch}-sfx2.mp4", t, d); b = vd(f"{G}video-chuong{ch}-nhac.mp4", t, d)
    rest = b[1] < -17
    agg[kind].append((ch, sc, t, a, b, rest))
for kind, lst in sorted(agg.items()):
    rests = [x for x in lst if x[5]]
    gains = [x[3][1] - x[4][1] for x in rests]
    line = f"{kind:<11} {len(lst):>2} cue, {len(rests):>2} trong quang nghi"
    if rests:
        best = max(rests, key=lambda x: x[3][1] - x[4][1])
        line += f" | tang max TB {sum(gains)/len(gains):+.1f} dB; vi du C{best[0]} canh{best[1]} @{best[2]:.1f}s: nhac {best[4][0]:.1f}/{best[4][1]:.1f} -> sfx2 {best[3][0]:.1f}/{best[3][1]:.1f}"
    print(line)
