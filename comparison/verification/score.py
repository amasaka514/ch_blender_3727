import json,datetime,hashlib,pathlib
P=pathlib.Path
r=json.loads(P('rubric.json').read_bytes())
p=P('comparison/scores.json')
s=json.loads(p.read_bytes())
s['rubric_sha256']=s['rubric_sha256_at_review']='sha256:'+hashlib.sha256(P('rubric.json').read_bytes()).hexdigest()
q=dict(review_type='self',reviewer=dict(type='model',provider='openai',model='gpt-6.3-astra',agent='codex',note='模型自评，非人工验收。以工程只读检查、脚本、日志及渲染图为据。'),reviewed_at=datetime.datetime.now().astimezone().isoformat(timespec='seconds'),criteria=[])
s['reviews']=[q]
rows=[
(100,100,'root DC terminal、Solar string、Parking、text、Switchboard、Garden','msd','两版均有六桩、分格光伏棚、六格标线、一辆车、操作牌、带门百叶的配电箱和绿化带。02桩线下垂后接左后车口，基线有接口块和插头，终版有凹槽和翻盖。牌文均含停车、连接、启动、结束四步。'),
(100,100,'world、Road base、Broadleaf、Office、Masonry','ms','两版道路底板延伸至±110米，近树后方有约11米进深的楼体。主图和斜俯图中树楼遮挡随视角改变，地面连续。世界使用程序天空，无环境替景。'),
(100,100,'text、external、drivers、calls','mda','两版四组均未见违规。无人或人像，无动作或驱动，无随帧变化逻辑。棚沿为自拟 VOLT / GROVE，车身无可辨品牌或参考车牌。终版切换舱盖状态用于不同静帧。'),
(50,100,'cross DC power lead、Liquid cooled、Cantilever，bounds Tyre、EV coating，audit 根节点最低点','sda','两版轮胎最低点与车位面均为0.002米，六桩、箱牌支点在岛面0.18米，花床落地。基线第1、3、5条线穿过柱墩与木柱，柱头和斜撑穿入悬臂梁，计第4、3组。终版线仅交叠接头，柱帽和斜撑按梁底斜面收口，车辆净空充足，未检出这两组非设计碰撞。'),
(75,75,'summary、suspect 04、audit area Optic','a','两版各计车辆一组。基线封闭车身与玻璃有向体积约为−5.59和−2.09，法线内翻。终版已纠正，但求值后 Optic.001、.002、.004 等仍有零面积面。未把开放标线、叶片、密封条及仅面积很小的面计作破面。'),
(50,100,'bounds Door gap、Tyre、Holster、Knee brace、Frame、Stand、Guide surround、Foot plate','msd','基线车有轮拱、窗框、门缝和封底，棚有梁柱、边框和分板。部分线穿柱，说明牌仅板面加支杆，缺边框，桩和箱牌两组不计。终版保留车棚细节，六桩有操作面、枪座和下垂线，牌有包边、支杆及脚板，箱有基座、门框和顶盖，背面有实体厚度。'),
(100,100,'mat Pearl frost、Rubber、Ceramic white、Road marking','msd','两版车漆完整、胎面均黑，桩箱牌边角干净，棚框和蓝色光伏板无锈斑破损，白线连续、花坛边缘清晰。四组未见明显旧化。'),
(50,50,'mat Pearl frost、Rubber、Solar control glazing、Silicon、Display glass，bounds Cell contacts','msd','两版车漆有亮暗渐变和环境反光，轮胎粗糙度0.63，桩壳有柔亮涂层，深色屏面粗糙度0.16且有反光，计1、4组。车窗透射权重0，前挡看不进车内。光伏为硅板上铺导线，未见玻璃下的电池片，2、3组不计。'),
(100,100,'mat Granite asphalt、Resin paving、Road marking、Leaf、Stone cladding，bounds Masonry','ms','两版路面有细颗粒和凹凸，车位涂层与独立白漆分区清楚，叶片有多档黄绿及阴影，办公楼有石材、窗带和不同层高总量，树冠大小有变化。四组符合。'),
(100,100,'scene 曝光、world','md','两版曝光均为0，白色桩壳边缘及车头有渐变，暗部仍能辨出屏幕、格栅和防撞柱，楼顶与天空边界可辨，未见成片剪切。'),
(100,100,'scene CYCLES、mat Granite asphalt、Precast','m','基线24采样、终版48采样，均降噪。原尺寸抽看天空与楼顶、棚下阴影、车窗漆面、桩地并放大疑点，未见可确认的随机亮斑或涂抹。地面和基座斑纹对应程序噪声与凹凸，不扣分。'),
(100,100,'world Sun、scene','m','两版日间亮度自然，阳光投向正X、正Y下方，柱与车辆阴影方向一致。棚下仍有柔和亮部和轮底接触影，前路、中景蓝棚与浅色远楼分层清楚。'),
(100,100,'scene main PERSP 38','m','两版均为38毫米透视。完整棚沿下六桩可数，02桩黑线绕过黄柱接到车侧，汽车与桩列无意外裁断，边缘未见明显拉伸。'),
(100,100,'root DC terminal、Aurora touring EV、Truss、Solar string、Power distribution、Garden，bounds Tyre、Roof deck','', '两版六桩各有独立根，线与机壳分件。车辆另有根，轮胎和车身分件。棚架、棚板和光伏串分开，牌、箱、花坛分别成组。共享网格仍有独立对象变换。'),
(100,100,'root、bounds、mat、audit DC terminal','a','两版集合按场地、棚架、设备、车辆等命名，材质标明用途，六桩及光伏串有编号，同名零件有唯一数字后缀。车、各桩、箱和牌均有整件父节点。'),
(100,100,'scale、negative、bounds Crown instance、Hedges、Cell contacts','', '两版逐轴偏差超过0.001的对象和负缩放均为零。树冠复用网格，绿篱叶片及光伏栅线批量合并。'),
(100,100,'scene、Blender 5.0.0、两日志首尾与 Saved','ml','两日志均有后台空场景命令、工程及主图保存记录、版本和退出码0，耗时分别32.1426408秒和495.524秒。工程和主图可读，尺寸分别为1920×1080和3840×2160。'),
(100,100,'external、imports、calls，脚本1–75行及各组生成函数','a','两版均以 use_empty=True 清场，网格、曲线、文字和程序材质可追踪至自写函数。只使用随附库，未见外部图像、链接工程、模型导入或下载调用。'),
(0,0,'脚本第6行相对路径，qc automatic_checks.independent_rerun','a','基线未见独立复跑记录。终版记录证明一次换目录零退出并生成工程及八图，未提供两个新目录分别生成后与交付版的层级、材质及主图叠合对比。按缺乏必要证据计零，不能据此断言运行失败。')]
assert len(rows)==len(r['criteria'])==19
for c,(b,f,loc,flags,reason) in zip(r['criteria'],rows):
 e=[]
 def add(path,l):e.append(dict(path=path,locator=l))
 for v in ['baseline','final']:
  pre='baseline/' if v=='baseline' else ''
  add('comparison/verification/'+v+'.txt',loc+'（check.py）')
  for k,n,t in [('m','main','前景车位、中部六桩、棚面及楼树'),('s','structure','俯视棚顶及场地四周'),('d','detail','02桩至车左后接口')]:
   if k in flags:add(pre+'renders/'+n+'.png',t)
  if 'a' in flags:add('comparison/verification/'+v+'-audit.txt',loc+'（audit.py）')
  if 'l' in flags:add(pre+'execution.log','命令、Saved、版本、退出和耗时')
  if 'a' in flags or 's' in flags:add(pre+'solution.py',loc)
 if c['criterion_id']=='independent_rerun':add('qc.json','automatic_checks.independent_rerun')
 if c['criterion_id']=='original_static_scene':
  for n in ['ref1_solar_ev_charging_station','ref2_solar_canopy_parking']:add('references/'+n+'.jpg','车身和棚沿标识')
 q['criteria'].append(dict({k:c[k] for k in ['criterion_id','dimension','weight','critical']},baseline_score=b,final_score=f,evidence=e,reason=reason))
D=q['dimension_totals']={}
for d in r['dimensions']:
 z=D[d['id']]=dict(weight=d['weight'])
 for v in ['baseline','final']:
  z[v]=sum(x['weight']*x[v+'_score']/100 for x in q['criteria'] if x['dimension']==d['id'])
  z[v+'_ratio']=round(z[v]/d['weight'],8)
for v in ['baseline','final']:q[v+'_total']=sum(z[v] for z in D.values())
q['delta']=q['final_total']-q['baseline_total']
print(q['baseline_total'],q['final_total'],q['delta'],D)
p.write_text(json.dumps(s,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
