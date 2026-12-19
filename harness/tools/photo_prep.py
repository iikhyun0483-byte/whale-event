"""상품 사진 정리 v2 (2026-12-19) — 달모어 기준: 흰 배경, 병만, 가운데, 정사각형. 작은 사진은 키우지 않음.
사용: python photo_prep.py <원본폴더> <결과폴더> [--min 400] [--max 1200]
 - 원본 파일 이름이 결과 이름(확장자만 .jpg)
 - 배경 판정: 투명(PNG 알파) → 알파로 마스크 / 그 외 → 네 모서리 색(단색 배경: 흰색·회색·검정 모두)에서 바깥쪽으로 flood fill 해 닿는 곳만 배경으로 보고 흰색으로 바꿈
   (병 안의 흰 라벨은 바깥과 안 닿으므로 남는다. 배경이 단색이 아니면 needs_bg 표시)
 - 큰 사진은 작은 썸네일로 병 위치를 먼저 찾고, 원본에서 잘라 1200px 이하로 줄인 뒤 마스크를 다시 계산(시간 절약)
 - 결과 report.json: 원본 크기, 내용(병) 크기, 배경 종류·모서리 색, 표시(small=내용이 min 미만, needs_bg, empty)
"""
import sys, os, json
from PIL import Image, ImageFilter, ImageOps, ImageChops, ImageDraw

def corner_color(rgb, n=10):
    w, h = rgb.size; cols = []
    for (x0, y0) in [(0, 0), (w - n, 0), (0, h - n), (w - n, h - n)]:
        patch = rgb.crop((max(0, x0), max(0, y0), min(w, x0 + n), min(h, y0 + n))).resize((1, 1), Image.BOX)
        cols.append(patch.getpixel((0, 0)))
    med = tuple(sorted(c[i] for c in cols)[len(cols)//2] for i in range(3))
    spread = max(max(abs(c[i] - med[i]) for i in range(3)) for c in cols)
    return med, spread

def mask_flood(rgb, bg, tol):
    """배경색 bg 와 비슷하고(차이≤tol) 모서리에서 이어진 곳 = 배경(0). 나머지 = 내용(255)."""
    diff = ImageChops.difference(rgb, Image.new('RGB', rgb.size, bg))
    r, g, b = diff.split(); d = ImageChops.lighter(ImageChops.lighter(r, g), b)
    ff = d.point(lambda v: 0 if v <= tol else 255)
    w, h = ff.size
    for p in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
        if ff.getpixel(p) == 0: ImageDraw.floodfill(ff, p, 128)
    m = ff.point(lambda v: 0 if v == 128 else 255)
    m = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))   # 점 잡티 제거
    return m

def finish(crop_rgba_or_rgb, mask, max_px):
    """mask(255=내용) 바깥을 흰색으로, 정사각형 흰 캔버스 가운데, max_px 이하로 줄이기만."""
    side = max(crop_rgba_or_rgb.size)
    canvas = Image.new('RGB', (side, side), (255, 255, 255))
    ox, oy = (side - crop_rgba_or_rgb.width) // 2, (side - crop_rgba_or_rgb.height) // 2
    soft = mask.filter(ImageFilter.GaussianBlur(0.8))
    layer = crop_rgba_or_rgb.convert('RGB')
    canvas.paste(layer, (ox, oy), soft)
    if side > max_px: canvas = canvas.resize((max_px, max_px), Image.LANCZOS)
    return canvas

def prep(src, dst, min_px=400, max_px=1200):
    im = Image.open(src); im.load()
    ow, oh = im.size
    info = {'src': os.path.basename(src), 'orig': [ow, oh], 'flags': []}
    alpha = im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info)
    if alpha:
        im = im.convert('RGBA'); a = im.getchannel('A'); w, h = im.size
        if min(a.getpixel(p) for p in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]) < 16:
            info['bg'] = 'transparent'
            mask = a.point(lambda v: 255 if v > 16 else 0)
            box = mask.getbbox()
            if not box: info['flags'].append('empty'); return info
            x0, y0, x1, y1 = box; pad = int(max(x1 - x0, y1 - y0) * 0.06)
            crop = im.crop((max(0, x0 - pad), max(0, y0 - pad), min(w, x1 + pad), min(h, y1 + pad)))
            cm = crop.getchannel('A')
            white = Image.new('RGBA', crop.size, (255, 255, 255, 255)); white.alpha_composite(crop)
            out = finish(white, cm.point(lambda v: 255), max_px)
            info['content'] = [x1 - x0, y1 - y0]
            return _save(out, dst, info, min_px)
        alpha = False
    rgb = im.convert('RGB')
    bg, spread = corner_color(rgb)
    info['corner'] = list(bg)
    if spread > 24:
        info['bg'] = 'other'; info['flags'].append('needs_bg')   # 모서리 색이 제각각 = 단색 배경 아님
        out = finish(rgb, Image.new('L', rgb.size, 255), max_px); info['content'] = [ow, oh]
        return _save(out, dst, info, min_px)
    tol = 22 if min(bg) >= 235 else 30
    info['bg'] = 'white' if min(bg) >= 235 else 'solid'
    # 1) 썸네일로 병 위치 찾기
    th = rgb.copy(); th.thumbnail((700, 700), Image.LANCZOS); sx, sy = ow / th.width, oh / th.height
    m0 = mask_flood(th, bg, tol); box = m0.getbbox()
    if not box: info['flags'].append('empty'); return info
    x0, y0, x1, y1 = (int(box[0] * sx), int(box[1] * sy), int(box[2] * sx + 1), int(box[3] * sy + 1))
    cw, ch = x1 - x0, y1 - y0; info['content'] = [cw, ch]
    pad = int(max(cw, ch) * 0.06)
    crop = rgb.crop((max(0, x0 - pad), max(0, y0 - pad), min(ow, x1 + pad), min(oh, y1 + pad)))
    # 2) 1200px 안으로 줄인 뒤 마스크 다시 계산(정확한 가장자리)
    if max(crop.size) > max_px:
        r = max_px / max(crop.size); crop = crop.resize((max(1, int(crop.width * r)), max(1, int(crop.height * r))), Image.LANCZOS)
    m = mask_flood(crop, bg, tol)
    if not m.getbbox(): info['flags'].append('empty'); return info
    out = finish(crop, m, max_px)
    return _save(out, dst, info, min_px)

def _save(out, dst, info, min_px):
    c = info.get('content') or [0, 0]
    if max(c) < min_px: info['flags'].append('small')
    out.save(dst, 'JPEG', quality=92)
    info['out'] = [out.width, out.height]; info['file'] = os.path.basename(dst)
    return info

if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    opt = dict(zip(sys.argv[1:-1:1], sys.argv[2::1]))
    mn = int(opt.get('--min', 400)); mx = int(opt.get('--max', 1200))
    srcd, dstd = args[0], args[1]; os.makedirs(dstd, exist_ok=True); rep = []
    for f in sorted(os.listdir(srcd)):
        if not f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp', '.gif')): continue
        try: rep.append(prep(os.path.join(srcd, f), os.path.join(dstd, os.path.splitext(f)[0] + '.jpg'), mn, mx))
        except Exception as e: rep.append({'src': f, 'flags': ['error'], 'error': str(e)[:200]})
    json.dump(rep, open(os.path.join(dstd, 'report.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    for r in rep: print(r.get('src'), r.get('orig'), r.get('content'), r.get('bg'), r.get('corner'), r.get('out'), r.get('flags'))
