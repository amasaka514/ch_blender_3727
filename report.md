# Render report

```diff
--- v6/solution.py
+++ final/solution.py
@@ -624 +624 @@
-s.render.resolution_x=1920;s.render.resolution_y=1080;s.render.resolution_percentage=100
+s.render.resolution_x=3840;s.render.resolution_y=2160;s.render.resolution_percentage=100
```

`E:/tools/blender-5.0.0-windows-x64/blender.exe -b --factory-startup --python-exit-code 1 --python solution.py`

Exit code: 0

Elapsed: 495.524 s

Only line 624 changed. All eight views retained. PNG dimensions read from IHDR.

| File in renders/ | Pixels | Bytes |
|---|---|---:|
| main.png | 3840 x 2160 | 15086450 |
| detail.png | 3840 x 2160 | 11446069 |
| structure.png | 3840 x 2160 | 16976162 |
