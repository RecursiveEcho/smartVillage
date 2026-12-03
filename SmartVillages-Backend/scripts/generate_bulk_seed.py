#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成约 200 天的演示数据（公告、留言、风采、村务公示、民生工单）。
正文约 300 字，按「主题」成篇，减少无关信息堆砌，更贴近真实村务表述。

用法:
  python3 SmartVillages-Backend/scripts/generate_bulk_seed.py

输出:
  SmartVillages-Backend/service/src/main/resources/sql/seed_bulk_200days.sql

执行顺序: 在已有 auth/admin 及基础表结构初始化之后执行（依赖 auth.id 1/2/3/4）。
"""

from __future__ import annotations

import random
from datetime import date, datetime, timedelta
from pathlib import Path

ANCHOR = date(2026, 5, 9)
DAYS = 200
OUT = Path(__file__).resolve().parent.parent / "service/src/main/resources/sql/seed_bulk_200days.sql"

AUTH_ADMIN = 1
AUTH_CADRE = 2
VILLAGERS = (3, 4)

# 村名、地名占位，读起来像真实台账
VILLAGE = "青石村"
GROUPS = ("一组", "二组", "三组", "沿河片", "高台片")

OPENINGS = (
    "各位村民朋友：",
    "各位乡亲：",
    "本村各户：",
    f"{VILLAGE}各村民小组：",
)

CLOSINGS = (
    "未尽事宜请到村委会便民服务室咨询，工作时间有人值班。",
    "监督电话见村务公开栏，欢迎群众监督。",
    "请相互转告，感谢配合。",
    "本通知自发布之日起执行，请遵照办理。",
    "如有疑问可拨打网格群公布的联系电话，我们将及时答复。",
)

# 每条主题：若干可衔接的段落（同一事务线），成文时只从该主题抽取，避免「改厕+修路+招租」硬拼
THEMES: list[dict] = [
    {
        "titles": (
            f"关于{VILLAGE}耕地地力保护补贴面积核实工作的通知",
            "关于入户登记承包地种植情况的说明",
            "耕地补贴面积核实及公示安排",
        ),
        "paras": (
            f"根据镇农业综合服务中心安排，近期将对{VILLAGE}各户承包耕地种植面积、四至边界进行复核，复核结果将作为当年耕地地力保护补贴发放的重要依据。",
            f"请各户主携带户口本、土地承包经营权证（或流转合同）原件，于工作日上午8:30至11:30、下午2:00至5:00到村委会便民服务室办理登记；若本人无法到场，可委托同一户口簿内成年亲属代办，并携带委托书。",
            "登记现场将核对地块示意图与卫星影像辅助资料，如与实际情况不符，请当场提出并附证明材料，由工作人员记录后统一报镇里复核。",
            f"核实结束后，结果将在村务公开栏和{VILLAGE}微信群同步公示，公示期不少于7天；公示无异议后按程序上报。",
        ),
    },
    {
        "titles": (
            "关于城乡居民基本医疗保险集中缴费的提醒",
            "新农合（居民医保）缴费截止前注意事项",
        ),
        "paras": (
            "本年度城乡居民基本医疗保险集中缴费期即将结束，逾期未缴费将影响次年正常享受住院报销、门诊统筹等待遇。",
            "可通过税务小程序、银行柜台或村委会代办窗口缴费；低保、特困等资助对象名单已由民政比对，个人应缴部分以系统显示为准，请勿轻信陌生链接代缴费。",
            "对不会使用智能手机的老年人，子女可协助绑定「家庭共济」或到村委会预约上门指导；缴费成功后请截图保存凭证备查。",
            "如对参保身份、资助金额有疑问，请携带身份证到村委会核对，避免错缴、漏缴。",
        ),
    },
    {
        "titles": (
            "农村改厕验收与补贴申请资料收集的通知",
            "卫生厕所改造补贴申报说明",
        ),
        "paras": (
            "按照镇人居办统一标准，本年度改厕验收将对照防渗、通风、清掏口设置等要点逐项拍照存档。",
            "请已完成改造的农户准备身份证、银行卡复印件，以及改造前、中、后三处清晰照片（需含门牌或房屋外观参照），由村民小组长签字确认后交村委会汇总。",
            "对施工质量存在渗漏、盖板松动等问题的，可先联系原施工方整改，整改合格后再申请验收，避免反复跑腿。",
            "补贴资金实行「一卡通」发放，银行卡姓名须与申请人一致；资料不齐的将一次性告知补件清单。",
        ),
    },
    {
        "titles": (
            "关于村主干道临时占道施工的通告",
            "村道养护及窨井盖排查期间出行提示",
        ),
        "paras": (
            "因县乡道路提升及村内窨井盖隐患排查需要，部分路段将分时段半幅通行或短时全封闭，具体点位以现场指示牌为准。",
            "施工期间请过往车辆减速慢行，服从劝导员指挥，勿将私家车停放在弯道、消防通道及施工机械回转半径内。",
            "沿街商户如需临时卸货，请提前与村委会报备时段，尽量避开学生上下学高峰；渣土车、搅拌车严禁超速超载。",
            "如遇雨天泥泞路段，建议骑电动车村民佩戴头盔、低速通过；发现井盖破损、移位请立即拨打村务热线，切勿擅自挪动。",
        ),
    },
    {
        "titles": (
            "村集体资产招租结果及合同签订事项公示",
            "村闲置房屋公开招租成交情况说明",
        ),
        "paras": (
            "经村民代表会议评议、镇经管站指导，本村集体闲置房屋（原老村部西侧两间）公开招租已完成竞价程序，现将中标人、租期、年租金及用途限制予以公示。",
            "承租方须按合同约定用途使用，不得擅自改变房屋结构；如需装修，应书面报村委会备案，并符合房屋安全鉴定要求。",
            "租金按年缴纳，首期租金于合同签订后十个工作日内缴入村集体账户；逾期将按合同条款处理。",
            "公示期内如有异议，请以书面形式向村委会或镇经管站反映，并附相关证据；公示期满无异议的，将组织正式签订合同。",
        ),
    },
    {
        "titles": (
            "防汛减灾及地质灾害隐患点巡查安排",
            "强降雨期间人员转移预案告知",
        ),
        "paras": (
            "据气象部门预报，近期多阵雨或雷阵雨天气，切坡建房户、沿河低洼户为重点关注对象，请提前检查排水沟、挡墙脚排水是否畅通。",
            "村两委已更新应急转移路线图，对孤寡老人、留守儿童家庭落实「一对一」包保责任人，转移信号以手摇报警器加微信群通知为准。",
            "请各户检查屋顶瓦片、简易棚架是否牢固，及时清理阳台花盆等易坠物；不要在河道边逗留、捕鱼。",
            "应急避难场所设在村小学操场和村委会二楼会议室，备有饮用水、方便面等基础物资，转移时请带好身份证、常用药和薄被。",
        ),
    },
    {
        "titles": (
            "秸秆禁烧与综合利用宣传告知",
            "午收期间防火及秸秆离田工作安排",
        ),
        "paras": (
            "全镇实行秸秆禁烧网格化管理，本村各田块已划定包保责任人；一经发现火点，将依法依规追溯责任，并取消相关涉农评优资格。",
            "鼓励秸秆粉碎还田、打捆离田，镇里协调了打捆队联系方式，可在微信群查看；对困难户，村委会将组织志愿者协助清运。",
            "收割机进地前请清理油箱周边油污，随车携带灭火器；麦茬地严禁小孩玩火、乱扔烟头。",
            "对确因病虫害严重需处置的病秸秆，请单独堆放并报告村委会，由镇农技人员指导无害化处理，不得私自焚烧。",
        ),
    },
    {
        "titles": (
            "广场文体设施检修及夜间照明时段调整",
            "村文化广场安全使用温馨提示",
        ),
        "paras": (
            "村委会已联系维保单位对篮球架、健身器材螺栓、焊点进行全面紧固与防锈处理，检修期间部分区域将拉警戒线，请勿擅自入内。",
            "儿童使用滑梯、秋千须有成人看护；老年人锻炼请量力而行，高血压、心脏病患者不宜剧烈器械训练。",
            "夏令时期间广场照明延长至22:30，22:30后请降低音响音量，避免影响周边学生备考与休息。",
            "如发现灯具闪烁、线路裸露等情况，请勿私自拆修，及时向网格员报修，维修人员将在48小时内到场处理。",
        ),
    },
    {
        "titles": (
            "红白事简办新办及酒席报备制度说明",
            "推进移风易俗、抵制大操大办的倡议",
        ),
        "paras": (
            "为减轻群众人情负担，村红白理事会倡导婚事新办、丧事简办，酒席规模、车队数量、礼金标准可参考镇文明办印发的倡导性标准。",
            "事主需提前向村委会报备预计桌数、搭棚位置及音响使用时间，搭棚不得占用村道有效路面，音响设备22:00前关闭。",
            "鼓励使用村文化礼堂举办仪式，场地费按村集体规定执行；如需占用公共停车位，应服从村干部统一调度。",
            "党员干部、村民代表要带头执行报备制度，对铺张浪费、攀比炫富等行为，理事会将上门劝导。",
        ),
    },
    {
        "titles": (
            "饮水工程管网冲洗及水质短暂浑浊解释",
            "农村供水保障季节性维护通知",
        ),
        "paras": (
            "为保障供水水质，水厂将按计划对支管网进行冲洗消毒，冲洗期间部分农户家中可能出现短时水质发黄、细小气泡等现象。",
            "遇到水质浑浊时，可先放水三至五分钟观察；若持续浑浊或有异味、絮状物，请停止饮用并致电供水站或村委会登记。",
            "请各户检查水表后阀门、软管是否老化渗漏，冬季低温时段对裸露管道做好保温，避免冻裂。",
            "对长期外出返乡的住户，建议先排放管道存水后再烧开饮用；蓄水池清洗将提前三天在微信群公告停水时段。",
        ),
    },
    {
        "titles": (
            "门前三包及人居环境整治迎检工作安排",
            "村庄清洁行动周活动通知",
        ),
        "paras": (
            "近期上级将开展农村人居环境暗访测评，重点查看房前屋后杂物堆放、沟渠漂浮物、公厕保洁等情况。",
            "请各户于本周内完成庭院整理，建筑垃圾、废旧农膜不得随意倾倒在河坡、林带；大件垃圾可预约镇环卫上门清运。",
            "家禽散养户请尽量圈养，避免粪便污染道路；散养区域与主干道之间应设置简易隔离。",
            "对拒不整改且影响公共通行的堆放物，村委会将组织集中清理，相关费用由责任人承担；党员户、文明户要发挥示范作用。",
        ),
    },
    {
        "titles": (
            "森林防灭火重点期严禁野外用火的通告",
            "冬至至清明期间防火令补充通知",
        ),
        "paras": (
            "当前已进入森林火险易发时段，全村范围内林地及林缘一百米内严禁烧荒、烧田埂、上坟烧纸、吸烟等一切野外用火。",
            "确因农事需要炼荒的，一律不得审批；传统祭祀鼓励鲜花代纸钱，集中焚烧点由镇里统一划定，本村不设野外集中焚烧。",
            "护林员将加密巡查频次，发现烟点立即处置并上报；对违规用火造成险情的，将依法移交公安机关处理。",
            "各户要对未成年人加强教育，禁止携带打火机、鞭炮进入山林；进山劳作请勿乱丢烟头。",
        ),
    },
    {
        "titles": (
            "水稻病虫害统防统治飞防作业安全告知",
            "农作物病虫害绿色防控示范片注意事项",
        ),
        "paras": (
            "镇农技站将组织植保无人机对集中连片的稻田开展统防统治，作业区域、日期及所用药剂种类已在镇农业微信群公告，本村涉及田块见示意图。",
            "飞防作业当天，请勿在作业区及周边放飞无人机、风筝、气球等升空物；养蜂户应提前向村委会报备，必要时临时转移蜂箱。",
            "施药后24小时内避免进入田块采摘蔬菜、捞鱼虾；露天晾晒的粮食、衣物请及时收纳入室。",
            "如对药剂过敏或有特殊养殖需要避让的，请至少提前两天书面告知村委会，以便调整作业顺序。",
        ),
    },
    {
        "titles": (
            "村务公开「四议两公开」决议事项摘要",
            "村民代表会议决议公告",
        ),
        "paras": (
            "根据《中华人民共和国村民委员会组织法》和本村章程，下列事项已经村党组织提议、两委商议、党员大会审议、村民代表会议决议通过，现予公开。",
            "决议内容包括工程项目预算调整、公益岗位聘用名单、临时救助对象评议结果等，详细表决情况可在村委会档案室查阅复印件。",
            "决议自通过之日起公示不少于五个工作日；村民如认为决议程序或内容存在问题的，可实名向镇民政或纪检监察部门反映。",
            "村委会将指定专人负责收集意见，并在下次代表会议上通报采纳情况。",
        ),
    },
    {
        "titles": (
            "高龄津贴与养老保险待遇资格认证工作安排",
            "老年人关爱服务「一件事」代办通知",
        ),
        "paras": (
            "年满80周岁及以上高龄津贴领取对象，以及城乡居民养老保险待遇领取人员，须按上级要求完成年度资格认证，逾期未认证将暂停发放，补认证后恢复并补发。",
            "可通过省政务服务平台手机端刷脸认证，或由子女协助远程认证；对卧床、失智等特殊困难老人，家属可向村委会申请上门认证登记。",
            "认证时请核对姓名、身份证号、银行卡号是否与系统一致，如有变更应先办理信息维护，避免资金打错账户。",
            "村委会将安排网格员对独居老人逐户走访提醒，集中认证日设在每月15日上午，地点在便民服务室。",
        ),
    },
]


def seasonal_sentence(d: date, rng: random.Random) -> str | None:
    """按公历月份插一句农时/季节语境，概率出现，避免每天都一样。"""
    if rng.random() > 0.55:
        return None
    m = d.month
    if m in (3, 4):
        return rng.choice(
            (
                "当前正值春耕春管关键期，请农户合理安排灌溉与施肥，不误农时。",
                "春季气温起伏大，育秧大棚注意防风保温，秧田忌深水淹灌。",
            )
        )
    if m in (5, 6):
        return rng.choice(
            (
                "临近午收，请提前检修农机、备好消防用水桶，收割现场留人看护。",
                "夏种在即，水稻浸种催芽请关注镇农技站发布的病虫情报。",
            )
        )
    if m in (7, 8):
        return rng.choice(
            (
                "高温天气田间劳作请避开正午时段，注意防暑和中暑急救。",
                "暑期未成年人下水游玩风险高，家长务必加强看护。",
            )
        )
    if m in (9, 10):
        return rng.choice(
            (
                "秋收秋种期间农用车辆增多，请遵守交通规则，农用车不违法载人。",
                "秋季天干物燥，柴草堆放远离火源和电线。",
            )
        )
    return rng.choice(
        (
            "冬季取暖注意一氧化碳中毒防范，室内使用煤炉须留通风口。",
            "临近年末，外出务工人员返乡请主动向网格员报备租住信息。",
        )
    )


def esc_sql(s: str) -> str:
    return s.replace("\\", "\\\\").replace("'", "''")


def _trim_length(text: str, low: int, high: int) -> str:
    def shrink(s: str) -> str:
        if len(s) <= high:
            return s
        cut = s[:high]
        for sep in ("。", "！", "？", "；"):
            pos = cut.rfind(sep)
            if pos >= max(40, low - 100):
                return cut[: pos + 1]
        return cut.rstrip() + "。"

    pad = (
        "具体办理流程、所需材料及窗口时间，请到村委会便民服务室当面咨询。"
        "村务公开栏与村民小组群将同步更新补充说明。"
    )
    text = shrink(text)
    if len(text) < low:
        text = shrink((text + pad)[: high + 80])
    text = shrink(text)
    return text[:high] if len(text) > high else text


def theme_index_for_day(seed: int, d: date) -> int:
    return (seed * 31 + d.day) % len(THEMES)


def body_themed(
    seed: int,
    d: date,
    low: int = 280,
    high: int = 360,
    theme_idx: int | None = None,
) -> str:
    rng = random.Random(seed)
    if theme_idx is None:
        theme_idx = theme_index_for_day(seed, d)
    theme = THEMES[theme_idx % len(THEMES)]
    titles = theme["titles"]
    paras = list(theme["paras"])

    opening = rng.choice(OPENINGS)
    rng.shuffle(paras)
    picked: list[str] = []
    total = len(opening)
    # 尽量多取同主题段落，保证成篇长度，再统一裁剪
    for p in paras:
        picked.append(p)
        total += len(p)
        if total >= low + 80:
            break
    if len(picked) < 2:
        picked = list(theme["paras"])[: min(3, len(theme["paras"]))]

    mid_extra = seasonal_sentence(d, rng)
    chunks = [opening]
    total = len(opening)
    if mid_extra and total + len(mid_extra) < high - 40:
        chunks.append(mid_extra)
        total += len(mid_extra)
    chunks.extend(picked)
    chunks.append(rng.choice(CLOSINGS))
    text = "".join(chunks)
    return _trim_length(text, low, high)


def pick_title_for_day(seed: int, ann_type: int, theme_idx: int) -> str:
    rng = random.Random(seed + 7)
    theme = THEMES[theme_idx % len(THEMES)]
    base = rng.choice(theme["titles"])
    suffix = rng.choice(("（请周知）", "", "（转发各组）", f"（{VILLAGE}）"))
    if ann_type == 2 and "公告" not in base and "通告" not in base:
        if "通知" in base:
            base = base.replace("通知", "公告", 1)
        elif rng.random() < 0.4:
            base = base + "（公告）"
    if ann_type == 3 and "公示" not in base:
        if "通知" in base:
            base = base.replace("通知", "公示", 1)
        elif "说明" in base:
            base = base.replace("说明", "公示", 1)
        else:
            base = base + "（公示稿）"
    t = (base + suffix)[:95]
    return t


# 留言：第一人称 + 具体事由；回复与类型匹配
INTERACTION_SCENARIOS: list[tuple[str, str, str, str]] = [
    # (type, 村民留言开头风格, 留言主体模板, 干部回复要点)
    (
        "consult",
        "书记您好，我是{}的村民，想咨询一下",
        "今年养老保险缴费档次调整后，我以前按最低档交的，现在能不能中途改高档？需要带哪些材料到村里办？",
        "档次变更一般在集中缴费期内办理，请携带身份证、户口簿到村委会代办窗口，由工作人员在税务端协助提交变更申请；已缴费年度不追溯调整。",
    ),
    (
        "consult",
        "打扰了，请问",
        "我家孩子在外地上大学，医保是在学校买还是在老家买更划算？两边会不会重复扣费？",
        "原则上学籍地参保便于就地报销；如已在老家参保，应先停保再在学校参保，避免重复缴费。具体可对照学校通知与医保局政策解释。",
    ),
    (
        "complaint",
        "{}路边垃圾桶这几天没人清，味道很大，夏天到了更难受。",
        "能否督促保洁公司增加清运频次？最好固定时间，我们好把垃圾袋扎好放在桶边。",
        "已联系镇环卫办督促承运方增加该点位清运频次，并更换破损桶盖；同时请各户垃圾入桶、袋口扎紧，共同维护环境卫生。",
    ),
    (
        "complaint",
        "反映个问题：",
        "村口晚上路灯有两盏不亮，老人散步看不清路，希望能尽快修一下。",
        "村两委已安排电工现场排查，属线路接头氧化导致接触不良，已更换配件并试灯正常；后续将纳入月度巡查台账。",
    ),
    (
        "suggest",
        "一点小建议：",
        "能否在村委会门口设个雨棚和几把固定座椅？等公交、办事情的老年人经常站着很累。",
        "建议已收悉，将纳入人居环境小微项目库，向上申报一事一议或公益设施维护资金，获批后组织实施；短期内先协调老年协会活动室延长开放时间。",
    ),
    (
        "consult",
        "你好，我想问",
        "独生子女父母奖励扶助今年还办吗？我父母户口刚迁回本村两个月，能不能在村里交材料？",
        "奖励扶助按户籍地申请，新迁入需满足当地规定的户籍年限等条件，具体以镇卫健办当年文件为准；可到村委会领取一次性告知单准备材料。",
    ),
    (
        "complaint",
        "{}河道边有人倒建筑垃圾，",
        "不仅影响走路，下雨还会堵涵洞，请村里管一管。",
        "已派员现场拍照取证并清理临时堆放物，同时在点位加装警示桩；镇综合执法已介入溯源，发现偷倒将依法处理，欢迎提供线索。",
    ),
    (
        "suggest",
        "建议",
        "农忙时能否协调卫生院来村部测一次血压血糖？很多老人嫌路远不愿意去镇上。",
        "已与镇卫生院公卫科沟通，拟结合慢病随访在农闲窗口期开展一次下乡义诊，时间确定后会提前在微信群和广播通知。",
    ),
]


def interaction_pair(seed: int, d: date) -> tuple[str, str, str]:
    """返回 (type, 村民正文约300字, 干部回复约150～220字)"""
    rng = random.Random(seed)
    grp = rng.choice(GROUPS)
    scen = INTERACTION_SCENARIOS[seed % len(INTERACTION_SCENARIOS)]
    itype, pre, body_tpl, reply_core = scen
    pre_f = pre.format(grp) if "{}" in pre else pre
    body_f = body_tpl.format(grp) if "{}" in body_tpl else body_tpl
    villager_text = pre_f + body_f
    # 补足到接近 300 字：加生活化细节，仍围绕同一事
    filler = (
        f"我一般在地里干活，手机信号有时不好，看到通知可能晚一点。"
        f"时间大概是{d.month}月{d.day}日前后发现的。"
        f"如果村里需要我配合签字或者指认现场，我可以抽上午空过来。"
    )
    full = villager_text + filler
    full = _trim_length(full, 260, 330)

    reply_open = rng.choice(("您好，感谢您的信任。", "您好，已收悉您反映的情况。", "感谢您对村务工作的监督。"))
    reply = reply_open + reply_core
    reply += rng.choice(
        (
            f"后续进展会在{VILLAGE}微信群通报。",
            "如有新的情况可随时补充说明。",
            "祝您生活顺利。",
        )
    )
    reply = _trim_length(reply, 140, 240)
    return itype, full, reply


FEATURE_BY_TYPE: dict[str, list[tuple[str, str]]] = {
    "scenery": [
        (f"{VILLAGE}后山茶园云海", "清明前后，沿山脊步道上行可见层层茶梯与晨雾交织，空气里带着青草与茶香。村民采茶时会互相招呼，谁家先开园、谁家需要帮工，都在这条路上说定。"),
        ("河湾湿地与白鹭", "夏季雨后河湾水位渐涨，浅滩芦苇里常能见到白鹭成群起落。村委会在岸边设置了简易护栏与警示牌，提醒游人勿惊扰鸟巢、勿下河野泳。"),
    ],
    "product": [
        (f"{VILLAGE}高山绿茶「青石芽」", "海拔与云雾造就了叶片肥厚、汤色清亮的特点。制茶师傅沿用杀青、揉捻、烘焙传统工艺，干茶条索紧结，冲泡后回甘持久，适合作为伴手礼。"),
        ("手工红薯粉丝", "选用沙壤地红薯，经洗净、粉碎、沉淀、漏粉、晾晒等多道工序，粉丝透亮耐煮，炖汤不糊汤，是本地家宴常见配菜。"),
    ],
    "culture": [
        ("正月板凳龙出灯", "每年正月初八起灯，龙身由各家板凳串联，锣鼓开路、烟花收尾，沿途设茶水点。年轻人负责抬灯脚，老人在祠堂前讲老规矩，是联结宗族情感的重要活动。"),
        ("端午包粽与送安康", "妇女们聚在文化礼堂折粽叶、填糯米、裹咸肉，小孩学着绕棉线。包好的一部分送给独居老人，一部分送到镇敬老院，图个「粽」谐音「中」的好彩头。"),
    ],
    "history": [
        (f"{VILLAGE}老祠堂与族谱修缮", "祠堂始建于清末，梁柱上的木雕仍可见当年匠人刀法。近年族谱数字化与纸质校对工作同步推进，乡贤捐资修缮屋面漏水，使之既能祭祀又可作村史展陈。"),
        ("渡口老石板路", "早年村民赶集必经渡口，石板被车辙与脚步磨得发亮。公路桥通车后渡口渐废，但几块完整石板被迁至广场边，作为村庄记忆节点供人驻足。"),
    ],
}


def feature_article(seed: int, ft: str, d: date) -> tuple[str, str]:
    rng = random.Random(seed)
    opts = FEATURE_BY_TYPE.get(ft, FEATURE_BY_TYPE["scenery"])
    title, para = opts[(seed + d.day) % len(opts)]
    extra = body_themed(seed + 888, d, low=120, high=200)
    content = para + extra
    return title[:80], _trim_length(content, 280, 360)


def affair_title_for_theme(seed: int, theme_idx: int) -> str:
    rng = random.Random(seed + 3)
    t = THEMES[theme_idx % len(THEMES)]["titles"][0]
    # 公示类口吻微调
    if rng.random() < 0.5:
        t = t.replace("通知", "公示").replace("提醒", "说明") if "公示" not in t else t
    return t[:90]


def ticket_realistic_title(seed: int, svc: str) -> str:
    m = {
        "subsidy": ("咨询耕地地力保护补贴到账时间", "种粮大户补贴申报材料是否齐全"),
        "employment": ("询问镇工业园区招工信息", "公益性岗位申请条件咨询"),
        "medical": ("慢性病门诊报销比例咨询", "异地就医备案如何手机办理"),
        "dispute": ("邻居排水沟边界争议请求调解", "宅基地滴水檐留设纠纷"),
        "other": ("咨询独生子女光荣证补办", "社保卡更换银行网点"),
    }
    rng = random.Random(seed)
    return rng.choice(m[svc])[:85]


def gen_sql() -> str:
    lines: list[str] = []
    lines.append("-- 批量演示数据：主题成篇、留言与回复配套；执行前请确保 auth 已有 id 1～4。")
    lines.append("SET NAMES utf8mb4;")
    lines.append("")

    ann_vals: list[str] = []
    int_vals: list[str] = []
    feat_vals: list[str] = []
    aff_vals: list[str] = []
    tkt_vals: list[str] = []

    types_ann = (1, 2, 3)
    types_feat = ("scenery", "product", "culture", "history")
    aff_types = ("FINANCE", "PROJECT", "POLICY", "OTHER")
    svc_types = ("subsidy", "employment", "medical", "dispute", "other")

    for i in range(DAYS):
        d = ANCHOR - timedelta(days=DAYS - 1 - i)
        seed = 10000 + i
        rng = random.Random(seed)

        pub = datetime(d.year, d.month, d.day, 8 + (i % 8), (i * 7) % 60, 0)
        pub_s = pub.strftime("%Y-%m-%d %H:%M:%S")
        audit_s = (pub + timedelta(minutes=12 + (i % 40))).strftime("%Y-%m-%d %H:%M:%S")
        create_s = (pub - timedelta(minutes=30 + (i % 20))).strftime("%Y-%m-%d %H:%M:%S")

        ann_type = types_ann[i % 3]
        theme_day = theme_index_for_day(seed, d)
        title_a = pick_title_for_day(seed, ann_type, theme_day)
        content_a = body_themed(seed, d, theme_idx=theme_day)
        is_top = 1 if i % 31 == 0 else 0
        vc = 40 + (i * 13 + seed) % 920
        ann_vals.append(
            "('{}','{}',{},{},{},'{}','{}',{},{},{},0,'{}','{}')".format(
                esc_sql(title_a),
                esc_sql(content_a),
                ann_type,
                1,
                is_top,
                pub_s,
                audit_s,
                AUTH_ADMIN,
                vc,
                AUTH_CADRE,
                create_s,
                audit_s,
            )
        )

        uid = VILLAGERS[i % 2]
        itype, icontent, ireply = interaction_pair(seed + 2000, d)
        st = (0, 1, 2, 2, 2, 3)[i % 6]
        reply = "NULL"
        reply_time = "NULL"
        reply_user = "NULL"
        sat = "NULL"
        if st == 2:
            reply = "'{}'".format(esc_sql(ireply))
            reply_time = "'{}'".format((pub + timedelta(hours=3)).strftime("%Y-%m-%d %H:%M:%S"))
            reply_user = str(AUTH_CADRE if i % 2 == 0 else AUTH_ADMIN)
            sat = str(1 + (i % 3))
        int_vals.append(
            "({uid},'{content}','{itype}',{reply},{st},{reply_time},{reply_user},{sat},0,'{ct}','{ct}')".format(
                uid=uid,
                content=esc_sql(icontent),
                itype=itype,
                reply=reply,
                st=st,
                reply_time=reply_time,
                reply_user=reply_user,
                sat=sat,
                ct=pub_s,
            )
        )

        ft = types_feat[i % 4]
        img = '["/upload/feature/auto_{:04d}_a.jpg","/upload/feature/auto_{:04d}_b.jpg"]'.format(i, i)
        ftitle, fcontent = feature_article(seed + 3000, ft, d)
        feat_vals.append(
            "('{}','{}','{}','{}',{},1,0,'{}','{}')".format(
                esc_sql(ftitle),
                esc_sql(fcontent),
                ft,
                esc_sql(img),
                50 + (i % 120),
                create_s,
                pub_s,
            )
        )

        at = aff_types[i % 4]
        if at == "FINANCE":
            amt_sql = "{:.2f}".format(8000 + (i * 137) % 200000 + rng.random() * 100)
        else:
            amt_sql = "NULL"
        att = "JSON_ARRAY('/upload/management/affair_{:04d}.pdf')".format(i)
        aff_title = affair_title_for_theme(seed + 4001, theme_day)
        summary = body_themed(seed + 4002, d, low=70, high=110, theme_idx=theme_day)
        plain_aff = body_themed(seed + 4100, d, theme_idx=theme_day)
        parts = [s.strip() for s in plain_aff.split("。") if s.strip()]
        aff_body = "".join(f"<p>{p}。</p>" for p in parts)
        aff_vals.append(
            "('{}','{}','{}','{}',{},{},2,1,'{}','{}',{},{},0,'{}','{}')".format(
                at,
                esc_sql(aff_title),
                esc_sql(summary),
                esc_sql(aff_body),
                amt_sql,
                att,
                audit_s,
                pub_s,
                10 + (i * 17) % 800,
                AUTH_CADRE,
                create_s,
                pub_s,
            )
        )

        st_t = (0, 1, 2)[i % 3]
        handler = "NULL"
        hnote = "NULL"
        ht = "NULL"
        if st_t >= 1:
            handler = str(AUTH_CADRE)
            svc = svc_types[i % 5]
            hnote = "'{}'".format(
                esc_sql(
                    "经电话与当事人核实情况，已按程序告知所需材料清单，并约定复查时间。"
                    if st_t == 1
                    else f"已办结：诉求涉及「{ticket_realistic_title(seed, svc)}」类事项，按规定流转至镇对口部门并反馈结果，当事人表示理解。"
                )
            )
            ht = "'{}'".format((pub + timedelta(hours=5)).strftime("%Y-%m-%d %H:%M:%S"))
        phone = "138{:08d}".format(10000000 + (i * 7919) % 89999999)[:11]
        svc = svc_types[i % 5]
        tkt_title = ticket_realistic_title(seed + 800, svc)
        tkt_detail = body_themed(seed + 7000, d, low=200, high=300)
        tkt_vals.append(
            "('{}','{}','{}','{}',JSON_ARRAY(),{},{},{},{},{},0,'{}','{}')".format(
                svc,
                esc_sql(tkt_title),
                esc_sql(tkt_detail),
                phone,
                st_t,
                uid,
                handler,
                hnote,
                ht,
                create_s,
                pub_s,
            )
        )

    def dump_insert(table: str, cols: str, vals: list[str]) -> None:
        lines.append(f"INSERT INTO `{table}` ({cols}) VALUES")
        lines.append(",\n".join(vals) + ";")
        lines.append("")

    dump_insert(
        "announcement",
        "`title`,`content`,`type`,`status`,`is_top`,`publish_time`,`audit_time`,`audit_user`,`view_count`,`create_user`,`deleted`,`create_time`,`update_time`",
        ann_vals,
    )
    dump_insert(
        "interaction",
        "`user_id`,`content`,`type`,`reply`,`status`,`reply_time`,`reply_user`,`satisfaction`,`deleted`,`create_time`,`update_time`",
        int_vals,
    )
    dump_insert(
        "feature",
        "`title`,`content`,`type`,`images`,`sort`,`status`,`deleted`,`create_time`,`update_time`",
        feat_vals,
    )
    dump_insert(
        "village_affair",
        "`affair_type`,`title`,`summary`,`content`,`amount`,`attachments`,`status`,`audit_user_id`,`audit_time`,`publish_time`,`view_count`,`create_user`,`deleted`,`create_time`,`update_time`",
        aff_vals,
    )
    dump_insert(
        "village_service_ticket",
        "`service_type`,`title`,`detail`,`contact_phone`,`attachments`,`status`,`applicant_id`,`handler_id`,`handle_note`,`handle_time`,`deleted`,`create_time`,`update_time`",
        tkt_vals,
    )

    return "\n".join(lines)


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    sql = gen_sql()
    OUT.write_text(sql, encoding="utf-8")
    print(f"Wrote {OUT} ({len(sql)} bytes)")


if __name__ == "__main__":
    main()
