import bpy, sys, json

a_path, b_path, out = sys.argv[sys.argv.index('--') + 1:][:3]
a = bpy.data.images.load(a_path)
b = bpy.data.images.load(b_path)
w, h = a.size
pa, pb = a.pixels[:], b.pixels[:]
n = len(pa)
step = 4 * 97
tot = 0.0; mx = 0.0; cnt = 0; big = 0
i = 0
while i < n:
    d = abs(pa[i] - pb[i])
    tot += d; mx = max(mx, d); cnt += 1
    if d > 0.05:
        big += 1
    i += step
res = {'image_a': a_path, 'image_b': b_path, 'size': [w, h], 'sampled_values': cnt, 'mean_abs_diff': round(tot / cnt, 6), 'max_abs_diff': round(mx, 6), 'share_diff_over_0.05': round(big / cnt, 6)}
json.dump(res, open(out, 'w', encoding='utf-8'), indent=1)
print('COMPARE', json.dumps(res))
