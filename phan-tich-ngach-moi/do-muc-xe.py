"""Do muc am thanh phu xe giuong: voi moi cue chinh, do dinh/rms trong cua so quanh cue o ban sfx2 so voi ban nhac (chua co sfx), va do vung nghi."""
import re, subprocess, sys
import imageio_ffmpeg
EXE = imageio_ffmpeg.get_ffmpeg_exe()
G = "stories/xe-giuong-35-nguoi/giong/"
def vd(path, t0, d):
    r = subprocess.run([EXE, "-ss", f"{max(t0,0):.2f}", "-t", f"{d:.2f}", "-i", path, "-vn", "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
    m = re.search(r"mean_volume: (-?[\d.]+|-inf) dB", r); x = re.search(r"max_volume: (-?[\d.]+|-inf) dB", r)
    return float(m.group(1)), float(x.group(1))
rows = []
for ln in open("phan-tich-ngach-moi/bang-cue-xe.txt", encoding="utf-8"):
    m = re.match(r"C(\d) canh\s+(\d+)\s+([\d.]+)s\s+(\S+)\s+neo '(\S+)'.*lan (\d)/(\d)", ln)
    if m: rows.append((int(m[1]), int(m[2]), float(m[3]), m[4], m[5], int(m[6])))
want = [(1,3,"bat_tay"),(1,3,"bam_but"),(1,7,"dong_co"),(1,2,"chuoi_hat"),(1,10,"bip_ghi"),(1,12,"buoc"),(1,14,"rem"),(1,15,"ghi_am"),(2,1,"xi_hoi"),(2,1,"cua_xe"),
        (2,3,"den_ong"),(2,5,"giat"),(2,10,"dong_ho"),(2,14,"dong_co_tat"),(2,15,"dat_do"),(3,8,"dong_co"),(3,13,"ngan_keo"),(3,15,"cong_tac"),(3,15,"chuong_gio"),
        (4,1,"chuong_gio"),(4,5,"bip_ghi"),(4,13,"dong_ho"),(4,14,"chim"),(4,11,"suong_tham"),(1,9,"tho_dai"),(4,14,"cuoi"),(2,12,"bam_but"),(3,5,"buoc")]
SHORT = ("go","buoc","tho_dai","cuoi","nghen","bat_tay","bam_but","bip_ghi","giat","dua_bat","go_kinh","cong_tac","chen","dat_do","cua_chup","giay","chuoi_hat")
print("cue | cua so | sfx2 mean/max | nhac mean/max")
for ch, sc, kind in want:
    r = next((x for x in rows if x[0]==ch and x[1]==sc and x[3]==kind and x[5]==1), None)
    if not r: print("khong co", ch, sc, kind); continue
    t = r[2]; d = 0.6 if kind in SHORT else 2.5
    a = vd(f"{G}video-chuong{ch}-sfx2.mp4", t-0.05, d); b = vd(f"{G}video-chuong{ch}-nhac.mp4", t-0.05, d)
    print(f"C{ch} canh{sc} {kind:<10} @{t:.2f}s +{d}s | {a[0]:6.1f}/{a[1]:6.1f} | {b[0]:6.1f}/{b[1]:6.1f} | tang max {a[1]-b[1]:+.1f} dB mean {a[0]-b[0]:+.1f} dB")
print("--- vung nghi / giong (chuong 1, ban nhac vs sfx2)")
for ch, t0, d, lab in [(1, 2.5+30, 3.0, "giong ke ch1"), (3, 2.5+20, 3.0, "giong ke ch3 (xe dung)"), (4, 2.5+0.1, 1.2, "bia ch4 nen"), (1, 0.0, 2.5, "bia ch1")]:
    a = vd(f"{G}video-chuong{ch}-sfx2.mp4", t0, d); b = vd(f"{G}video-chuong{ch}-nhac.mp4", t0, d)
    print(f"{lab}: sfx2 {a[0]}/{a[1]}  nhac {b[0]}/{b[1]}")

print("--- toan bo cue lan 1: cua so ngan 0.35 s (tieng ngan) hoac 2 s (nen keo dai); 'nghi' = ban nhac khong co giong o do (max < -17 dB)")
SUS = {"dong_co","dong_co_cham","rung_xe","ben_xe","dieu_hoa","ghi_am","den_ong","con_trung","chuong_gio","gio","suong_tham","tim","xe","den_long","but_may","nuoc_rot","nuoc_xoay","am","khoc","lau","giay","rung","keu_cua","lo_suoi","lo_tat","dong_ho","chim"}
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

print("--- giong thang ma (cau 'co' ghost): cua so 0.9 s ngay sau tu, ban nhac vs sfx2")
for ln in open("phan-tich-ngach-moi/bang-cue-xe.txt", encoding="utf-8"):
    m = re.match(r"C(\d) tieng co ma ([\d.]+)-([\d.]+)s", ln)
    if m:
        ch, s0 = int(m[1]), float(m[2]); e0 = float(m[3])
        a = vd(f"{G}video-chuong{ch}-sfx2.mp4", e0 + 0.15, 0.8); b = vd(f"{G}video-chuong{ch}-nhac.mp4", e0 + 0.15, 0.8)
        print(f"C{ch} @{s0:.2f}s: nhac {b[0]:.1f}/{b[1]:.1f} -> sfx2 {a[0]:.1f}/{a[1]:.1f} (tang max {a[1]-b[1]:+.1f} dB)")
