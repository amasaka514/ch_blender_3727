# 充电站 V6 · 预交付检查记录

本次按 prompt.md 的场景、质量和交付条目检查。第 5 版保留，V6 从空场景生成。工程默认状态为 02 号车位正在充电。先看 [尾唇特写](renders/spoiler.png)、 [全景](renders/main.png)、[桩与车辆](renders/detail.png) 和 [接口特写](renders/connection.png)。

## 验收对照

| 检查依据 | 结论与可复核凭证 |
|---|---|
| 六台桩与一辆充电车辆 | 通过。qa/audit.json 的 station_numbers 为 01–06，车辆父级 1 个，枪体和电缆各 6 件。detail.png 可读出 02 桩的 68%、92 kW 与剩余 14 分钟。其余五台归枪。 |
| 雨棚、光伏板 | 通过。structure.png 显示 20 列 × 3 排组件。equipment.png 显示棚底、立柱、斜撑、檩条与灯。Truss 4 组、Module 60 件。 |
| 标线、说明牌、配电箱、绿化带 | 通过。main.png 显示六个编号车位、七条分界线及地面插头标记。每台旁有一块四步操作牌，配电箱在 06 号旁。三组绿化带，见 counts。 |
| 车身与接口 | 通过本轮静态检查。rear.png 显示后备箱、尾灯及开启外盖。connection.png 显示双层插头、藏入车身的插座、护圈、线缆护套和指示灯。vehicle_terminal_contacts 只有两组枪头与插座的端面接触，包围盒重叠约 0.0005 mm。closed.png 为隐藏枪线并收盖后的独立贴合检查，未将该状态保存到工程。 |
| 新建站、白天、实体环境 | 目视通过。天光和太阳灯，曝光 0。道路、人行道、11 组办公楼、33 棵树、17 盏路灯均有几何体。image_textures 为空，天空使用程序节点。 |
| 静态、原创、不出现人物或真实品牌 | 对照渲染及脚本检查。无人物模型、动作或对象动画，站名及说明文字自拟，车牌留白。参考实拍仅作外部资料，不作为模型纹理。可查 car_and_charger_text、animated、action_count。 |
| 层级、编号、实例与缩放 | 通过。7 个集合、3188 个对象、33 种材质，3032 个对象有父级。成组设备和车位使用编号父级，重复件使用唯一名称和数字后缀。树冠共用 3 套网格，灌木与电池栅线采用合并网格。scale_errors 为空。 |
| 主相机与预览 | 通过。主相机 38 mm。Cycles 48 采样。8 张 PNG 均为 1920 × 1080。辅助视角焦距见 camera_lenses_mm，24 mm 下限适用于主相机。 |
| 可重建工程 | 通过。solution.py 不读取参考照片、旧工程或外部网格。result.blend 已重新打开核验，linked_libraries 为 0。execution.log 记录命令、标准输出及错误、耗时和退出码。 |

## 第六轮尾唇检查

本轮使用 Data Aficionado 的 [Buick LaCrosse Rear Lip Spoiler](https://commons.wikimedia.org/wiki/File:Buick_LaCrosse_Rear_Lip_Spoiler.jpg) 观察尾唇的安装方式和截面。原图按 CC BY-SA 4.0 随附，未作为贴图或导入网格。模型为自拟尺寸与轮廓，未复刻标志。

[测量结果](qa/spoiler.json) 来自保存后重新打开的 result.blend。qa/before.tsv 为 V5，qa/contacts.tsv 为 V6。

| 项目 | 工程复核 |
|---|---|
| 后备箱边界 | 上一版与两侧 Liftgate shut line 都有接触。新尾唇仅接触底座和刹车灯框，无分缝接触。 |
| 结构 | 尾唇和底座各宽 1288 mm，沿后备箱弧度布置，翼梢向内收窄。两件网格的非流形边数均为 0。 |
| 端部留量 | 分别按底座和尾唇的网格顶点到分缝网格表面取最小值，得到 20.545 mm、21.112 mm。 |
| 安装面 | 取底座下表面 4608 个面中心，沿竖直方向与后备箱外板比较。带符号偏差为 −0.138 至 +0.126 mm，负值代表局部微量嵌入。底座厚度为 2.2 mm。该测量是静态网格取样，不代表机械制造精度。 |
| 高位刹车灯 | 灯槽设在尾唇后缘，独立深色灯框承托红色灯带。接触清单依次为外板、底座、尾唇、灯框、灯带。 |
| 其他场景 | qa/audit.json 的 targeted_checks 中 9 组重点组合均为 0。检查了 3067 个可渲染几何对象的包围盒和 19322 对候选表面，包含正常接触。 |

四轮最低点和车位涂层顶面均为 2 mm。未发现与其他包围盒相距超过 5 mm 的孤立构件。对无表面接触记录的非文字、非叶簇构件补查最近顶点到相邻表面距离，未检出大于 0.15 mm 的最小间距。

**检查范围**　记录中的 3882 对表面接触包含贴合、压边及装配连接。跨父级且包围盒重叠超过 0.3 mm 的记录中，44 对是斜屋面梁端或檩条，其接触面法向最大重叠不足 0.001 mm，另 2 对是盖板叉耳与支臂的连接。保留这些接触。36 个合并树冠和灌木仅做包围盒及目视检查。表面检测无法排除完全包覆、同一网格内部的小范围相交或未拍摄角度的瑕疵。开合只核对两个静态位置，未验证运动轨迹。

## 复查方式

在解压目录使用 Blender 5.0.0。第一条重建并覆盖工程和预览，第二条仅重新打开工程生成检查记录。

~~~text
blender -b --factory-startup --python-exit-code 1 --python solution.py
blender -b --factory-startup result.blend --python-exit-code 1 --python qa/audit.py
~~~

参考资料见 references/CREDITS.txt、sources.json 和 station-cc0.json。两张布局照为 CC0。五张补充照片按 CC BY-SA 4.0 原样附带，转发时须保留署名与许可。原图中可能含真实标志和人物局部，场景不使用这些图像。仅在本地打包，未上传。


本轮运行 143.95 秒，退出码 0。日志中的 HIP 初始化警告和 Blender 6.0 弃用提示未阻止 OptiX 渲染。预览尺寸见 qa/images.txt，校验清单见 SHA256SUMS.txt。
