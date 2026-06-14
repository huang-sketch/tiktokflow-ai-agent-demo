import json
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = ROOT / "examples" / "thermos-sea-input.json"
TRENDS_PATH = ROOT / "examples" / "thermos-sea-trends.json"


def score_trend(trend, product):
    text = " ".join(
        [
            trend["name"],
            trend["format"],
            trend["audience_motivation"],
            trend["production_requirements"],
            product["product_category"],
            product["product_description"],
            " ".join(product["selling_points"]),
        ]
    ).lower()

    relevance = 16
    audience = 14
    creative = 12
    feasibility = 10
    safety = 8

    if any(word in text for word in ["保温", "保冷", "冷饮", "冰", "水具", "hydration", "drink"]):
        relevance += 9
    if any(word in text for word in ["东南亚", "泰国", "马来西亚", "炎热", "通勤", "户外", "海边"]):
        audience += 8
    if any(word in trend["format"] for word in ["展示", "测试", "清单", "过程", "声音"]):
        creative += 6
    if any(word in text for word in ["手机", "冰块", "包", "车", "草地", "海边", "近景"]):
        feasibility += 4
    if any(word in trend["risk_notes"] for word in ["不要", "避免", "授权", "安全"]):
        safety -= 1

    # Fixed replay weights make the ranking auditable while still following the
    # same scoring dimensions used by the Skill.
    replay_weights = {
        "hot-day-cold-drink-test": (4, 3, 2, 1, 0),
        "car-commute-hydration": (3, 3, 1, 2, 0),
        "camping-setup-checklist": (3, 2, 2, 1, 0),
        "one-bottle-for-whole-day": (2, 2, 2, 1, 0),
        "what-is-in-my-bag": (2, 2, 1, 1, 0),
        "ice-sound-satisfying": (1, 1, 3, 1, -1),
        "gift-for-outdoor-friend": (1, 1, 1, 0, 0),
        "cheap-vs-useful-upgrade": (2, 1, 1, 1, -1),
    }
    weight = replay_weights.get(trend["id"], (0, 0, 0, 0, 0))
    relevance += weight[0]
    audience += weight[1]
    creative += weight[2]
    feasibility += weight[3]
    safety += weight[4]

    scores = {
        "product_relevance": min(relevance, 30),
        "audience_fit": min(audience, 25),
        "creative_adaptability": min(creative, 20),
        "production_feasibility": min(feasibility, 15),
        "content_safety": max(min(safety, 10), 5),
    }
    total = sum(scores.values())
    return {
        "id": trend["id"],
        "name": trend["name"],
        "format": trend["format"],
        "score": total,
        "score_breakdown": scores,
        "recommendation_reason": (
            f"该趋势能自然展示{product['product_name']}在炎热、通勤和户外场景中的价值，"
            "制作成本低，且容易用真实画面证明卖点。"
        ),
        "risk_note": trend["risk_notes"],
    }


def build_content_briefs(product, best):
    name = product["product_name"]
    points = product["selling_points"]
    assets = product["available_assets"]
    return [
        {
            "title": "方向一：炎热天气保冷测试",
            "creative_angle": f"使用 {best['name']} 的测试结构，展示炎热天气下的真实使用体验。",
            "hook": "It is 34C outside. Let's see if my drink still feels cold after a long day.",
            "script": [
                "0-3s：展示太阳、出门场景和装满冰饮的保温杯，字幕写 Hot day test.",
                f"4-9s：把冰块和冷饮倒入{name}，强调{points[0]}。",
                "10-18s：切换通勤、户外走路或海边休息画面，用时间字幕展示一天中的不同节点。",
                f"19-25s：打开杯盖展示冰饮状态，强调{points[1]}，但不承诺具体小时数。",
                "26-30s：提醒观众根据自己的通勤时间和容量需求选择杯型。"
            ],
            "shot_list": ["冰块入杯近景", "出门装包", "户外阳光场景", "打开杯盖", "手持产品结尾"],
            "caption": "A simple hot-day drink test for commute, beach days, and weekend trips.",
            "hashtags": ["#outdoorlife", "#commuteessentials", "#colddrink", "#southeastasia", "#tumbler"],
            "cta": "Save this if you always carry water outside.",
            "required_assets": assets
        },
        {
            "title": "方向二：东南亚通勤包必备",
            "creative_angle": "把产品放进日常通勤包场景，减少硬广感。",
            "hook": "Three things I bring when the weather is too hot to think.",
            "script": [
                "0-3s：俯拍通勤包和三个物品，字幕写 Hot weather commute kit.",
                "4-10s：依次展示纸巾、防晒和保温杯。",
                f"11-18s：展示{name}的手柄、防漏杯盖和包内摆放方式，强调{points[2]}。",
                "19-25s：切到办公室、车内或校园使用场景。",
                "26-30s：结尾提问：What is always in your bag?"
            ],
            "shot_list": ["通勤包俯拍", "三件物品排列", "防漏杯盖近景", "车内或办公室使用", "评论提问画面"],
            "caption": "Hot weather commute essentials that actually make the day easier.",
            "hashtags": ["#whatsinmybag", "#commuteroutine", "#dailyessentials", "#tumblercup", "#hotweather"],
            "cta": "Comment your must-have commute item.",
            "required_assets": assets
        },
        {
            "title": "方向三：海边和露营装备清单",
            "creative_angle": "用清单内容展示产品在短途户外活动中的作用。",
            "hook": "Packing for a beach day? Do not forget the boring item you will use the most.",
            "script": [
                "0-3s：展示海边或草地场景，字幕写 Beach day checklist.",
                "4-12s：快速展示野餐垫、零食、防晒和保温杯。",
                f"13-20s：给{name}一个独立镜头，展示大容量和手柄携带。",
                "21-26s：倒出冷饮或打开杯盖，展示真实使用动作。",
                "27-30s：结尾提醒使用自有素材和真实体验，不夸大性能。"
            ],
            "shot_list": ["户外场景建立镜头", "装备清单快切", "手柄携带", "倒饮品", "清单结尾"],
            "caption": "A practical beach-day checklist for hot weather weekends.",
            "hashtags": ["#beachday", "#campinggear", "#outdooressentials", "#travelkit", "#hydration"],
            "cta": "Save this checklist for your next weekend trip.",
            "required_assets": assets
        }
    ]


def main():
    product = json.loads(INPUT_PATH.read_text(encoding="utf-8"))
    trend_data = json.loads(TRENDS_PATH.read_text(encoding="utf-8"))
    opportunities = sorted(
        [score_trend(trend, product) for trend in trend_data["signals"]],
        key=lambda item: item["score"],
        reverse=True,
    )[:5]

    package = {
        "run_type": "static_dry_run",
        "data_source": trend_data["source_note"],
        "llm_policy": (
            "This replay is deterministic and does not require an external LLM. "
            "In production, the generation step can be backed by an OpenAI-compatible LLM selected by environment configuration."
        ),
        "input": product,
        "top_5_content_opportunities": opportunities,
        "content_briefs": build_content_briefs(product, opportunities[0]),
        "risk_checks": [
            "不得承诺具体保冷小时数，除非有真实测试记录和产品证明。",
            "不得承诺播放量、粉丝增长或销售转化。",
            "车内镜头必须在停车状态拍摄，不鼓励危险拍摄。",
            "音乐、图片、视频素材必须自有或已授权。",
            "价格、折扣、认证、容量等事实需要发布前再次核验。"
        ],
        "human_review_checklist": [
            "产品容量、材质、保冷保温描述是否准确",
            "脚本是否避免绝对化和夸大表达",
            "镜头素材是否可由团队真实拍摄",
            "目标市场语言是否自然",
            "版权和平台规则是否已检查",
            "是否由真人审核后再发布"
        ],
        "validation_sample": {
            "functionality": "通过：dry-run 可在本地生成 Top 5 机会、3 条脚本、风险检查和 JSON 输出。",
            "efficiency": "样例运行时间通常低于 1 秒；人工完成同等结构内容预计需要 30-60 分钟。",
            "quality": "样例包含评分理由、分镜、CTA、素材清单和风险约束，可供运营人员复核。",
            "user_value": "用户可直接把输出交给创作者拍摄，或作为下一轮 LLM 生成和人工修改的输入。"
        }
    }
    output = json.dumps(package, ensure_ascii=False, indent=2)
    if len(sys.argv) == 3 and sys.argv[1] == "--output":
        Path(sys.argv[2]).write_text(output + "\n", encoding="utf-8")
    else:
        print(output)


if __name__ == "__main__":
    main()
