# -*- coding: utf-8 -*-
"""
智能导诊 Agent 工具集
包含科室推荐、预约挂号、医生查询、候诊时间等工具
"""

from datetime import datetime, timedelta
import random

# ── 模拟数据库 ─────────────────────────────────────────────
DEPARTMENTS = {
    "内科": {
        "id": "NEI",
        "description": "诊治内脏器官疾病，包括心血管、呼吸、消化、内分泌等",
        "symptoms": ["发烧", "咳嗽", "胸闷", "心悸", "腹痛", "腹泻", "恶心", "呕吐", "乏力", "头晕"],
        "floor": "2楼",
        "room": "201-210诊室",
    },
    "外科": {
        "id": "WAI",
        "description": "诊治需要手术或外科处置的疾病",
        "symptoms": ["外伤", "骨折", "肿块", "阑尾炎", "疝气", "痔疮", "伤口"],
        "floor": "3楼",
        "room": "301-308诊室",
    },
    "神经科": {
        "id": "SHEN",
        "description": "诊治神经系统疾病，包括头痛、中风、癫痫、帕金森等",
        "symptoms": ["头痛", "头晕", "肢体麻木", "视力模糊", "记忆力下降", "失眠", "癫痫", "中风"],
        "floor": "4楼",
        "room": "401-406诊室",
    },
    "骨科": {
        "id": "GU",
        "description": "诊治骨骼、关节、肌肉及软组织疾病",
        "symptoms": ["关节痛", "腰痛", "颈椎痛", "骨折", "韧带损伤", "肩膀痛", "膝盖痛"],
        "floor": "3楼",
        "room": "310-316诊室",
    },
    "皮肤科": {
        "id": "PI",
        "description": "诊治皮肤、毛发、指甲及性病",
        "symptoms": ["皮疹", "瘙痒", "湿疹", "荨麻疹", "痤疮", "脱发", "癣", "皮肤过敏"],
        "floor": "2楼",
        "room": "220-224诊室",
    },
    "眼科": {
        "id": "YAN",
        "description": "诊治眼部疾病",
        "symptoms": ["视力下降", "眼睛痒", "眼睛红", "眼痛", "流泪", "看东西模糊", "白内障"],
        "floor": "5楼",
        "room": "501-506诊室",
    },
    "耳鼻喉科": {
        "id": "ENT",
        "description": "诊治耳、鼻、喉及颈部疾病",
        "symptoms": ["耳鸣", "听力下降", "鼻塞", "流鼻涕", "鼻出血", "咽喉痛", "扁桃体炎", "打鼾"],
        "floor": "5楼",
        "room": "510-516诊室",
    },
    "妇科": {
        "id": "FU",
        "description": "诊治女性生殖系统疾病",
        "symptoms": ["月经不调", "痛经", "白带异常", "下腹痛", "阴道炎", "宫颈炎"],
        "floor": "6楼",
        "room": "601-608诊室",
    },
    "儿科": {
        "id": "ER",
        "description": "诊治14岁以下儿童疾病",
        "symptoms": ["儿童发烧", "儿童咳嗽", "儿童腹泻", "儿童生长发育", "儿童过敏"],
        "floor": "1楼",
        "room": "101-108诊室",
    },
    "急诊科": {
        "id": "JI",
        "description": "处理各种急危重症",
        "symptoms": ["急性胸痛", "呼吸困难", "意识障碍", "严重外伤", "高烧不退", "急性腹痛", "中毒"],
        "floor": "1楼",
        "room": "急诊大厅",
    },
}

DOCTORS = {
    "NEI": [
        {"name": "医生A", "title": "主任医师", "specialty": "心血管疾病", "available_slots": 5},
        {"name": "医生B", "title": "副主任医师", "specialty": "消化系统疾病", "available_slots": 8},
        {"name": "医生C", "title": "主治医师", "specialty": "内分泌疾病", "available_slots": 10},
    ],
    "WAI": [
        {"name": "医生A", "title": "主任医师", "specialty": "普通外科", "available_slots": 4},
        {"name": "医生B", "title": "副主任医师", "specialty": "肝胆外科", "available_slots": 6},
    ],
    "SHEN": [
        {"name": "医生A", "title": "主任医师", "specialty": "脑血管病", "available_slots": 3},
        {"name": "医生B", "title": "副主任医师", "specialty": "头痛眩晕", "available_slots": 7},
    ],
    "GU": [
        {"name": "医生A", "title": "主任医师", "specialty": "脊柱外科", "available_slots": 4},
        {"name": "医生B", "title": "副主任医师", "specialty": "关节外科", "available_slots": 6},
    ],
    "PI": [
        {"name": "医生A", "title": "主任医师", "specialty": "皮肤过敏", "available_slots": 6},
        {"name": "医生B", "title": "主治医师", "specialty": "皮肤感染", "available_slots": 9},
    ],
    "YAN": [
        {"name": "医生A", "title": "主任医师", "specialty": "白内障手术", "available_slots": 4},
        {"name": "医生B", "title": "副主任医师", "specialty": "屈光矫正", "available_slots": 7},
    ],
    "ENT": [
        {"name": "医生A", "title": "主任医师", "specialty": "鼻部疾病", "available_slots": 5},
        {"name": "医生B", "title": "副主任医师", "specialty": "耳部疾病", "available_slots": 8},
    ],
    "FU": [
        {"name": "医生A", "title": "主任医师", "specialty": "妇科肿瘤", "available_slots": 4},
        {"name": "医生B", "title": "副主任医师", "specialty": "月经病", "available_slots": 7},
    ],
    "ER": [
        {"name": "医生A", "title": "主任医师", "specialty": "儿童内科", "available_slots": 6},
        {"name": "医生B", "title": "副主任医师", "specialty": "儿童感染", "available_slots": 9},
    ],
    "JI": [
        {"name": "医生A", "title": "主治医师", "specialty": "急危重症", "available_slots": 999},
    ],
}


# ── Tool 实现函数 ──────────────────────────────────────────
def recommend_department(symptoms: list[str], patient_age: int | None = None, patient_gender: str | None = None) -> dict:
    """
    根据症状、年龄、性别智能推荐科室
    """
    symptoms_lower = [s.strip() for s in symptoms]

    def _doctors(dept_name):
        dept_id = DEPARTMENTS[dept_name]["id"]
        return [
            {"name": d["name"], "title": d["title"],
             "specialty": d["specialty"], "available_slots": d["available_slots"]}
            for d in DOCTORS.get(dept_id, [])
        ]

    # 急诊优先判断
    emergency_keywords = ["急性胸痛", "呼吸困难", "意识障碍", "严重外伤", "高烧不退", "中毒", "昏迷", "大出血"]
    for s in symptoms_lower:
        for kw in emergency_keywords:
            if kw in s or s in kw:
                dept = DEPARTMENTS["急诊科"]
                return {
                    "recommended_departments": [
                        {
                            "name": "急诊科",
                            "match_score": 100,
                            "reason": f"您描述的症状'{s}'属于急危重症，请立即前往急诊科就诊！",
                            "location": f"{dept['floor']} {dept['room']}",
                            "is_emergency": True,
                            "doctors": _doctors("急诊科"),
                        }
                    ],
                    "tip": "请立即就医，不要延误！"
                }

    # 儿科优先（年龄判断）
    if patient_age and patient_age <= 14:
        dept = DEPARTMENTS["儿科"]
        return {
            "recommended_departments": [
                {
                    "name": "儿科",
                    "match_score": 95,
                    "reason": f"患者年龄{patient_age}岁，属于儿童，建议优先就诊儿科",
                    "location": f"{dept['floor']} {dept['room']}",
                    "is_emergency": False,
                    "doctors": _doctors("儿科"),
                }
            ],
            "tip": "儿科专为14岁以下儿童提供专业诊疗服务"
        }

    # 妇科（性别判断）
    if patient_gender == "女":
        gynecology_symptoms = ["月经", "痛经", "白带", "阴道", "宫颈", "卵巢"]
        for s in symptoms_lower:
            for kw in gynecology_symptoms:
                if kw in s:
                    dept = DEPARTMENTS["妇科"]
                    return {
                        "recommended_departments": [
                            {
                                "name": "妇科",
                                "match_score": 92,
                                "reason": f"症状'{s}'与女性生殖系统相关，建议就诊妇科",
                                "location": f"{dept['floor']} {dept['room']}",
                                "is_emergency": False,
                                "doctors": _doctors("妇科"),
                            }
                        ],
                        "tip": "妇科专为女性提供专业诊疗"
                    }

    # 症状匹配评分
    scores = {}
    for dept_name, dept_info in DEPARTMENTS.items():
        if dept_name == "急诊科":
            continue
        score = 0
        matched_symptoms = []
        for symptom in symptoms_lower:
            for dept_symptom in dept_info["symptoms"]:
                if symptom in dept_symptom or dept_symptom in symptom:
                    score += 20
                    matched_symptoms.append(symptom)
                    break
        if score > 0:
            scores[dept_name] = {"score": min(score, 95), "matched": matched_symptoms}

    def _build_dept_item(dept_name, match_score, reason, is_emergency=False):
        dept = DEPARTMENTS[dept_name]
        doctors = DOCTORS.get(dept["id"], [])
        return {
            "name": dept_name,
            "match_score": match_score,
            "reason": reason,
            "location": f"{dept['floor']} {dept['room']}",
            "is_emergency": is_emergency,
            "doctors": [
                {
                    "name": d["name"],
                    "title": d["title"],
                    "specialty": d["specialty"],
                    "available_slots": d["available_slots"],
                }
                for d in doctors
            ],
        }

    if not scores:
        return {
            "recommended_departments": [
                _build_dept_item("内科", 60, "根据您的描述，建议先到内科进行初步检查")
            ],
            "tip": "如症状持续加重，请及时告知医生"
        }

    sorted_depts = sorted(scores.items(), key=lambda x: x[1]["score"], reverse=True)[:2]
    result = []
    for dept_name, info in sorted_depts:
        result.append(_build_dept_item(
            dept_name,
            info["score"],
            f"您描述的症状'{', '.join(info['matched'])}'与{dept_name}诊治范围高度匹配",
        ))

    return {
        "recommended_departments": result,
        "tip": "以上为AI推荐，最终诊断请以医生意见为准"
    }


def get_department_info(department_name: str) -> dict:
    """
    获取科室详情：位置、医生、候诊情况
    """
    dept = DEPARTMENTS.get(department_name)
    if not dept:
        return {"error": f"未找到科室'{department_name}'，请确认科室名称"}

    dept_id = dept["id"]
    doctors = DOCTORS.get(dept_id, [])
    total_slots = sum(d["available_slots"] for d in doctors)
    wait_time = max(5, (50 - total_slots) * 3 + random.randint(-5, 10))

    return {
        "department": department_name,
        "description": dept["description"],
        "location": f"{dept['floor']} {dept['room']}",
        "doctors": [
            {
                "name": d["name"],
                "title": d["title"],
                "specialty": d["specialty"],
                "available_slots": d["available_slots"],
            }
            for d in doctors
        ],
        "estimated_wait_minutes": wait_time,
        "total_available_slots": total_slots,
        "open_hours": "周一至周五 08:00-17:30，周六 08:00-12:00",
    }


def book_appointment(
    department_name: str,
    doctor_name: str,
    patient_name: str,
    patient_phone: str,
    appointment_date: str,
    patient_id_last4: str,
) -> dict:
    """
    预约挂号
    """
    dept = DEPARTMENTS.get(department_name)
    if not dept:
        return {"success": False, "error": f"科室'{department_name}'不存在"}

    dept_id = dept["id"]
    doctors = DOCTORS.get(dept_id, [])
    doctor = next((d for d in doctors if d["name"] == doctor_name), None)

    if not doctor:
        return {"success": False, "error": f"未找到医生'{doctor_name}'，请重新选择"}

    if doctor["available_slots"] <= 0:
        return {"success": False, "error": f"{doctor_name}医生今日号源已满，请选择其他医生或改约明日"}

    # 生成预约号
    appt_no = f"RC{datetime.now().strftime('%Y%m%d')}{random.randint(1000, 9999)}"
    queue_no = random.randint(10, 50)

    return {
        "success": True,
        "appointment": {
            "appointment_no": appt_no,
            "queue_number": queue_no,
            "patient_name": patient_name,
            "department": department_name,
            "doctor": f"{doctor['title']} {doctor_name}",
            "date": appointment_date,
            "location": f"{dept['floor']} {dept['room']}",
            "reminder": [
                f"请于{appointment_date}上午7:30前到{dept['floor']}导诊台报到",
                "携带身份证及医保卡",
                "提前15分钟到达候诊区",
                f"您的排队号为：{queue_no}号",
            ],
            "cancel_tip": "如需取消，请提前2小时致电：0516-12345678",
        },
    }


def check_queue_status(department_name: str) -> dict:
    """
    查询当前候诊队列状态
    """
    dept = DEPARTMENTS.get(department_name)
    if not dept:
        return {"error": f"科室'{department_name}'不存在"}

    current_calling = random.randint(1, 20)
    total_waiting = random.randint(5, 35)
    wait_minutes = total_waiting * random.randint(3, 6)

    return {
        "department": department_name,
        "location": f"{dept['floor']} {dept['room']}",
        "current_calling_number": current_calling,
        "total_waiting": total_waiting,
        "estimated_wait_minutes": wait_minutes,
        "status": "拥挤" if total_waiting > 25 else ("适中" if total_waiting > 10 else "较少"),
        "updated_at": datetime.now().strftime("%H:%M"),
    }


def get_exam_preparation(exam_type: str) -> dict:
    """
    获取检查前注意事项
    """
    preparations = {
        "血液检查": {
            "exam": "血液检查（抽血化验）",
            "requirements": [
                "空腹8-12小时，检查前一天晚上22点后禁食",
                "可少量饮水，但不能喝果汁、牛奶等含糖饮料",
                "保持正常作息，避免剧烈运动",
                "告知医生正在服用的药物",
            ],
            "duration": "约5-10分钟",
            "result_time": "当天或次日出结果",
        },
        "CT": {
            "exam": "CT检查",
            "requirements": [
                "腹部CT需空腹4-6小时",
                "去除金属物品（手表、皮带、首饰等）",
                "增强CT需确认无碘过敏史",
                "肾功能不全者需提前告知",
            ],
            "duration": "约15-30分钟",
            "result_time": "当天出结果",
        },
        "胃镜": {
            "exam": "胃镜检查",
            "requirements": [
                "检查前一天禁食8小时以上",
                "检查当天早晨禁饮",
                "检查前一天禁止吸烟饮酒",
                "告知有无高血压、心脏病、青光眼等病史",
                "无痛胃镜需有家属陪同",
            ],
            "duration": "约15-30分钟",
            "result_time": "检查后即时出结果",
        },
        "心电图": {
            "exam": "心电图检查",
            "requirements": [
                "检查前静坐休息5分钟",
                "保持放松，平稳呼吸",
                "避免在检查前剧烈运动",
                "皮肤保持干燥清洁",
            ],
            "duration": "约5分钟",
            "result_time": "即时出结果",
        },
        "B超": {
            "exam": "B超（超声检查）",
            "requirements": [
                "腹部B超需空腹6-8小时",
                "膀胱B超需憋尿（提前饮水500-800ml）",
                "妇科B超建议适度憋尿",
                "体表B超无需特殊准备",
            ],
            "duration": "约10-20分钟",
            "result_time": "检查后即时出结果",
        },
    }

    # 模糊匹配
    for key, val in preparations.items():
        if key in exam_type or exam_type in key:
            return val

    return {
        "exam": exam_type,
        "requirements": ["请到相关科室就诊后，由医生开具检查单，护士会告知具体注意事项"],
        "duration": "请咨询检查科室",
        "result_time": "请咨询检查科室",
    }


# ── Tool 定义（OpenAI / Ollama 兼容格式）────────────────────
TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "recommend_department",
            "description": (
                "根据患者描述的症状、年龄、性别智能推荐最合适的就诊科室。"
                "当患者描述身体不适、症状时调用此工具。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "symptoms": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "患者描述的症状列表，例如：['头痛', '发烧', '咳嗽']",
                    },
                    "patient_age": {
                        "type": "integer",
                        "description": "患者年龄（可选）",
                    },
                    "patient_gender": {
                        "type": "string",
                        "enum": ["男", "女"],
                        "description": "患者性别（可选）",
                    },
                },
                "required": ["symptoms"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_department_info",
            "description": (
                "获取指定科室的详细信息，包括位置、坐诊医生、预计等待时间。"
                "当患者询问某科室的具体情况时调用。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "department_name": {
                        "type": "string",
                        "description": "科室名称，例如：内科、外科、骨科",
                    }
                },
                "required": ["department_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "book_appointment",
            "description": (
                "为患者预约挂号。需要确认科室、医生、就诊日期和患者信息后调用。"
                "调用前必须已收集：科室名、医生姓名、患者姓名、手机号、就诊日期、身份证后4位。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "department_name": {"type": "string", "description": "科室名称"},
                    "doctor_name": {"type": "string", "description": "医生姓名"},
                    "patient_name": {"type": "string", "description": "患者姓名"},
                    "patient_phone": {"type": "string", "description": "联系电话"},
                    "appointment_date": {"type": "string", "description": "就诊日期，格式：YYYY-MM-DD"},
                    "patient_id_last4": {"type": "string", "description": "身份证后4位"},
                },
                "required": [
                    "department_name",
                    "doctor_name",
                    "patient_name",
                    "patient_phone",
                    "appointment_date",
                    "patient_id_last4",
                ],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "check_queue_status",
            "description": "查询当前科室候诊排队状态和预计等待时间。",
            "parameters": {
                "type": "object",
                "properties": {
                    "department_name": {"type": "string", "description": "科室名称"}
                },
                "required": ["department_name"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_exam_preparation",
            "description": (
                "获取各类医学检查的注意事项和准备要求。"
                "当患者询问做某项检查需要注意什么时调用。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "exam_type": {
                        "type": "string",
                        "description": "检查项目名称，例如：血液检查、CT、胃镜、心电图、B超",
                    }
                },
                "required": ["exam_type"],
            },
        },
    },
]

# ── 工具路由 ──────────────────────────────────────────────
TOOL_FUNCTIONS = {
    "recommend_department": recommend_department,
    "get_department_info": get_department_info,
    "book_appointment": book_appointment,
    "check_queue_status": check_queue_status,
    "get_exam_preparation": get_exam_preparation,
}
