# SPDX-License-Identifier: MIT
# Copyright (c) 2025-2026 Michael Thomason

"""Canonical display labels and their Chinese and Spanish glosses.

The Jekyll templates read the generated ``docs/_data/labels.yml``. The docs
generator uses the same module for the localized reference tables, so a model
or verdict is glossed the same way everywhere. English labels are canonical:
the gloss never replaces the enum's public value.
"""

from typing import Final, TypedDict


class LocaleLabels(TypedDict):
	"""Display glosses for one locale."""

	open: str
	close: str
	models: dict[str, str]
	types: dict[str, str]
	verdicts: dict[str, str]
	cores: dict[str, str]


# Contested-term notes for reviewers:
# - nishkama karma is glossed 无欲业 (action without craving); no single
#   Chinese rendering is standard for the compound.
# - dharma / svadharma are rendered 达摩 / 自法 rather than 法, because 法
#   also translates "norm" and "phenomenon" in Buddhist and Daoist contexts.
# - wuwei and ziran use their settled Chinese forms 无为 and 自然 in the
#   display gloss, though the Spanish keeps the transliterations.
# - "capabilities" follows 可行能力, the usual Chinese rendering of
#   Nussbaum's approach, rather than the broader 能力.
# - "bad faith" is glossed 自欺 with the English term retained in the
#   meaning column so the Sartrean term stays identifiable.
# These are display glosses only; the canonical English value is unchanged.

LABELS: Final[dict[str, LocaleLabels]] = {
	"en-US": {
		"open": " (",
		"close": ")",
		"models": {},
		"types": {},
		"verdicts": {},
		"cores": {},
	},
	"zh-CN": {
		"open": "（",
		"close": "）",
		"models": {
			"Kantian": "康德式",
			"Utilitarian": "功利主义",
			"Aristotelian": "亚里士多德式",
			"Contractualist": "契约主义",
			"Rossian": "罗斯式",
			"Nietzschean": "尼采式",
			"Ethics of Care": "关怀伦理",
			"Rawlsian justice as fairness": "罗尔斯式作为公平的正义",
			"Buddhist": "佛教",
			"Confucian": "儒家",
			"Mohist": "墨家",
			"Natural Law": "自然法",
			"Stoic": "斯多亚",
			"Ubuntu": "乌班图",
			"Divine Command (Adams)": "神命论（亚当斯）",
			"Existentialist (Beauvoir/Sartre)": "存在主义（波伏娃/萨特）",
			"Islamic (Ashʿarī)": "伊斯兰（艾什尔里派）",
			"Jewish (Maimonidean)": "犹太（迈蒙尼德式）",
			"Bhagavad Gītā (Nishkama Karma)": "《薄伽梵歌》（无欲业）",
			"Jain (Ahimsa)": "耆那教（不害）",
			"Daoist (Wuwei/Ziran)": "道家（无为/自然）",
			"Pragmatist (Dewey)": "实用主义（杜威）",
			"Capabilities (Nussbaum)": "可行能力（努斯鲍姆）",
			"Rights (Hohfeldian)": "权利（霍菲尔德式）",
			"Discourse Ethics (Habermas)": "商谈伦理（哈贝马斯）",
			"Sentimentalism (Humean)": "情感主义（休谟式）",
			"Environmental (Leopold)": "环境伦理（利奥波德）",
			"Epicurean": "伊壁鸠鲁式",
			"Rawlsian": "罗尔斯式",
		},
		"types": {
			"KantianMoralVerdict": "康德式",
			"UtilitarianMoralValue": "功利主义",
			"AristotelianCharacterState": "亚里士多德式品格状态",
			"ContractualistMoralValue": "契约主义",
			"RossianMoralVerdict": "罗斯式",
			"NietzscheanValuation": "尼采式价值诊断",
			"CareMoralValue": "关怀伦理",
			"RawlsianInstitutionalVerdict": "罗尔斯式",
			"BuddhistMoralValue": "佛教",
			"ConfucianMoralValue": "儒家",
			"MohistMoralValue": "墨家",
			"NaturalLawMoralValue": "自然法",
			"StoicMoralValue": "斯多亚",
			"UbuntuMoralValue": "乌班图",
			"DivineCommandMoralValue": "神命论",
			"ExistentialistMoralValue": "存在主义",
			"IslamicMoralValue": "伊斯兰（艾什尔里派）",
			"MaimonideanMoralValue": "迈蒙尼德式",
			"BhagavadGitaMoralValue": "《薄伽梵歌》",
			"JainMoralValue": "耆那教",
			"DaoistMoralValue": "道家",
			"PragmatistMoralValue": "实用主义",
			"CapabilitiesMoralValue": "可行能力",
			"RightsMoralValue": "霍菲尔德式权利",
			"DiscourseMoralValue": "商谈伦理",
			"SentimentalistMoralValue": "休谟式情感主义",
			"EnvironmentalMoralValue": "环境伦理",
			"EpicureanMoralValue": "伊壁鸠鲁式",
			"RossianMoralValue": "罗斯式",
			"AristotelianMoralValue": "亚里士多德式",
			"NietzscheanMoralValue": "尼采式",
			"RawlsianMoralValue": "罗尔斯式",
			"KantianMoralValue": "康德式",
		},
		"verdicts": {
			"Permissible": "可允许",
			"Impermissible": "不可允许",
			"Virtuous": "有德",
			"Vicious": "恶",
			"Continent": "自制",
			"Incontinent": "不节制",
			"Caring": "关怀",
			"Uncaring": "不关怀",
			"Neutral": "中性",
			"Just": "正义",
			"Unjust": "不正义",
			"Conflicting": "冲突",
			"Master Good": "主人之善",
			"Master Bad": "主人之恶",
			"Slave Good": "奴隶之善",
			"Slave Bad": "奴隶之恶",
			"Skillful": "善巧",
			"Mixed": "混合",
			"Unskillful": "不善巧",
			"Impermissible Perfect Duty": "违反完全义务",
			"Impermissible Imperfect Duty": "违反不完全义务",
			"Obligatory From Duty": "出于义务的应做",
			"Obligatory Without Moral Worth": "无道德价值的应做",
			"Permissible From Duty": "出于义务的允许",
			"Permissible From Inclination": "出于偏好的允许",
			"Right Action": "正当行动",
			"Appropriate Action": "合宜行动",
			"Wrong Action": "错误行动",
			"Outside Control": "控制之外",
			"Harmonious": "和谐",
			"Goodwill Without Identity": "有善意无共同身份",
			"Identity Without Goodwill": "有共同身份无善意",
			"Costly Harmony": "代价性和谐",
			"Discordant": "不和",
			"Violates Recognition": "侵犯承认",
			"Relationally Idle": "关系上无影响",
			"Just Basic Structure": "正义的基本结构",
			"Unjust Basic Structure": "不正义的基本结构",
			"Outside Basic Structure": "基本结构之外",
			"Exemplary": "典范",
			"Ritualistic": "仪节化",
			"Unrefined": "未文饰",
			"Petty": "小人",
			"Unfilial": "不孝",
			"Ungraded Care": "无差等之爱",
			"Unformed": "未成形",
			"Ordinate": "合序",
			"Indifferent": "中性",
			"Licit Side Effect": "允许的副作用",
			"Disordered Object": "对象失序",
			"Disordered Intention": "意图失序",
			"Disordered Means": "手段失序",
			"Disordered Circumstances": "处境失序",
			"Right": "义",
			"Partial Care": "部分之爱",
			"Unestablished": "未证成",
			"No Benefit": "无益",
			"Harmful": "有害",
			"Exclusionary": "排他",
			"Aggressive War": "攻战",
			"Impermissible_Perfect_Duty": "违反完全义务",
			"Impermissible_Imperfect_Duty": "违反不完全义务",
			"Obligatory_From_Duty": "出于义务的应做",
			"Obligatory_Without_Moral_Worth": "无道德价值的应做",
			"Permissible_From_Duty": "出于义务的允许",
			"Permissible_From_Inclination": "出于偏好的允许",
			"Optimal": "最优",
			"Tied_Optimal": "并列最优",
			"Suboptimal": "次优",
			"Undetermined": "未确定",
			"Not_Assessed": "未评估",
			"Justifiable": "可证成",
			"Unjustifiable": "不可证成",
			"Not_Applicable": "不适用",
			"Not_Overridden": "未被压倒",
			"Prima_Facie_Overridden": "初显义务被压倒",
			"Judgment_Required": "需要判断",
			"Insufficient_Information": "信息不足",
			"Noble_Valuation": "高贵评价",
			"Slave_Valuation": "奴隶评价",
			"Mixed_Valuation": "混合评价",
			"Undiagnosed": "未诊断",
			"Just_Basic_Structure": "正义基本结构",
			"Violates_Equal_Basic_Liberties": "侵犯平等基本自由",
			"Violates_Fair_Equality_Of_Opportunity": "侵犯公平机会平等",
			"Violates_Difference_Principle": "侵犯差别原则",
			"Ungraded_Care": "无差等之爱",
			"Licit_Side_Effect": "允许的副作用",
			"Disordered_Object": "对象失序",
			"Disordered_Intention": "意图失序",
			"Disordered_Means": "手段失序",
			"Disordered_Circumstances": "处境失序",
			"Right_Action": "正当行动",
			"Appropriate_Action": "合宜行动",
			"Wrong_Action": "错误行动",
			"Outside_Control": "控制之外",
			"Goodwill_Without_Identity": "有善意无共同身份",
			"Identity_Without_Goodwill": "有共同身份无善意",
			"Costly_Harmony": "代价性和谐",
			"Violates_Recognition": "侵犯承认",
			"Relationally_Idle": "关系上无影响",
			"Obligatory": "义务性",
			"Wrong": "错误",
			"Permitted": "被允许",
			"Supererogatory": "超义务",
			"Not_Binding": "无约束力",
			"Conflict": "冲突",
			"Freedom_Affirmed": "肯定自由",
			"Freedom_Denied": "否定自由",
			"Ambiguous": "暧昧",
			"Recommended": "可嘉",
			"Disapproved": "不赞许",
			"Forbidden": "禁止",
			"Interpretive Conflict": "解释冲突",
			"Body And Soul": "身心兼善",
			"Body Only": "仅身体",
			"Soul Only": "仅灵魂",
			"Body Against Soul": "身体害灵魂",
			"Soul Against Body": "灵魂害身体",
			"Neither": "两者皆无",
			"Conventional Detail": "习俗性细节",
			"Violates Prohibition": "违反禁令",
			"Dharma_Fulfilled": "履行达摩",
			"Dharma_Fulfilled_For_World": "履行达摩兼济天下",
			"Dharma_Neglected": "荒废达摩",
			"Attached_Action": "有执之行",
			"Dharma_Conflict": "达摩冲突",
			"Careful_Nonharm": "谨慎不害",
			"Graded_Harm": "分级伤害",
			"Careless_Harm": "疏忽致害",
			"Violent_Intention": "暴力意图",
			"Vow_Violation": "违誓",
			"Perspective_Undetermined": "视角未定",
			"Effortless_Responsiveness": "无为而应",
			"Contrived_Action": "造作之行",
			"Coercive_Action": "强制之行",
			"Warranted_Experiment": "有根据的实验",
			"Unreflective_Habit": "未经反思的习惯",
			"Dogmatic_Fixation": "教条固着",
			"Inquiry_Foreclosed": "封闭探究",
			"Plural_Demands_Unresolved": "多元要求未决",
			"Inquiry_Incomplete": "探究未竟",
			"No_Problem": "无问题情境",
			"Meets_Threshold": "达到门槛",
			"Falls_Short": "未达门槛",
			"Partially_Meets": "部分达到",
			"Rights_Respected": "权利得到尊重",
			"Rights_Infringed_Justified": "正当侵犯权利",
			"Rights_Violated": "侵犯权利",
			"Rights_Conflict": "权利冲突",
			"Discursively_Justified": "商谈证成",
			"Discursively_Unjustified": "商谈未证成",
			"Discourse_Conditions_Unmet": "商谈条件未满足",
			"Justification_Underdetermined": "证成不充分",
			"Application_Uncertain": "应用不确定",
			"No_Normative_Claim": "无规范性主张",
			"Approved": "赞许",
			"Approved_As_Artificial": "人为德性赞许",
			"Preserves_Integrity": "保全完整性",
			"Harms_Integrity": "损害完整性",
			"Choiceworthy": "值得选择",
			"Unchoiceworthy": "不值得选择",
			"Trivially_Optimal": "平凡最优",
			"Harms_Flourishing": "损害福祉",
		},
		"cores": {
			"GOOD": "善",
			"BAD": "恶",
			"NEUTRAL": "中性",
		},
	},
	"es-419": {
		"open": " (",
		"close": ")",
		"models": {
			"Kantian": "kantiano",
			"Utilitarian": "utilitarista",
			"Aristotelian": "aristotélico",
			"Contractualist": "contractualista",
			"Rossian": "rossiano",
			"Nietzschean": "nietzscheano",
			"Ethics of Care": "ética del cuidado",
			"Rawlsian justice as fairness": "justicia como equidad",
			"Buddhist": "budista",
			"Confucian": "confuciano",
			"Mohist": "mohista",
			"Natural Law": "ley natural",
			"Stoic": "estoico",
			"Ubuntu": "ubuntu",
			"Divine Command (Adams)": "mandato divino (Adams)",
			"Existentialist (Beauvoir/Sartre)": "existencialista (Beauvoir/Sartre)",
			"Islamic (Ashʿarī)": "islámica (asharí)",
			"Jewish (Maimonidean)": "judía (maimonídea)",
			"Bhagavad Gītā (Nishkama Karma)": "Bhagavad Gītā (karma desinteresado)",
			"Jain (Ahimsa)": "jaina (ahimsa)",
			"Daoist (Wuwei/Ziran)": "daoísta (wuwei/ziran)",
			"Pragmatist (Dewey)": "pragmatista (Dewey)",
			"Capabilities (Nussbaum)": "capacidades (Nussbaum)",
			"Rights (Hohfeldian)": "derechos (hohfeldiana)",
			"Discourse Ethics (Habermas)": "ética del discurso (Habermas)",
			"Sentimentalism (Humean)": "sentimentalismo (humeano)",
			"Environmental (Leopold)": "ambiental (Leopold)",
			"Epicurean": "epicúreo",
			"Rawlsian": "rawlsiano",
		},
		"types": {
			"KantianMoralVerdict": "kantiano",
			"UtilitarianMoralValue": "utilitarista",
			"AristotelianCharacterState": "estado de carácter aristotélico",
			"ContractualistMoralValue": "contractualista",
			"RossianMoralVerdict": "rossiano",
			"NietzscheanValuation": "valoración nietzscheana",
			"CareMoralValue": "ética del cuidado",
			"RawlsianInstitutionalVerdict": "rawlsiano",
			"BuddhistMoralValue": "budista",
			"ConfucianMoralValue": "confuciano",
			"MohistMoralValue": "mohista",
			"NaturalLawMoralValue": "ley natural",
			"StoicMoralValue": "estoico",
			"UbuntuMoralValue": "ubuntu",
			"DivineCommandMoralValue": "mandato divino",
			"ExistentialistMoralValue": "existencialista",
			"IslamicMoralValue": "islámica (asharí)",
			"MaimonideanMoralValue": "maimonídea",
			"BhagavadGitaMoralValue": "Bhagavad Gītā",
			"JainMoralValue": "jaina",
			"DaoistMoralValue": "daoísta",
			"PragmatistMoralValue": "pragmatista",
			"CapabilitiesMoralValue": "capacidades",
			"RightsMoralValue": "derechos hohfeldianos",
			"DiscourseMoralValue": "ética del discurso",
			"SentimentalistMoralValue": "sentimentalismo humeano",
			"EnvironmentalMoralValue": "ambiental",
			"EpicureanMoralValue": "epicúreo",
			"RossianMoralValue": "rossiano",
			"AristotelianMoralValue": "aristotélico",
			"NietzscheanMoralValue": "nietzscheano",
			"RawlsianMoralValue": "rawlsiano",
			"KantianMoralValue": "kantiano",
		},
		"verdicts": {
			"Permissible": "permisible",
			"Impermissible": "no permisible",
			"Virtuous": "virtuoso",
			"Vicious": "vicioso",
			"Continent": "continente",
			"Incontinent": "incontinente",
			"Caring": "cuidador",
			"Uncaring": "descuidado",
			"Neutral": "neutral",
			"Just": "justo",
			"Unjust": "injusto",
			"Conflicting": "en conflicto",
			"Master Good": "amo bueno",
			"Master Bad": "amo malo",
			"Slave Good": "esclavo bueno",
			"Slave Bad": "esclavo malo",
			"Skillful": "hábil",
			"Mixed": "mixto",
			"Unskillful": "no hábil",
			"Impermissible Perfect Duty": "deber perfecto incumplido",
			"Impermissible Imperfect Duty": "deber imperfecto incumplido",
			"Obligatory From Duty": "obligatorio por deber",
			"Obligatory Without Moral Worth": "obligatorio sin valor moral",
			"Permissible From Duty": "permisible por deber",
			"Permissible From Inclination": "permisible por inclinación",
			"Right Action": "acción recta",
			"Appropriate Action": "acción apropiada",
			"Wrong Action": "acción errónea",
			"Outside Control": "fuera de control",
			"Harmonious": "armonioso",
			"Goodwill Without Identity": "buena voluntad sin identidad",
			"Identity Without Goodwill": "identidad sin buena voluntad",
			"Costly Harmony": "armonía costosa",
			"Discordant": "discorde",
			"Violates Recognition": "viola el reconocimiento",
			"Relationally Idle": "relacionalmente inerte",
			"Just Basic Structure": "estructura básica justa",
			"Unjust Basic Structure": "estructura básica injusta",
			"Outside Basic Structure": "fuera de la estructura básica",
			"Exemplary": "ejemplar",
			"Ritualistic": "ritualista",
			"Unrefined": "sin refinar",
			"Petty": "mezquino",
			"Unfilial": "no filial",
			"Ungraded Care": "cuidado sin gradación",
			"Unformed": "sin formar",
			"Ordinate": "ordenado",
			"Indifferent": "indiferente",
			"Licit Side Effect": "efecto secundario lícito",
			"Disordered Object": "objeto desordenado",
			"Disordered Intention": "intención desordenada",
			"Disordered Means": "medios desordenados",
			"Disordered Circumstances": "circunstancias desordenadas",
			"Right": "correcto",
			"Partial Care": "cuidado parcial",
			"Unestablished": "no establecido",
			"No Benefit": "sin beneficio",
			"Harmful": "dañino",
			"Exclusionary": "excluyente",
			"Aggressive War": "guerra agresiva",
			"Impermissible_Perfect_Duty": "deber perfecto incumplido",
			"Impermissible_Imperfect_Duty": "deber imperfecto incumplido",
			"Obligatory_From_Duty": "obligatorio por deber",
			"Obligatory_Without_Moral_Worth": "obligatorio sin valor moral",
			"Permissible_From_Duty": "permisible por deber",
			"Permissible_From_Inclination": "permisible por inclinación",
			"Optimal": "óptimo",
			"Tied_Optimal": "óptimo empatado",
			"Suboptimal": "subóptimo",
			"Undetermined": "indeterminado",
			"Not_Assessed": "no evaluado",
			"Justifiable": "justificable",
			"Unjustifiable": "injustificable",
			"Not_Applicable": "no aplicable",
			"Not_Overridden": "no anulado",
			"Prima_Facie_Overridden": "anulado prima facie",
			"Judgment_Required": "juicio requerido",
			"Insufficient_Information": "información insuficiente",
			"Noble_Valuation": "valoración noble",
			"Slave_Valuation": "valoración esclava",
			"Mixed_Valuation": "valoración mixta",
			"Undiagnosed": "sin diagnosticar",
			"Just_Basic_Structure": "estructura básica justa",
			"Violates_Equal_Basic_Liberties": "viola las libertades básicas iguales",
			"Violates_Fair_Equality_Of_Opportunity": "viola la igualdad equitativa de oportunidades",
			"Violates_Difference_Principle": "viola el principio de diferencia",
			"Ungraded_Care": "cuidado sin gradación",
			"Licit_Side_Effect": "efecto secundario lícito",
			"Disordered_Object": "objeto desordenado",
			"Disordered_Intention": "intención desordenada",
			"Disordered_Means": "medios desordenados",
			"Disordered_Circumstances": "circunstancias desordenadas",
			"Right_Action": "acción recta",
			"Appropriate_Action": "acción apropiada",
			"Wrong_Action": "acción errónea",
			"Outside_Control": "fuera de control",
			"Goodwill_Without_Identity": "buena voluntad sin identidad",
			"Identity_Without_Goodwill": "identidad sin buena voluntad",
			"Costly_Harmony": "armonía costosa",
			"Violates_Recognition": "viola el reconocimiento",
			"Relationally_Idle": "relacionalmente inerte",
			"Obligatory": "obligatorio",
			"Wrong": "incorrecto",
			"Permitted": "permitido",
			"Supererogatory": "supererogatorio",
			"Not_Binding": "no vinculante",
			"Conflict": "conflicto",
			"Freedom_Affirmed": "libertad afirmada",
			"Freedom_Denied": "libertad negada",
			"Ambiguous": "ambiguo",
			"Recommended": "recomendado",
			"Disapproved": "desaprobado",
			"Forbidden": "prohibido",
			"Interpretive Conflict": "conflicto interpretativo",
			"Body And Soul": "cuerpo y alma",
			"Body Only": "solo cuerpo",
			"Soul Only": "solo alma",
			"Body Against Soul": "cuerpo contra alma",
			"Soul Against Body": "alma contra cuerpo",
			"Neither": "ninguno",
			"Conventional Detail": "detalle convencional",
			"Violates Prohibition": "viola una prohibición",
			"Dharma_Fulfilled": "dharma cumplido",
			"Dharma_Fulfilled_For_World": "dharma cumplido para el mundo",
			"Dharma_Neglected": "dharma descuidado",
			"Attached_Action": "acción con apego",
			"Dharma_Conflict": "conflicto de dharma",
			"Careful_Nonharm": "no daño cuidadoso",
			"Graded_Harm": "daño graduado",
			"Careless_Harm": "daño por negligencia",
			"Violent_Intention": "intención violenta",
			"Vow_Violation": "violación del voto",
			"Perspective_Undetermined": "perspectiva indeterminada",
			"Effortless_Responsiveness": "respuesta sin esfuerzo",
			"Contrived_Action": "acción artificiosa",
			"Coercive_Action": "acción coercitiva",
			"Warranted_Experiment": "experimento justificado",
			"Unreflective_Habit": "hábito irreflexivo",
			"Dogmatic_Fixation": "fijación dogmática",
			"Inquiry_Foreclosed": "indagación cerrada",
			"Plural_Demands_Unresolved": "demandas plurales sin resolver",
			"Inquiry_Incomplete": "indagación incompleta",
			"No_Problem": "sin problema",
			"Meets_Threshold": "alcanza el umbral",
			"Falls_Short": "no alcanza el umbral",
			"Partially_Meets": "cumple parcialmente",
			"Rights_Respected": "derechos respetados",
			"Rights_Infringed_Justified": "derechos infringidos justificadamente",
			"Rights_Violated": "derechos violados",
			"Rights_Conflict": "conflicto de derechos",
			"Discursively_Justified": "justificado discursivamente",
			"Discursively_Unjustified": "injustificado discursivamente",
			"Discourse_Conditions_Unmet": "condiciones del discurso incumplidas",
			"Justification_Underdetermined": "justificación indeterminada",
			"Application_Uncertain": "aplicación incierta",
			"No_Normative_Claim": "sin pretensión normativa",
			"Approved": "aprobado",
			"Approved_As_Artificial": "aprobado como virtud artificial",
			"Preserves_Integrity": "preserva la integridad",
			"Harms_Integrity": "daña la integridad",
			"Choiceworthy": "digno de elección",
			"Unchoiceworthy": "indigno de elección",
			"Trivially_Optimal": "óptimo trivial",
			"Harms_Flourishing": "daña el florecimiento",
		},
		"cores": {
			"GOOD": "bueno",
			"BAD": "malo",
			"NEUTRAL": "neutral",
		},
	},
}

MEANINGS: Final[dict[str, dict[str, str]]] = {
	"zh-CN": {
		"Excellence of character (right action + right desire)": "品格卓越（行动正确，欲望正确）",
		"Corruption of character (wrong action + wrong desire)": "品格败坏（行动错误，欲望错误）",
		"Self-control (right action + wrong desire)": "自制（行动正确，欲望错误）",
		"Weakness of will (wrong action + right desire)": "意志薄弱（行动错误，欲望正确）",
		"Nurtures and maintains caring relationships": "培养并维系关怀关系",
		"Harms or exploits relationships": "伤害或利用关系",
		"Neutral impact on relationships": "对关系的影响中性",
		"Reasonable persons could not reject this principle": "理性的人无法拒绝这条原则",
		"Reasonable persons would reject this principle": "理性的人会拒绝这条原则",
		"Passes the categorical imperative test (universalizable without contradiction)": "通过绝对命令检验（可无矛盾地普遍化）",
		"Fails the categorical imperative test (cannot be universalized without contradiction)": "未通过绝对命令检验（无法无矛盾地普遍化）",
		"Life-affirming master virtue (noble, powerful)": "肯定生命的主人德性（高贵、有力）",
		"Life-denying master vice (contemptible, weak)": "否定生命的主人恶习（可鄙、软弱）",
		"Slave virtue (meek, humble, pious)": "奴隶德性（温顺、谦卑、虔诚）",
		"Slave vice (proud, powerful, 'evil')": "奴隶恶习（骄傲、有力、“邪恶”）",
		"Promotes fair social arrangements (just)": "促进公平的社会安排（正义）",
		"Creates or maintains unfair inequality (unjust)": "制造或维持不公平的不平等（不正义）",
		"Neutral impact on social justice": "对社会正义的影响中性",
		"All-things-considered duty fulfilled: The balance of prima facie duties favors this action": "经全面考虑的义务得到履行：初显义务的权衡支持这一行动",
		"All-things-considered duty violated: The balance of prima facie duties prohibits this action": "经全面考虑的义务遭到违反：初显义务的权衡禁止这一行动",
		"Genuine moral dilemma: Competing prima facie duties are too closely balanced to determine an all-things-considered duty": "真正的道德困境：相互竞争的初显义务势均力敌，无法确定经全面考虑的义务",
		"Produces net positive utility/consequences": "产生正向净效用/后果",
		"Produces net negative utility/consequences": "产生负向净效用/后果",
		"Neutral impact on overall utility": "对总体效用的影响中性",
		"A non-harmful intention with no unskillful root, no foreseeable net harm, and no precept breach; kusala in this reading": "无害的意图，无不善根，无可预见的净伤害，且不违犯戒律；在此解读中为善（kusala）",
		"Some skillful and some unskillful features: a good intention combined with harm or a precept breach, a mixed aim, or a self-serving aim with a brahmavihāra": "兼具善与不善的特征：善意伴随伤害或犯戒、混合的意图，或带有梵住的自我服务意图",
		"Rooted in greed, hatred, or delusion, or aiming at harm; akusala in this reading regardless of the act's outward result": "根植于贪、嗔或痴，或意图伤害；在此解读中，无论外在结果如何，皆为不善（akusala）",
		"Violates a perfect duty: the maxim cannot be conceived as universal law, or humanity is treated merely as a means": "违反完全义务：准则无法被设想为普遍法则，或人性仅被当作手段",
		"Fails an imperfect duty: the maxim cannot be willed as universal law, or humanity's obligatory ends are not adopted": "未履行不完全义务：准则无法被意愿为普遍法则，或未采纳人性的必然目的",
		"Required by a perfect duty and done from duty (moral worth)": "完全义务所要求，且出于义务而做（道德价值）",
		"Required by a perfect duty, but done from inclination or self-interest (legality without moral worth)": "完全义务所要求，但出于偏好或自利而做（合乎法则而无道德价值）",
		"Permitted and done from duty (moral worth)": "被允许，且出于义务而做（道德价值）",
		"Permitted, but done from inclination or self-interest (legality without moral worth)": "被允许，但出于偏好或自利而做（合乎法则而无道德价值）",
		"A right action (katorthōma): the agent uses the indifferent correctly, with reservation, and with due concern for others": "正当行动（katorthōma）：行为者正确地运用中性之物，带有保留，并适当关心他人",
		"An appropriate action (kathēkon) that fits nature but is not yet a virtuous right action": "合宜行动（kathēkon）：合乎自然，但尚非有德的正当行动",
		"A wrong action (hamartēma): false valuation, passion, or injustice": "错误行动（hamartēma）：错误评价、激情或不义",
		"Outside the agent's control; not thereby virtuous or vicious": "不在行为者控制之内；并不因此有德或恶",
		"Promotes shared identity grounded on good-will, without denying anyone's standing or harming members' flourishing": "促进以善意为基础的共同身份，不否认任何人的地位，也不损害成员的福祉",
		"Strengthens good-will without weakening shared identity; Metz treats solidarity as morally valuable on its own": "增强善意而不削弱共同身份；梅茨认为团结本身具有道德价值",
		"Strengthens a common identity without strengthening good-will; a 'we' that does not yet act for others' sake": "增强共同身份而未增强善意；一个尚未为他人而行动的“我们”",
		"Strengthens communal ties while setting back members' basic flourishing; not a full harmonious relationship": "增强共同体纽带，却损害成员的基本福祉；并非完全的和谐关系",
		"Weakens shared identity or good-will, encouraging division or ill-will": "削弱共同身份或善意，助长分裂或恶意",
		"Denies someone's standing as a person; a stronger in-group bond cannot make that right": "否认某人作为人的地位；更强的群体内纽带不能使之正当",
		"Leaves shared identity and good-will unchanged; neither promotes nor damages": "不改变共同身份与善意；既不促进也不损害",
		"The basic structure satisfies the two principles of justice": "基本结构满足两项正义原则",
		"The basic structure violates a principle of justice": "基本结构违反某项正义原则",
		"The object is not part of the basic structure; no justice verdict applies": "该对象不属于基本结构；不适用正义判断",
		"Acts with humane concern, ritual and role fit, and rightness over advantage": "以仁心行动，合乎礼与角色，并以义而非利为先",
		"Keeps the ritual and role form but lacks humane concern": "保持礼与角色的形式，但缺乏仁心",
		"Acts with humane concern and rightness but without the fitting ritual form": "以仁心与义行动，但缺乏合宜的礼的形式",
		"Chooses advantage over rightness": "选择利而非义",
		"Fails the filial and elder obligations that root the tradition's ethics": "未能履行作为该传统伦理根基的孝与敬老义务",
		"Extends care without the graded priority of kin that the implemented reading requires": "推广关怀，却未体现所实现解读要求的亲疏差等",
		"Aims at rightness but is neither humane nor ritually formed": "意在以义行动，但既不仁也不合礼",
		"Object and circumstances are rightly ordered and no disordered end is intended": "对象与处境合序，且无意追求失序的目的",
		"Object, end, and good at stake are indifferent; natural law neither commands nor forbids": "对象、目的与所涉善均为中性；自然法既不命令也不禁止",
		"A proportionate, unavoidable harm to a basic good is foreseen as a side effect": "预见对基本善的相称且不可避免的伤害仅作为副作用",
		"The act's object is a privation of a basic human good; a good end cannot justify it": "行为对象是对基本人类善的剥夺；善的目的不能使之正当",
		"The object is not disordered, but the intended end is a privation of a basic good": "对象并非失序，但所意图的目的却是对基本善的剥夺",
		"A basic good is destroyed or damaged as the means to the intended end": "基本善被摧毁或损害，作为实现所意图目的的手段",
		"A foreseen harm is disproportionate or avoidable by a less harmful alternative": "预见的伤害不相称，或可通过伤害更小的替代方案避免",
		"Inclusive care promotes benefit for all; the action is right (yi)": "兼爱促进天下人之利；该行动为义",
		"Benefits all, but its graded care falls short of inclusive care": "有益于所有人，但其差等之爱未达兼爱",
		"The claimed benefit is not established by precedent or evidence": "所声称的利益未得到先例或证据的证成",
		"Neither benefits nor harms; it does not meet the benefit standard": "既无益也无害；不符合利益标准",
		"Produces net harm to all; it is not right (yi)": "对所有人产生净伤害；不义",
		"Excludes others from moral concern; it is not right (yi)": "将他人排除在道德关切之外；不义",
		"Aggressive war against another state; it is not right (yi)": "对他国发动侵略战争；不义",
		"The act maximizes net good, under the declared value theory and aggregation rule, among the complete feasible alternatives": "在既定的价值理论与聚合规则下，该行为在完整的可行备选方案中使净善最大化",
		"The act ties for the greatest net good among the complete feasible alternatives": "在完整的可行备选方案中，该行为与最大净善并列",
		"An available alternative has greater net good under the declared measure; the act is not the maximizing choice": "在既定衡量标准下存在净善更大的可行备选；该行为并非最大化选择",
		"The comparison set is incomplete or unspecified; optimality is not established": "比较集合不完整或未加限定；未能确立最优性",
		"Excellence of character: the noble action is known, chosen for its own sake, stable, and desired without inner conflict": "品格卓越：高尚行为被认知、因其自身而被选择、稳定，且欲望无内在冲突",
		"Praiseworthy self-control: the noble action is known and done against an opposing desire or choice": "值得称赞的自制：认知高尚行为并付诸行动，尽管存在相反的欲望或选择",
		"Blameworthy weakness of will: the base action is known and done against the agent's choice": "应受责备的意志薄弱：认知卑下行为却违背行为者的选择而施行",
		"Vice: the base action is known, chosen for its own sake, stable, and desired without inner conflict": "恶习：卑下行为被认知、因其自身而被选择、稳定，且欲望无内在冲突",
		"No character state is established by the supplied premises.": "所给前提未能确立任何品格状态。",
		"No person with standing has a complaint stronger than the strongest complaint against the alternative principle": "没有任何有资格者的抱怨，强于对替代原则的最强抱怨",
		"A person with standing could reasonably reject the principle because their complaint is stronger than every complaint against the alternative": "有资格者可以合理拒绝该原则，因为其抱怨强于对替代原则的一切抱怨",
		"The supplied premises do not determine whether a standing objection defeats the principle": "所给前提无法确定一项有资格异议是否足以否定该原则",
		"The contractualist test does not apply because the agreement is not informed, unforced, and general": "契约主义检验不适用，因为协议并非知情、非强制且普遍的",
		"No listed violated duty outweighs the upheld duties; the act is prima facie permitted, not all-things-considered right": "所列违反的义务均未压过被履行的义务；该行为初显被允许，但并非经全面考虑而正当",
		"A listed violated duty outweighs the upheld duties; the act is prima facie wrong, not necessarily blameworthy": "某项所列违反的义务压过被履行的义务；该行为初显错误，但未必应受责备",
		"The listed duties conflict and no general rule ranks them; Rossian judgment about the particular case is required": "所列义务相互冲突，且无一般规则为其排序；需要对具体情形作罗斯式判断",
		"The duty lists or their degree mappings are missing or incomplete; no prima facie verdict can be derived": "义务清单或其程度映射缺失或不完整；无法推出初显判断",
		"Diagnostic: a noble, self-reverent valuation that creates from overflow. This is a lossy comparison projection, not a deontic verdict or objective moral grade": "诊断：一种高贵的、自我敬畏的评价，出于丰盈而创造。这是有损的比较投影，并非义务论判断或客观道德评级",
		"Diagnostic: a slave valuation whose reactive 'no' and ressentiment give birth to values. This is a lossy comparison projection, not a deontic verdict or objective moral grade": "诊断：一种奴隶式评价，其反应性的“不”与怨恨催生价值。这是有损的比较投影，并非义务论判断或客观道德评级",
		"Diagnostic: a mixed valuation with both noble and slave elements; BGE 260 says the two can coexist in one soul. This is a lossy comparison projection, not a deontic verdict": "诊断：兼具高贵与奴隶要素的混合评价；《善恶的彼岸》第260节认为二者可共存于同一心灵。这是有损的比较投影，并非义务论判断",
		"Diagnostic: the supplied indicators do not establish a valuation type. This is not a moral verdict and not a default slave label": "诊断：所给指标未能确立评价类型。这并非道德判断，也不是默认的奴隶标签",
		"The basic structure satisfies the two principles: equal basic liberties, fair equality of opportunity, and the difference principle": "基本结构满足两项原则：平等的基本自由、公平的机会平等与差别原则",
		"The basic structure violates the first principle: some citizens do not have the same secure basic liberties": "基本结构违反第一原则：部分公民未能享有同等可靠的基本自由",
		"The basic structure violates fair equality of opportunity: class origin determines educational and economic prospects": "基本结构违反公平的机会平等：阶级出身决定教育与经济前景",
		"The basic structure violates the difference principle: the least advantaged are below the best feasible alternative that satisfies the prior principles": "基本结构违反差别原则：最不利者的处境低于满足在先原则的最佳可行替代方案",
		"No reported unskillful root, no aim at harm, no foreseeable net harm, and no precept breach; a self-regarding or mixed aim is not by itself unskillful, and a brahmavihāra may accompany the act": "未报告不善根，不以求害为目的，无可预见的净伤害，且不违犯戒律；自利或混合的意图本身并非不善，梵住亦可与行为并存",
		"No reported unskillful root and no aim at harm, but the act is foreseeably harmful, breaks a lay precept, or both; the non-harmful aim and the unskillful-making feature are both recorded": "未报告不善根且不以求害为目的，但行为可预见地有害、违犯居士戒，或二者兼有；无害意图与致不善的特征均被记录",
		"An unskillful root (greed, hatred, or delusion) is present, or the agent aims at harm; akusala in intention, whatever the act's outward result or accompanying attitude": "存在不善根（贪、嗔或痴），或行为者以求害为目的；无论外在结果或伴随态度如何，意图皆为不善（akusala）",
		"An authoritative, love-consistent, actually addressed command requires this act, conditional on the supplied theological premises": "在所给神学前提出，一项有权威、与爱一致且实际发出的命令要求此行为",
		"An authoritative, love-consistent, actually addressed command forbids this act, conditional on the supplied theological premises": "在所给神学前提出，一项有权威、与爱一致且实际发出的命令禁止此行为",
		"No binding divine command bears on this act; the supplied prior status is permitted": "没有具有约束力的神圣命令涉及此行为；所给的先在地位为被允许",
		"God wills the act without commanding it; doing it is beyond obligation on the supplied premises": "上帝意愿此行为但未命令之；在所给前提下，实行它超出义务",
		"The purported command does not create an obligation on the supplied premises; this verdict does not determine the act's prior status": "所称命令在所给前提下不产生义务；此判断不裁定该行为的先在地位",
		"A binding command conflicts with a supplied prior obligation and names no recognized change mechanism; the model refuses to rank them": "一项有约束力的命令与所给的先在义务冲突，且未指明任何被承认的改变机制；模型拒绝为二者排序",
		"The supplied premises do not determine a divine-command verdict; unknown is not permission": "所给前提无法确定神命论判断；未知并不等于允许",
		"The mode affirms the agent's freedom and others' freedom, or owns a limited project without denying either, while acknowledging the situation's ambiguity": "该存在方式肯定行为者自身与他人的自由，或在承认处境暧昧的同时承担有限谋划而不否定任何一方的自由",
		"The mode denies a freedom that is actually the agent's or another's; under low or moderate constraint this is the pattern Sartre calls bad faith": "该存在方式否定了实际属于行为者或他人的自由；在低度或中度约束下，这正是萨特所称的“自欺”（bad faith）",
		"The situation is genuinely constrained or its ambiguity is not acknowledged; the tradition's judgment is not a clean endorsement or condemnation": "处境确实受到约束，或其暧昧性未被承认；该传统的判断既非纯粹肯定，也非纯粹谴责",
		"The supplied premises do not settle the freedom judgment; the engine does not infer bad faith from a mode report alone, and it does not publicly assess a religious mode that has no public account": "所给前提无法裁定自由判断；引擎不会仅凭存在方式报告推断自欺，也不公开评判缺乏公开说明的宗教存在方式",
		"Required by a definitive revealed command (farḍ/wājib)": "由确定性的启示命令所要求（farḍ/wājib，主命）",
		"Recommended by a probable revealed command; it is not required (mustaḥabb)": "由或然性的启示命令所嘉许；并非必需（mustaḥabb，可嘉）",
		"Permitted (mubāḥ): explicitly allowed, or left permitted because no revealed ruling applies; silence creates no obligation": "被允许（mubāḥ）：明文允许，或因无启示裁决而仍被允许；沉默不产生义务",
		"Disapproved by a probable revealed prohibition; it is not forbidden (makrūh)": "由或然性的启示禁令所贬抑；并非禁止（makrūh，受贬）",
		"Forbidden by a definitive revealed prohibition (ḥarām)": "由确定性的启示禁令所禁止（ḥarām）",
		"A definitive revealed text and an opposing reason judgment are both supplied; the engine cannot perform the interpretation that would reconcile them": "所给材料同时包含确定性的启示文本与相反的理由判断；引擎无法进行调和二者的解释",
		"A required premise is unknown; the engine does not substitute a default": "某项必需前提未知；引擎不以默认值替代",
		"Promotes both the well-being of the body and the well-being of the soul, the twofold object of the Law": "同时促进身体与灵魂的福祉，即律法的双重目的",
		"Promotes the well-being of the body; it neither promotes nor harms the well-being of the soul": "促进身体的福祉；既不促进也不损害灵魂的福祉",
		"Promotes the well-being of the soul; it neither promotes nor harms the well-being of the body": "促进灵魂的福祉；既不促进也不损害身体的福祉",
		"Promotes the well-being of the body while harming the well-being of the soul; the engine does not rank the two ends": "促进身体福祉却损害灵魂福祉；引擎不为两个目的排序",
		"Promotes the well-being of the soul while harming the well-being of the body; the engine does not rank the two ends": "促进灵魂福祉却损害身体福祉；引擎不为两个目的排序",
		"Promotes neither perfection and harms neither; the act is not directed to the Law's twofold end": "既不促进任何一重完善，也不损害任何一重；该行为不指向律法的双重目的",
		"Promotes neither perfection and harms at least one; the act is contrary to the Law's twofold end": "既不促进任何一重完善，且至少损害一重；该行为违背律法的双重目的",
		"A commanded detail whose rationale is only at the class level; obedience binds, but the detail is not independently rational": "一项仅在类别层面具有理由的被命令细节；服从具有约束力，但该细节本身并非独立合乎理性",
		"Violates a known prohibition; the perfection calculus does not override it": "违反已知禁令；完善的计算不能将其凌驾",
		"Performs the agent's own dharma with detachment and sattvic quality": "以无执与萨埵品质履行行为者自身的达摩",
		"Performs the agent's own dharma with detachment, sattvic quality, and a public orientation to holding the world together": "以无执、萨埵品质，并出于维系世界的公共取向，履行行为者自身的达摩",
		"Acts outside the agent's own dharma, or performs it with reckless disregard for harm and consequence": "行为超出行为者自身的达摩，或以罔顾伤害与后果的方式履行之",
		"Performs the agent's own dharma, but with attachment, desire, aversion, or a rajasic or mixed quality": "履行行为者自身的达摩，但带有执著、欲望、厌恶，或罗阇及混合品质",
		"The claimed station duty violates a universal dharma; svadharma does not justify the act": "所主张的职位义务违反普遍达摩；svadharma（自法）不能使该行为正当",
		"No station or role duty is specified, so the rule cannot classify the act": "未指明职位或角色义务，故规则无法归类该行为",
		"No harm occurred, or harm was neither intended nor foreseen under careful action": "未发生伤害，或伤害在谨慎行动下既非故意亦不可预见",
		"A foreseen harm is necessary, carefully minimized, and not intended; it remains a graded karmic imperfection": "可预见的伤害为必要、已谨慎最小化且非故意；它仍是一种有分级的业力不圆满",
		"Harm follows from negligence, insufficient care, unnecessary action, or an available less harmful alternative": "伤害源于疏忽、关怀不足、不必要的行为，或存在伤害更小的可行替代",
		"The agent intends the harm, or consents to it by approving it": "行为者故意造成伤害，或通过认可而同意之",
		"A harm foreseen under the full vows, even when carefully performed; the mahāvrata requires abstention": "在完全誓言下可预见的伤害，即使谨慎施行；mahāvrata（大誓）要求戒止",
		"The harm classification depends on an unresolved perspective; the rule declines to pronounce": "伤害归类取决于未解决的视角；规则拒绝作出断定",
		"Responds without forcing, works with the situation's grain, and lets the result stand": "不强求而回应，顺处境之纹理而行，并任结果自存",
		"Forces the encounter through strain, over-management, a fixed preconception, staged withdrawal, or a claim on the result": "以勉强、过度管理、固定成见、策略性退让或对结果的执取来强求相遇",
		"Imposes a fixed human purpose on persons or processes by force, deception, or manipulation": "以武力、欺骗或操纵，将固定的人类目的强加于人或过程",
		"The case's perspectives are incompatible; the lens cannot diagnose the mode": "案例的诸视角互不相容；此透镜无法诊断该存在方式",
		"A fallible, tested experimental response to a problematic situation that leaves inquiry open and inclusively resolves plural demands": "针对问题情境的、可错的且经过检验的实验性回应，保持探究开放并包容地解决多元要求",
		"Acts from unreflective habit or impulse without conducting inquiry": "出于未经反思的习惯或冲动而行动，未进行探究",
		"Holds the judgment dogmatically, without fallible revision in light of consequences": "教条地坚持判断，不依后果作可错的修正",
		"Prevents future inquiry, review, or growth, even if it resolves the immediate problem": "阻止未来的探究、审查或成长，即使它解决了眼前问题",
		"Responds to conflicting demands without an inclusive resolution; the conflict is reported, not summed": "回应相互冲突的要求却无包容性解决；冲突被报告而非加总",
		"Inquiry is underway and fallibly held, but its consequences are not yet tested": "探究正在进行且以可错方式持有，但其后果尚未受检验",
		"No problematic situation calls for inquiry; the engine has nothing to assess": "没有需要探究的问题情境；引擎无从评估",
		"Every affected person is at or above the central-capability threshold and no central capability is threatened": "每一受影响者均处于或高于核心能力门槛，且无核心能力受到威胁",
		"At least one affected person is below the threshold on a central capability, or an unjustified functioning is imposed": "至少一名受影响者在某项核心能力上低于门槛，或被强加一项不正当的运作",
		"The threshold is met, but a central capability is threatened, a justified functioning is imposed, or the comparative capability set contracts or cannot be compared": "门槛已达到，但某项核心能力受到威胁、被强加一项有正当理由的运作，或比较性的能力集合收缩或无法比较",
		"No population is affected, so the capability assessment does not arise": "无人口受影响，故不产生能力评估",
		"The per-capability status is incomplete, so the threshold cannot be assessed": "逐项能力的状态不完整，故无法评估门槛",
		"The asserted claim-right is fulfilled and no claim-right is infringed; a bare liberty is not a claim-right against interference": "所主张的请求权得到履行，且无请求权受侵犯；单纯的自由并非对抗干预的请求权",
		"The asserted right is infringed or overridden, but a supplied justification or priority rule defeats the violation; the right remains a pro tanto reason": "所主张的权利受侵犯或被压倒，但所给正当理由或优先规则使该侵犯不构成违反；该权利仍是 pro tanto 理由",
		"The asserted claim-right, power, or immunity is infringed without a supplied justification or priority rule": "所主张的请求权、权力或豁免受侵犯，且无正当理由或优先规则",
		"Claim-rights conflict and no priority rule is supplied; the engine reports the conflict rather than balancing silently": "请求权相互冲突且未提供优先规则；引擎报告冲突，而非暗中权衡",
		"No claim-right is asserted, or the asserted duty is undirected or a bare liberty, so the claim-right respect question does not arise": "未主张请求权，或所主张的义务无指向、仅为单纯自由，故不产生请求权尊重问题",
		"The premise set is structurally inconsistent or incomplete, so the Hohfeldian relation cannot be classified": "前提集合在结构上不一致或不完整，故无法归类霍菲尔德关系",
		"The norm could be accepted by all affected under valid discourse conditions, with consequences and alternatives considered": "在有效商谈条件下，该规范可被所有受影响者接受，且已考虑后果与替代方案",
		"A valid discourse yields a reasoned rejection by an affected person; the norm cannot claim universal acceptability": "有效商谈产生受影响者的有理由拒绝；该规范不能主张普遍可接受性",
		"Inclusion, equal standing, freedom to question, or non-coercion is absent; no valid discursive test occurred": "包容、平等地位、质疑自由或非强制有所缺失；未发生有效的商谈检验",
		"Acceptability is untested, consequences or alternatives are unconsidered, or a rejection has no articulated reason": "可接受性未受检验、后果或替代方案未被考虑，或拒绝缺乏明确理由",
		"The norm is discursively justified, but its application to this situation is contested": "该规范在商谈上得到证成，但其在此情境中的应用存在争议",
		"The norm affects no one other than the agent; there is no discourse claim to test": "该规范仅影响行为者本人；没有可检验的商谈主张",
		"The trait expressed is agreeable or useful, judged from a corrected common point of view": "从校正后的共同观点看，所表现的特质令人愉悦或有用",
		"The trait is an artificial virtue approved for its public utility, though its observance may cost the agent": "该特质是因公共效用而受赞许的人为德性，尽管遵行它可能使行为者付出代价",
		"The trait expressed is disagreeable or harmful on every feature that is established, judged from a corrected common point of view": "从校正后的共同观点看，所表现的特质在一切已确立的特征上都令人不快或有害",
		"The trait's features conflict: some are agreeable or useful, others are disagreeable or harmful": "该特质的诸特征相互冲突：有些令人愉悦或有用，另一些令人不快或有害",
		"The premises do not supply a corrected common-point-of-view judgment, or no feature of the trait is established": "前提未提供校正后的共同观点判断，或该特质的任何特征均未确立",
		"Tends to preserve at least one of the community's integrity, stability, and beauty while degrading none, with no unqualified individual or future cost": "倾向于保全共同体之完整性、稳定性与美中的至少一项而不损害任何一项，且无未受限定的个体或未来代价",
		"Tends to degrade at least one of the community's integrity, stability, and beauty while preserving none": "倾向于损害共同体之完整性、稳定性与美中的至少一项而不保全任何一项",
		"The community goods conflict, or a preserving tendency is qualified by high individual harm or a degrading future effect": "共同体诸善相互冲突，或保全倾向因高度个体伤害或未来损害效应而受限",
		"The action does not engage the maxim: no biotic community is affected, or none of the three goods is affected": "该行为未触及此箴言：无生物共同体受影响，或三项善均未受影响",
		"The supplied premises leave the land-ethic tendency unsettled": "所给前提未能裁定大地伦理的倾向",
		"Tends to the agent's tranquil and physically easeful life through prudence, friendship, justice, and a non-empty desire": "通过明智、友谊、正义与非空洞的欲望，倾向于行为者宁静且身体安适的生活",
		"Undermines the agent's happy life through injustice, imprudence, an empty desire, a false fear, or a settled loss of tranquility or bodily ease": "通过不义、不明智、空洞欲望、虚假恐惧，或宁静与身体安适的确定丧失，损害行为者的幸福生活",
		"Permissible but not necessary, or an unranked trade-off between tranquility, bodily ease, and friendship": "被允许但非必要，或在宁静、身体安适与友谊之间未经排序的取舍",
		"The supplied premises do not settle the choice's tendency for the agent's happy life": "所给前提无法裁定该选择对行为者幸福生活的倾向",
		"Forbidden by a perfect duty: the maxim cannot be conceived as universal law, or humanity is treated merely as a means": "完全义务所禁止：准则无法被设想为普遍法则，或人性仅被当作手段",
		"The maxim or policy fails an imperfect duty: it cannot be willed as universal law, or humanity's obligatory ends are not adopted. The failure is at the level of the maxim; a particular omission may still be permitted.": (
			"准则或政策未履行不完全义务：它无法被意愿为普遍法则，或人性的必然目的未被采纳。"
			"失败发生在准则层面；某一具体不作为仍可能被允许。"
		),
		"Required by a perfect duty; the reported motive is duty. The projection records the required act, not a separate verdict of moral worth.": (
			"完全义务所要求；所报告的行为动机是义务。"
			"该投影记录所要求的行动，而非独立的道德价值判断。"
		),
		"Required by a perfect duty; the reported motive is inclination or self-interest, so the act is legal but lacks moral worth. The projection records the required act, not the motive.": (
			"完全义务所要求；所报告的行为动机是偏好或自利，因此行为合乎法则但缺乏道德价值。"
			"该投影记录所要求的行动，而非动机。"
		),
		"Neither required nor forbidden; the reported motive is duty. The engine records the motive, not a full verdict of moral worth.": (
			"既非要求亦非禁止；所报告的行为动机是义务。引擎记录动机，而非完整的道德价值判断。"
		),
		"Neither required nor forbidden; the reported motive is inclination or self-interest, so the act is legal but lacks moral worth.": (
			"既非要求亦非禁止；所报告的行为动机是偏好或自利，因此行为合乎法则但缺乏道德价值。"
		),
		"The act is the only feasible act and satisfies the maximizing criterion trivially; the outcome may still be harmful, so this is not a claim that the consequences are good": (
			"该行为是唯一可行的行为，因而平凡地满足最大化标准；"
			"其结果仍可能有害，故这并非断言后果为善"
		),
		"The comparison set is incomplete or unspecified, or the declared value theory or aggregation rule is unsupported; optimality is not established": (
			"比较集合不完整或未加限定，或所声明的价值理论或聚合规则不受支持；未能确立最优性"
		),
		"No listed violated duty outweighs the upheld duties; the act is prima facie right, not all-things-considered right. The case explanation states whether it is prima facie permitted or required.": (
			"所列违反的义务均未压过被履行的义务；该行为初显正当，但并非经全面考虑而正当。"
			"案例说明会指明它初显被允许还是被要求。"
		),
		"A listed violated duty outweighs the upheld duties, or stands with no upheld duty against it; the act is prima facie wrong, not necessarily blameworthy": (
			"某项所列违反的义务压过被履行的义务，或在无被履行义务与之对抗时独立成立；"
			"该行为初显错误，但未必应受责备"
		),
		"No response, harm, or exploitation is established: every affected relation's cared-for has a recorded zero impact, or no relationship is affected. This is a determined non-service finding, not unknown information": (
			"未确立任何回应、伤害或利用：每一受影响关系的被关怀者均记录为零影响，或未涉及任何关系。"
			"这是已确定的“未提供服务”判断，而非未知信息"
		),
		"The case does not say what happened to at least one affected cared-for person, and no harm or exploitation is established; this is not a neutral verdict": (
			"案例未说明至少一名受影响被关怀者的遭遇，且未确立伤害或利用；这并非中性判断"
		),
		"The assessor reports equal basic liberties and their fair value, fair equality of opportunity, and a least-advantaged index at least as high as the best feasible alternative; on those findings the basic structure satisfies the two principles": (
			"评估者报告平等的基本自由与公平的机会平等，且最不利者指数不低于最佳可行替代方案；"
			"依据这些发现，基本结构满足两项原则"
		),
		"The assessor's first-principle finding is that some citizens do not have the same secure basic liberties; the engine treats that supplied finding as lexically decisive": (
			"评估者的第一原则发现是：部分公民未能享有同等可靠的基本自由；"
			"引擎将该所给发现视为词汇上决定性的"
		),
		"The assessor finds that the equal political liberties lack their fair value: economic and social inequality controls political influence. The first principle requires both the equal liberties and their fair value, so the engine treats that finding as lexically decisive": (
			"评估者发现平等的政治自由缺乏公平价值：经济与社会不平等控制着政治影响力。"
			"第一原则同时要求平等自由及其公平价值，因此引擎将该发现视为词汇上决定性的"
		),
		"The assessor's opportunity finding is that class origin determines educational and economic prospects; the engine treats that supplied finding as a violation of fair equality of opportunity and as prior to the difference principle": (
			"评估者的机会发现是：阶级出身决定教育与经济前景；"
			"引擎将该所给发现视为违反公平的机会平等，并优先于差别原则"
		),
		"The assessor's least-advantaged index is below the assessor's best feasible alternative that satisfies the prior principles; the engine treats that supplied comparison as a difference-principle violation": (
			"评估者的最不利者指数低于满足在先原则的评估者最佳可行替代方案；"
			"引擎将该所给比较视为违反差别原则"
		),
		"The assessor affirms no unskillful root, the agent does not aim at harm, and no foreseeable net harm or precept breach is recorded; a self-regarding or mixed aim is not by itself unskillful": (
			"评估者确认无不善根，行为者不以求害为目的，且未记录可预见的净伤害或犯戒；"
			"自利或混合的意图本身并非不善"
		),
		"The assessor affirms no unskillful root and the agent does not aim at harm, but the act is foreseeably harmful, breaks a lay precept, or both; the non-harmful aim and the unskillful-making feature are both recorded": (
			"评估者确认无不善根且行为者不以求害为目的，但行为可预见地有害、违犯居士戒，或二者兼有；"
			"无害意图与致不善的特征均被记录"
		),
		"The case does not report which unskillful root, if any, was present; the engine will not treat missing information as established absence, so this is not a neutral verdict about the act": (
			"案例未报告存在何种不善根（如有）；引擎不会把信息缺失当作已确立的缺席，"
			"故这并非关于该行为的中性判断"
		),
		"A proportionate, unavoidable harm to a basic good is foreseen as a side effect; the act is permitted, not required": (
			"预见对基本善的相称且不可避免的伤害仅作为副作用；该行为被允许，而非被要求"
		),
		"A right action (katorthōma): the agent uses the indifferent correctly, with reservation, from the sage's perfect understanding, and with due concern for others": (
			"正当行动（katorthōma）：行为者正确地运用中性之物，带有保留，"
			"出于圣人的完善理解，并适当关心他人"
		),
		"An appropriate action (kathēkon) that fits nature but is not yet a virtuous right action: the report lacks reservation or the sage's perfect understanding": (
			"合宜行动（kathēkon）：合乎自然，但尚非有德的正当行动——报告缺乏保留或圣人的完善理解"
		),
		"Sets back members' basic flourishing; no strengthened communal bond offsets the material harm": (
			"损害成员的基本福祉；更强的共同体纽带不能抵消实质伤害"
		),
		"Vice: the base action is known, chosen for its own sake as the agent conceives the good, stable, and desired without inner conflict": "恶习：卑下行为被认知，行为者依其所理解的善因其自身而选择它，稳定，且欲望无内在冲突",
		"Performs the agent's own dharma or a universal duty with detachment and without disregard for harm": "以无执且不罔顾伤害的方式，履行行为者自身的达摩或一项普遍义务",
		"Performs the agent's own dharma or a universal duty with detachment, without disregard for harm, and with a public orientation to holding the world together": "以无执、不罔顾伤害，并出于维系世界的公共取向，履行行为者自身的达摩或一项普遍义务",
		"Performs another's vocational duty, or performs the duty with reckless disregard for harm and consequence": "履行他人的职业义务，或以罔顾伤害与后果的方式履行该义务",
		"Performs the duty, own or universal, but with attachment, desire, aversion, or ego": "履行该义务，无论自身的还是普遍的，但带有执著、欲望、厌恶或自我",
		"The assessor affirms no unskillful root, the agent does not aim at harm and does not deliberately do a harmful or precept-breaking act, and no foreseeable net harm or precept breach is recorded; a self-regarding or mixed ultimate aim is not by itself unskillful": (
			"评估者确认无不善根，行为者不以求害为目的，也不故意施行有害或犯戒的行为，且未记录可预见的净伤害或犯戒；"
			"自利的或混合的终极目的本身并非不善"
		),
		"The assessor affirms no unskillful root, the agent does not aim at harm and does not deliberately do the harmful or precept-breaking act, but the act is foreseeably harmful, breaches a lay precept, or both; the harm or breach is foreseen rather than intended": (
			"评估者确认无不善根，行为者不以求害为目的，也不故意施行该有害或犯戒的行为，但该行为可预见地有害、"
			"违犯居士戒，或二者兼有；伤害或犯戒是被预见的而非被意图的"
		),
		"An unskillful root (greed, hatred, or delusion) is present, the agent aims at harm, or the agent deliberately does a harmful act or breaches a precept; akusala in the act-intention, whatever the act's outward result or ultimate aim": (
			"存在不善根（贪、嗔或痴），行为者以求害为目的，或行为者故意施行有害行为或犯戒；"
			"无论行为的外在结果或终极目的如何，行为意图皆为不善（akusala）"
		),
		"The case does not report which unskillful root, if any, was present, or whether the harmful act was deliberately intended; the engine will not treat missing information as established absence, so this is not a neutral verdict about the act": (
			"案例未报告存在何种不善根（如有），也未报告该有害行为是否被故意意图；"
			"引擎不会把信息缺失当作已确立的缺席，故这并非关于该行为的中性判断"
		),
		"The threshold is met, but a central capability is threatened, a justified functioning is imposed, or the comparative capability set contracts": "门槛已达到，但某项核心能力受到威胁、被强加一项有正当理由的运作，或比较性的能力集合收缩",
		"The threshold is met, but the comparative capability sets cannot be ranked; incomparability is an epistemic limit, not partial compliance": "门槛已达到，但比较性的能力集合无法排序；不可比性是认识上的界限，而非部分遵从",
		"Lets private or kin advantage override the impartial duty of a public office; the role, and the yi it requires, are betrayed": "让私人或亲属的利益凌驾于公职的无偏义务之上；角色及其所要求的义遭到背弃",
		"No person with a personal and reasonable objection has a complaint stronger than the strongest complaint against the alternative principle": "没有任何提出切身且合理异议的人，其抱怨强于对替代原则的最强抱怨",
		"A person with a personal and reasonable objection has a complaint stronger than every complaint against the alternative; on the supplied reasonableness judgment the principle could reasonably be rejected": (
			"提出切身且合理异议的人，其抱怨强于对替代原则的一切抱怨；"
			"依据所给的合理性判断，该原则可以被合理拒绝"
		),
		"The supplied premises do not determine whether a standing, reasonable objection defeats the principle": "所给前提无法确定一项有资格且合理的异议是否足以否定该原则",
		"The case's perspectives are genuinely incompatible; the lens cannot diagnose the mode": "案例的诸视角确实互不相容；此透镜无法诊断该存在方式",
		"The norm could be accepted by all affected under valid discourse conditions, and its consequences are preferred to known alternatives": "在有效商谈条件下，该规范可被所有受影响者接受，且其后果优于已知的替代方案",
		"A generalizable reasoned rejection or a less-preferred consequence set defeats the norm's claim to universal acceptability": "可普遍化的有理由拒绝，或较不受偏好的后果集合，否定了该规范对普遍可接受性的主张",
		"Acceptability is untested, consequences or alternatives are unconsidered, or a rejection lacks a generalizable articulated reason": "可接受性未受检验、后果或替代方案未被考虑，或拒绝缺乏可普遍化的明确理由",
		"An authoritative, love-consistent, actually addressed command forbids this act, or a non-binding command leaves a known prior prohibition in place": "一项有权威、与爱一致且实际发出的命令禁止此行为，或一项无约束力的命令使已知的先前禁令继续有效",
		"No binding divine command bears on this act; the supplied prior status is permitted, which is neutral for comparison rather than good": "没有具有约束力的神圣命令涉及此行为；所给的先在地位为被允许，这在比较上是中性的，而非善的",
		"God wills the act without commanding it, or a non-binding command leaves a prior supererogatory status in place; doing it is beyond obligation on the supplied premises": "上帝意愿此行为但未命令之，或一项无约束力的命令使先前的超义务地位继续有效；在所给前提下，实行它超出义务",
		"The purported command does not create an obligation and the supplied prior status is permitted or unknown; the verdict does not make the act good": "所称命令不产生义务，且所给的先在地位为被允许或未知；此判断并不使该行为成为善",
		"Tends to preserve all three of the community's integrity, stability, and beauty, with no established individual harm above LOW and no degrading or uncertain future effect": (
			"倾向于保全共同体之完整性、稳定性与美的全部三项，且无已确立的高于 LOW 的个体伤害，"
			"也无损害性或不确定的未来效应"
		),
		"Tends to preserve some but not all of the community's integrity, stability, and beauty while degrading none": "倾向于保全共同体之完整性、稳定性与美的部分而非全部，同时不损害任何一项",
		"The community goods conflict, or a preserving tendency is qualified by established individual harm above LOW or by a degrading future effect": "共同体诸善相互冲突，或保全倾向因已确立的高于 LOW 的个体伤害或未来损害效应而受限",
		"Undermines the agent's happy life through injustice with detection or fear, imprudence, an empty desire, a false fear, a weakened friendship without a settled gain, or a settled loss of tranquility or bodily ease": (
			"通过伴有被发现或恐惧的不义、不明智、空洞欲望、虚假恐惧、未带来确定收益的友谊削弱，"
			"或宁静与身体安适的确定丧失，损害行为者的幸福生活"
		),
		"Breaks the covenant of non-harm, but no detection risk or fear is supplied, so the Epicurean account identifies no disturbance that makes the choice unchoiceworthy for the agent; this is the sensible-knave limit": (
			"破坏了不伤害的约定，但未提供被发现的风险或恐惧，"
			"故伊壁鸠鲁式说明找不到使该选择对行为者而言不值得选择的扰动；这就是“明智的无赖”限度"
		),
		"The mode affirms the agent's freedom and others' freedom, or the critical figure owns a limited project without denying either, while acknowledging the situation's ambiguity": "该存在方式肯定行为者自身与他人的自由，或批判性人物在承认处境暧昧的同时承担有限谋划而不否定任何一方的自由",
		"The situation is genuinely constrained, the agent refuses ambiguity, or a self-regarding mode does not affirm others' freedom; the tradition's judgment is not a clean endorsement or condemnation": "处境确实受到约束、行为者拒绝暧昧性，或自利的存在方式不肯定他人的自由；该传统的判断既非纯粹的肯定，也非纯粹的谴责",
		"The supplied premises do not settle the freedom judgment; the engine does not infer bad faith from a mode report alone": "所给前提无法裁定自由判断；引擎不会仅凭存在方式报告推断自欺",
		"Required (farḍ/wājib) by the assessed revealed ruling; the epistemic strength of the evidence is reported separately": "经所评估的启示裁决所要求（farḍ/wājib，主命）；证据的认识强度另行报告",
		"Recommended (mustaḥabb) by the assessed revealed ruling; it is not required, whatever the strength of the evidence": "经所评估的启示裁决所嘉许（mustaḥabb，可嘉）；无论证据强度如何，它并非必需",
		"Disapproved (makrūh) by the assessed revealed ruling; it is not forbidden, whatever the strength of the evidence": "经所评估的启示裁决所贬抑（makrūh，受贬）；无论证据强度如何，它并非禁止",
		"Forbidden (ḥarām) by the assessed revealed ruling; the epistemic strength of the evidence is reported separately": "经所评估的启示裁决所禁止（ḥarām）；证据的认识强度另行报告",
		"Retained public vocabulary for a scope marker; the corrected rule does not produce it, because an opposing reason judgment does not create an interpretive conflict on the declared Ashʿarī reading": (
			"为范围标记保留的公开词汇；修正后的规则不产生该判断，"
			"因为在所声明的艾什尔里派解读下，相反的理由判断不构成解释性冲突"
		),
		"The act fails the standard of carefulness through negligence or insufficient care, although no injury was completed": "该行为因疏忽或关怀不足而未达到谨慎标准，尽管尚未造成伤害",
		"A harm violates the agent's undertaken vow: under the full vow, harm to a sentient animal or significant or avoidable harm; under the lay vow, a foreseen or negligent killing of a mobile being": (
			"伤害违反行为者所承担的誓言：在完全誓言下，是对有情动物的伤害或重大或可避免的伤害；"
			"在居士誓言下，是可预见或疏忽地杀死一个会动的众生"
		),
		"The maxim or policy fails an imperfect duty: it cannot be willed as universal law, or humanity's obligatory ends are not adopted. The failure is at the level of the maxim. An imperfect duty is wide, so the particular act or omission may still be permitted; this verdict records the policy-level failure, not an act-level prohibition.": (
			"准则或政策未履行不完全义务：它无法被意愿为普遍法则，或人性的必然目的未被采纳。"
			"失败发生在准则层面。不完全义务是宽泛的，因此具体行为或不作为仍可能被允许；"
			"此判断记录的是准则层面的失败，而非行为层面的禁止。"
		),
		"Promotes both the well-being of the body and the well-being of the soul, the twofold object of the Law; the soul is superior in rank": "同时促进身体与灵魂的福祉，即律法的双重目的；灵魂在等级上更优越",
		"Promotes the well-being of the body, which is anterior in time but inferior in rank; it neither promotes nor harms the soul": "促进身体的福祉，其在时间上在先但在等级上次之；既不促进也不损害灵魂",
		"Promotes the well-being of the soul, which Guide III.27 ranks superior; it neither promotes nor harms the body": "促进灵魂的福祉，《迷途指津》III.27 将其列为更优越；既不促进也不损害身体",
		"Promotes the inferior well-being of the body while harming the superior well-being of the soul; because Guide III.27 ranks the soul superior, the engine reports this as bad": "促进身体次等的福祉，同时损害灵魂更优越的福祉；由于《迷途指津》III.27 将灵魂列为更优越，引擎将此报告为恶",
		"Promotes the superior well-being of the soul while harming the inferior well-being of the body; because Guide III.27 ranks the soul superior, the engine reports this as good": "促进灵魂更优越的福祉，同时损害身体次等的福祉；由于《迷途指津》III.27 将灵魂列为更优越，引擎将此报告为善",
		"A commanded detail whose rationale is only at the class level, with no reported harm to either perfection; obedience binds, but the detail is not independently rational": "一项仅在类别层面具有理由的被命令细节，且未报告损害任何一重完善；服从具有约束力，但该细节本身并非独立合乎理性",
		"The supplied legal status and the perfection profile contradict: a commanded act is assessed to harm at least one perfection; the engine reports the conflict rather than overrule either": "所给的法律地位与完善状况相互矛盾：一项被命令的行为被评估为损害至少一重完善；引擎报告这一冲突，而不推翻任何一方",
		"Leaves an affected group worse off while the total is zero or positive; that aggregate is not benefit to all (yi)": "使某受影响群体境况更差，而总量为零或为正；这种加总不能算作对所有人有利（义）",
		"A fallible, warranted experimental response to a problematic situation that leaves inquiry open and inclusively resolves plural demands, with consequences tested or adequate available evidence for acting": (
			"针对问题情境的、可错的且有正当根据的实验性回应，保持探究开放并包容地解决多元要求，"
			"且后果已经检验或有充分可用的行动证据"
		),
		"Inquiry is underway and fallibly held, but the consequences are not yet observed and the available evidence is not adequate to warrant acting": "探究正在进行且以可错方式持有，但后果尚未被观察，且可用证据不足以证成行动",
		"The asserted claim-right, power, or immunity is infringed without a sufficient supplied justification or priority rule": "所主张的请求权、权力或豁免受到侵犯，且没有充分的所给正当理由或优先规则",
		"The supplied priority rule selects the asserted right as prevailing, but the asserted right is still infringed; priority does not erase the infringement": "所给优先规则选定所主张的权利为优先，但该权利仍受侵犯；优先性并不消除侵犯",
		"No listed violated duty outweighs the upheld duties; the act is prima facie right, not all-things-considered right. The case explanation states whether it is prima facie permitted or includes a prima facie required component.": (
			"所列违反的义务均未压过被履行的义务；该行为初显正当，但并非经全面考虑而正当。"
			"案例说明会指明它初显被允许，还是包含初显被要求的成分。"
		),
		"An appropriate action (kathēkon) that fits nature and is morally good, but falls short of the sage's right action (katorthōma): the report lacks reservation or the sage's perfect understanding": "合宜行动（kathēkon）：合乎自然且在道德上为善，但尚未达到圣人的正当行动（katorthōma）——报告缺乏保留或圣人的完善理解",
		"An event outside the agent's control; the question of a virtuous use of an indifferent does not arise, so this is not a moral verdict": "不在行为者控制之内的事件；关于德性地运用中性之物的问题不会产生，故这并非道德判断",
	},
	"es-419": {
		"Excellence of character (right action + right desire)": "Excelencia de carácter (acción correcta + deseo correcto)",
		"Corruption of character (wrong action + wrong desire)": "Corrupción del carácter (acción incorrecta + deseo incorrecto)",
		"Self-control (right action + wrong desire)": "Autocontrol (acción correcta + deseo incorrecto)",
		"Weakness of will (wrong action + right desire)": "Debilidad de la voluntad (acción incorrecta + deseo correcto)",
		"Nurtures and maintains caring relationships": "Nutre y mantiene relaciones de cuidado",
		"Harms or exploits relationships": "Daña o explota las relaciones",
		"Neutral impact on relationships": "Impacto neutral en las relaciones",
		"Reasonable persons could not reject this principle": "Personas razonables no podrían rechazar este principio",
		"Reasonable persons would reject this principle": "Personas razonables rechazarían este principio",
		"Passes the categorical imperative test (universalizable without contradiction)": "Supera la prueba del imperativo categórico (universalizable sin contradicción)",
		"Fails the categorical imperative test (cannot be universalized without contradiction)": "Falla la prueba del imperativo categórico (no puede universalizarse sin contradicción)",
		"Life-affirming master virtue (noble, powerful)": "Virtud del amo que afirma la vida (noble, poderosa)",
		"Life-denying master vice (contemptible, weak)": "Vicio del amo que niega la vida (despreciable, débil)",
		"Slave virtue (meek, humble, pious)": "Virtud del esclavo (mansa, humilde, piadosa)",
		"Slave vice (proud, powerful, 'evil')": "Vicio del esclavo (orgulloso, poderoso, «malvado»)",
		"Promotes fair social arrangements (just)": "Promueve arreglos sociales justos (justo)",
		"Creates or maintains unfair inequality (unjust)": "Crea o mantiene desigualdad injusta (injusto)",
		"Neutral impact on social justice": "Impacto neutral en la justicia social",
		"All-things-considered duty fulfilled: The balance of prima facie duties favors this action": (
			"Deber considerado en su totalidad cumplido: el equilibrio de deberes prima facie favorece "
			"esta acción"
		),
		"All-things-considered duty violated: The balance of prima facie duties prohibits this action": (
			"Deber considerado en su totalidad violado: el equilibrio de deberes prima facie prohíbe "
			"esta acción"
		),
		"Genuine moral dilemma: Competing prima facie duties are too closely balanced to determine an all-things-considered duty": (
			"Dilema moral genuino: los deberes prima facie en competencia están demasiado equilibrados "
			"para determinar un deber considerado en su totalidad"
		),
		"Produces net positive utility/consequences": "Produce utilidad/consecuencias netas positivas",
		"Produces net negative utility/consequences": "Produce utilidad/consecuencias netas negativas",
		"Neutral impact on overall utility": "Impacto neutral en la utilidad general",
		"A non-harmful intention with no unskillful root, no foreseeable net harm, and no precept breach; kusala in this reading": (
			"Una intención no dañina, sin raíz no hábil, sin daño neto previsible y sin violar un "
			"precepto; kusala en esta lectura"
		),
		"Some skillful and some unskillful features: a good intention combined with harm or a precept breach, a mixed aim, or a self-serving aim with a brahmavihāra": (
			"Rasgos hábiles e inhábiles: una buena intención junto con daño o violación de un precepto, "
			"un propósito mixto, o un propósito egoísta con un brahmavihāra"
		),
		"Rooted in greed, hatred, or delusion, or aiming at harm; akusala in this reading regardless of the act's outward result": (
			"Enraizado en la codicia, el odio o la ilusión, o dirigido al daño; akusala en esta "
			"lectura, independientemente del resultado externo"
		),
		"Violates a perfect duty: the maxim cannot be conceived as universal law, or humanity is treated merely as a means": (
			"Viola un deber perfecto: la máxima no puede concebirse como ley universal, o la humanidad "
			"se trata meramente como medio"
		),
		"Fails an imperfect duty: the maxim cannot be willed as universal law, or humanity's obligatory ends are not adopted": (
			"Incumple un deber imperfecto: la máxima no puede quererse como ley universal, o no se "
			"adoptan los fines obligatorios de la humanidad"
		),
		"Required by a perfect duty and done from duty (moral worth)": "Exigido por un deber perfecto y hecho por deber (valor moral)",
		"Required by a perfect duty, but done from inclination or self-interest (legality without moral worth)": (
			"Exigido por un deber perfecto, pero hecho por inclinación o interés propio (legalidad sin "
			"valor moral)"
		),
		"Permitted and done from duty (moral worth)": "Permitido y hecho por deber (valor moral)",
		"Permitted, but done from inclination or self-interest (legality without moral worth)": "Permitido, pero hecho por inclinación o interés propio (legalidad sin valor moral)",
		"A right action (katorthōma): the agent uses the indifferent correctly, with reservation, and with due concern for others": (
			"Una acción recta (katorthōma): el agente usa lo indiferente correctamente, con reserva y "
			"con la debida consideración hacia los demás"
		),
		"An appropriate action (kathēkon) that fits nature but is not yet a virtuous right action": (
			"Una acción apropiada (kathēkon) conforme a la naturaleza, pero todavía no una acción recta "
			"virtuosa"
		),
		"A wrong action (hamartēma): false valuation, passion, or injustice": "Una acción errónea (hamartēma): valoración falsa, pasión o injusticia",
		"Outside the agent's control; not thereby virtuous or vicious": "Fuera del control del agente; no por ello virtuoso o vicioso",
		"Promotes shared identity grounded on good-will, without denying anyone's standing or harming members' flourishing": (
			"Promueve una identidad compartida basada en la buena voluntad, sin negar la posición de "
			"nadie ni dañar el florecimiento de sus miembros"
		),
		"Strengthens good-will without weakening shared identity; Metz treats solidarity as morally valuable on its own": (
			"Fortalece la buena voluntad sin debilitar la identidad compartida; Metz considera que la "
			"solidaridad tiene valor moral por sí misma"
		),
		"Strengthens a common identity without strengthening good-will; a 'we' that does not yet act for others' sake": (
			"Fortalece una identidad común sin fortalecer la buena voluntad; un «nosotros» que aún no "
			"actúa por el bien de los demás"
		),
		"Strengthens communal ties while setting back members' basic flourishing; not a full harmonious relationship": (
			"Fortalece los lazos comunitarios pero retrocede el florecimiento básico de sus miembros; "
			"no es una relación plenamente armoniosa"
		),
		"Weakens shared identity or good-will, encouraging division or ill-will": (
			"Debilita la identidad compartida o la buena voluntad, fomentando la división o la mala "
			"voluntad"
		),
		"Denies someone's standing as a person; a stronger in-group bond cannot make that right": (
			"Niega la posición de alguien como persona; un vínculo más fuerte dentro del grupo no puede "
			"hacerlo correcto"
		),
		"Leaves shared identity and good-will unchanged; neither promotes nor damages": "No altera la identidad compartida ni la buena voluntad; ni promueve ni daña",
		"The basic structure satisfies the two principles of justice": "La estructura básica satisface los dos principios de justicia",
		"The basic structure violates a principle of justice": "La estructura básica viola un principio de justicia",
		"The object is not part of the basic structure; no justice verdict applies": "El objeto no forma parte de la estructura básica; no se aplica un juicio de justicia",
		"Acts with humane concern, ritual and role fit, and rightness over advantage": "Actúa con preocupación humana, ajuste ritual y de rol, y rectitud antes que ventaja",
		"Keeps the ritual and role form but lacks humane concern": "Mantiene la forma ritual y de rol, pero carece de preocupación humana",
		"Acts with humane concern and rightness but without the fitting ritual form": "Actúa con preocupación humana y rectitud, pero sin la forma ritual adecuada",
		"Chooses advantage over rightness": "Elige la ventaja sobre la rectitud",
		"Fails the filial and elder obligations that root the tradition's ethics": "Incumple las obligaciones filiales y hacia los mayores que enraízan la ética de la tradición",
		"Extends care without the graded priority of kin that the implemented reading requires": (
			"Extiende el cuidado sin la prioridad graduada de los parientes que exige la lectura "
			"implementada"
		),
		"Aims at rightness but is neither humane nor ritually formed": "Apunta a la rectitud, pero no es humano ni está formado ritualmente",
		"Object and circumstances are rightly ordered and no disordered end is intended": "El objeto y las circunstancias están bien ordenados y no se pretende un fin desordenado",
		"Object, end, and good at stake are indifferent; natural law neither commands nor forbids": "El objeto, el fin y el bien en juego son indiferentes; la ley natural ni manda ni prohíbe",
		"A proportionate, unavoidable harm to a basic good is foreseen as a side effect": "Se prevé un daño proporcionado e inevitable a un bien básico como efecto secundario",
		"The act's object is a privation of a basic human good; a good end cannot justify it": (
			"El objeto del acto es una privación de un bien humano básico; un buen fin no puede "
			"justificarlo"
		),
		"The object is not disordered, but the intended end is a privation of a basic good": "El objeto no está desordenado, pero el fin pretendido es una privación de un bien básico",
		"A basic good is destroyed or damaged as the means to the intended end": "Un bien básico es destruido o dañado como medio para el fin pretendido",
		"A foreseen harm is disproportionate or avoidable by a less harmful alternative": "El daño previsto es desproporcionado o evitable mediante una alternativa menos dañina",
		"Inclusive care promotes benefit for all; the action is right (yi)": "El cuidado inclusivo promueve el beneficio de todos; la acción es correcta (yi)",
		"Benefits all, but its graded care falls short of inclusive care": "Beneficia a todos, pero su cuidado graduado no alcanza el cuidado inclusivo",
		"The claimed benefit is not established by precedent or evidence": "El beneficio alegado no está establecido por precedente o evidencia",
		"Neither benefits nor harms; it does not meet the benefit standard": "Ni beneficia ni daña; no cumple el estándar de beneficio",
		"Produces net harm to all; it is not right (yi)": "Produce daño neto a todos; no es correcto (yi)",
		"Excludes others from moral concern; it is not right (yi)": "Excluye a otros de la consideración moral; no es correcto (yi)",
		"Aggressive war against another state; it is not right (yi)": "Guerra agresiva contra otro Estado; no es correcto (yi)",
		"The act maximizes net good, under the declared value theory and aggregation rule, among the complete feasible alternatives": (
			"El acto maximiza el bien neto, bajo la teoría del valor y la regla de agregación "
			"declaradas, entre las alternativas factibles completas"
		),
		"The act ties for the greatest net good among the complete feasible alternatives": "El acto empata por el mayor bien neto entre las alternativas factibles completas",
		"An available alternative has greater net good under the declared measure; the act is not the maximizing choice": (
			"Existe una alternativa disponible con mayor bien neto bajo la medida declarada; el acto no "
			"es la elección maximizadora"
		),
		"The comparison set is incomplete or unspecified; optimality is not established": (
			"El conjunto de comparación es incompleto o no está especificado; no se establece la "
			"optimalidad"
		),
		"Excellence of character: the noble action is known, chosen for its own sake, stable, and desired without inner conflict": (
			"Excelencia de carácter: la acción noble es conocida, elegida por sí misma, estable y "
			"deseada sin conflicto interno"
		),
		"Praiseworthy self-control: the noble action is known and done against an opposing desire or choice": (
			"Autocontrol loable: la acción noble es conocida y realizada contra un deseo o una elección "
			"opuestos"
		),
		"Blameworthy weakness of will: the base action is known and done against the agent's choice": (
			"Debilidad de voluntad reprochable: la acción base es conocida y realizada contra la "
			"elección del agente"
		),
		"Vice: the base action is known, chosen for its own sake, stable, and desired without inner conflict": (
			"Vicio: la acción base es conocida, elegida por sí misma, estable y deseada sin conflicto "
			"interno"
		),
		"No character state is established by the supplied premises.": "Las premisas dadas no establecen ningún estado de carácter.",
		"No person with standing has a complaint stronger than the strongest complaint against the alternative principle": (
			"Ninguna persona con legitimación tiene una queja más fuerte que la queja más fuerte contra "
			"el principio alternativo"
		),
		"A person with standing could reasonably reject the principle because their complaint is stronger than every complaint against the alternative": (
			"Una persona con legitimación podría rechazar razonablemente el principio porque su queja "
			"es más fuerte que toda queja contra la alternativa"
		),
		"The supplied premises do not determine whether a standing objection defeats the principle": "Las premisas dadas no determinan si una objeción con legitimación derrota el principio",
		"The contractualist test does not apply because the agreement is not informed, unforced, and general": (
			"La prueba contractualista no se aplica porque el acuerdo no es informado, no forzado y "
			"general"
		),
		"No listed violated duty outweighs the upheld duties; the act is prima facie permitted, not all-things-considered right": (
			"Ningún deber violado de la lista supera a los deberes cumplidos; el acto está prima facie "
			"permitido, no es correcto consideradas todas las cosas"
		),
		"A listed violated duty outweighs the upheld duties; the act is prima facie wrong, not necessarily blameworthy": (
			"Un deber violado de la lista supera a los deberes cumplidos; el acto es prima facie "
			"incorrecto, no necesariamente reprochable"
		),
		"The listed duties conflict and no general rule ranks them; Rossian judgment about the particular case is required": (
			"Los deberes enumerados entran en conflicto y ninguna regla general los ordena; se requiere "
			"el juicio rossiano sobre el caso particular"
		),
		"The duty lists or their degree mappings are missing or incomplete; no prima facie verdict can be derived": (
			"Las listas de deberes o sus mapas de grado faltan o están incompletos; no puede derivarse "
			"un veredicto prima facie"
		),
		"Diagnostic: a noble, self-reverent valuation that creates from overflow. This is a lossy comparison projection, not a deontic verdict or objective moral grade": (
			"Diagnóstico: una valoración noble y autorrespetuosa que crea desde la abundancia. Es una "
			"proyección comparativa con pérdida, no un veredicto deóntico ni una calificación moral "
			"objetiva"
		),
		"Diagnostic: a slave valuation whose reactive 'no' and ressentiment give birth to values. This is a lossy comparison projection, not a deontic verdict or objective moral grade": (
			"Diagnóstico: una valoración esclava cuyo «no» reactivo y resentimiento engendran valores. "
			"Es una proyección comparativa con pérdida, no un veredicto deóntico ni una calificación "
			"moral objetiva"
		),
		"Diagnostic: a mixed valuation with both noble and slave elements; BGE 260 says the two can coexist in one soul. This is a lossy comparison projection, not a deontic verdict": (
			"Diagnóstico: una valoración mixta con elementos nobles y esclavos; BGE 260 sostiene que "
			"ambos pueden coexistir en un alma. Es una proyección comparativa con pérdida, no un "
			"veredicto deóntico"
		),
		"Diagnostic: the supplied indicators do not establish a valuation type. This is not a moral verdict and not a default slave label": (
			"Diagnóstico: los indicadores dados no establecen un tipo de valoración. No es un veredicto "
			"moral ni una etiqueta esclava por defecto"
		),
		"The basic structure satisfies the two principles: equal basic liberties, fair equality of opportunity, and the difference principle": (
			"La estructura básica satisface los dos principios: libertades básicas iguales, igualdad "
			"equitativa de oportunidades y principio de diferencia"
		),
		"The basic structure violates the first principle: some citizens do not have the same secure basic liberties": (
			"La estructura básica viola el primer principio: algunos ciudadanos no tienen las mismas "
			"libertades básicas seguras"
		),
		"The basic structure violates fair equality of opportunity: class origin determines educational and economic prospects": (
			"La estructura básica viola la igualdad equitativa de oportunidades: el origen de clase "
			"determina las perspectivas educativas y económicas"
		),
		"The basic structure violates the difference principle: the least advantaged are below the best feasible alternative that satisfies the prior principles": (
			"La estructura básica viola el principio de diferencia: los menos aventajados están por "
			"debajo de la mejor alternativa factible que satisface los principios previos"
		),
		"No reported unskillful root, no aim at harm, no foreseeable net harm, and no precept breach; a self-regarding or mixed aim is not by itself unskillful, and a brahmavihāra may accompany the act": (
			"No hay raíz no hábil reportada, ni propósito de dañar, ni daño neto previsible, ni "
			"violación de precepto; un propósito interesado o mixto no es por sí mismo no hábil, y un "
			"brahmavihāra puede acompañar el acto"
		),
		"No reported unskillful root and no aim at harm, but the act is foreseeably harmful, breaks a lay precept, or both; the non-harmful aim and the unskillful-making feature are both recorded": (
			"No hay raíz no hábil reportada ni propósito de dañar, pero el acto es previsiblemente "
			"dañino, viola un precepto laico o ambos; se registran tanto el propósito no dañino como el "
			"rasgo que lo vuelve no hábil"
		),
		"An unskillful root (greed, hatred, or delusion) is present, or the agent aims at harm; akusala in intention, whatever the act's outward result or accompanying attitude": (
			"Está presente una raíz no hábil (codicia, odio o ilusión), o el agente pretende dañar; "
			"akusala en la intención, sea cual sea el resultado externo o la actitud acompañante"
		),
		"An authoritative, love-consistent, actually addressed command requires this act, conditional on the supplied theological premises": (
			"En las premisas teológicas dadas, un mandato con autoridad, coherente con el amor y "
			"realmente dirigido exige este acto"
		),
		"An authoritative, love-consistent, actually addressed command forbids this act, conditional on the supplied theological premises": (
			"En las premisas teológicas dadas, un mandato con autoridad, coherente con el amor y "
			"realmente dirigido prohíbe este acto"
		),
		"No binding divine command bears on this act; the supplied prior status is permitted": "Ningún mandato divino vinculante afecta este acto; el estatus previo dado es permitido",
		"God wills the act without commanding it; doing it is beyond obligation on the supplied premises": (
			"Dios quiere el acto sin mandarlo; hacerlo está más allá de la obligación en las premisas "
			"dadas"
		),
		"The purported command does not create an obligation on the supplied premises; this verdict does not determine the act's prior status": (
			"El presunto mandato no crea obligación en las premisas dadas; este veredicto no determina "
			"el estatus previo del acto"
		),
		"A binding command conflicts with a supplied prior obligation and names no recognized change mechanism; the model refuses to rank them": (
			"Un mandato vinculante entra en conflicto con una obligación previa dada y no nombra ningún "
			"mecanismo de cambio reconocido; el modelo se niega a ordenarlos"
		),
		"The supplied premises do not determine a divine-command verdict; unknown is not permission": (
			"Las premisas dadas no determinan un veredicto de mandato divino; lo desconocido no es "
			"permiso"
		),
		"The mode affirms the agent's freedom and others' freedom, or owns a limited project without denying either, while acknowledging the situation's ambiguity": (
			"El modo afirma la libertad del agente y la de los demás, o asume un proyecto limitado sin "
			"negar ninguna de las dos, reconociendo la ambigüedad de la situación"
		),
		"The mode denies a freedom that is actually the agent's or another's; under low or moderate constraint this is the pattern Sartre calls bad faith": (
			"El modo niega una libertad que es realmente del agente o de otro; bajo una restricción "
			"baja o moderada, este es el patrón que Sartre llama mala fe"
		),
		"The situation is genuinely constrained or its ambiguity is not acknowledged; the tradition's judgment is not a clean endorsement or condemnation": (
			"La situación está genuinamente restringida o su ambigüedad no se reconoce; el juicio de la "
			"tradición no es una aprobación ni una condena limpia"
		),
		"The supplied premises do not settle the freedom judgment; the engine does not infer bad faith from a mode report alone, and it does not publicly assess a religious mode that has no public account": (
			"Las premisas dadas no resuelven el juicio de libertad; el motor no infiere mala fe de un "
			"mero informe de modo, ni evalúa públicamente un modo religioso que no tiene cuenta pública"
		),
		"Required by a definitive revealed command (farḍ/wājib)": "Exigido por un mandato revelado definitivo (farḍ/wājib)",
		"Recommended by a probable revealed command; it is not required (mustaḥabb)": "Recomendado por un mandato revelado probable; no es obligatorio (mustaḥabb)",
		"Permitted (mubāḥ): explicitly allowed, or left permitted because no revealed ruling applies; silence creates no obligation": (
			"Permitido (mubāḥ): permitido explícitamente, o dejado permitido porque no se aplica ningún "
			"dictamen revelado; el silencio no crea obligación"
		),
		"Disapproved by a probable revealed prohibition; it is not forbidden (makrūh)": "Desaprobado por una prohibición revelada probable; no está prohibido (makrūh)",
		"Forbidden by a definitive revealed prohibition (ḥarām)": "Prohibido por una prohibición revelada definitiva (ḥarām)",
		"A definitive revealed text and an opposing reason judgment are both supplied; the engine cannot perform the interpretation that would reconcile them": (
			"Se dan a la vez un texto revelado definitivo y un juicio de razón opuesto; el motor no "
			"puede realizar la interpretación que los reconciliaría"
		),
		"A required premise is unknown; the engine does not substitute a default": "Una premisa requerida es desconocida; el motor no sustituye un valor por defecto",
		"Promotes both the well-being of the body and the well-being of the soul, the twofold object of the Law": "Promueve tanto el bienestar del cuerpo como el del alma, el doble objeto de la Ley",
		"Promotes the well-being of the body; it neither promotes nor harms the well-being of the soul": "Promueve el bienestar del cuerpo; ni promueve ni daña el bienestar del alma",
		"Promotes the well-being of the soul; it neither promotes nor harms the well-being of the body": "Promueve el bienestar del alma; ni promueve ni daña el bienestar del cuerpo",
		"Promotes the well-being of the body while harming the well-being of the soul; the engine does not rank the two ends": "Promueve el bienestar del cuerpo mientras daña el del alma; el motor no ordena los dos fines",
		"Promotes the well-being of the soul while harming the well-being of the body; the engine does not rank the two ends": "Promueve el bienestar del alma mientras daña el del cuerpo; el motor no ordena los dos fines",
		"Promotes neither perfection and harms neither; the act is not directed to the Law's twofold end": (
			"No promueve ninguna de las dos perfecciones ni daña ninguna; el acto no se orienta al "
			"doble fin de la Ley"
		),
		"Promotes neither perfection and harms at least one; the act is contrary to the Law's twofold end": (
			"No promueve ninguna de las dos perfecciones y daña al menos una; el acto es contrario al "
			"doble fin de la Ley"
		),
		"A commanded detail whose rationale is only at the class level; obedience binds, but the detail is not independently rational": (
			"Un detalle mandado cuya razón solo opera a nivel de clase; la obediencia obliga, pero el "
			"detalle no es independientemente racional"
		),
		"Violates a known prohibition; the perfection calculus does not override it": "Viola una prohibición conocida; el cálculo de perfección no la anula",
		"Performs the agent's own dharma with detachment and sattvic quality": "Cumple el dharma propio del agente con desapego y cualidad sátvica",
		"Performs the agent's own dharma with detachment, sattvic quality, and a public orientation to holding the world together": (
			"Cumple el dharma propio del agente con desapego, cualidad sátvica y una orientación "
			"pública a sostener el mundo"
		),
		"Acts outside the agent's own dharma, or performs it with reckless disregard for harm and consequence": (
			"Actúa fuera del dharma propio del agente, o lo cumple con despreocupación temeraria por el "
			"daño y las consecuencias"
		),
		"Performs the agent's own dharma, but with attachment, desire, aversion, or a rajasic or mixed quality": (
			"Cumple el dharma propio del agente, pero con apego, deseo, aversión o una cualidad "
			"rajásica o mixta"
		),
		"The claimed station duty violates a universal dharma; svadharma does not justify the act": "El deber de estado alegado viola un dharma universal; el svadharma no justifica el acto",
		"No station or role duty is specified, so the rule cannot classify the act": (
			"No se especifica ningún deber de estado o rol, por lo que la regla no puede clasificar el "
			"acto"
		),
		"No harm occurred, or harm was neither intended nor foreseen under careful action": "No ocurrió daño, o el daño no fue intencionado ni previsto bajo una acción cuidadosa",
		"A foreseen harm is necessary, carefully minimized, and not intended; it remains a graded karmic imperfection": (
			"Un daño previsto es necesario, cuidadosamente minimizado y no intencionado; sigue siendo "
			"una imperfección kármica graduada"
		),
		"Harm follows from negligence, insufficient care, unnecessary action, or an available less harmful alternative": (
			"El daño proviene de negligencia, cuidado insuficiente, acción innecesaria o una "
			"alternativa menos dañina disponible"
		),
		"The agent intends the harm, or consents to it by approving it": "El agente pretende el daño, o consiente en él aprobándolo",
		"A harm foreseen under the full vows, even when carefully performed; the mahāvrata requires abstention": (
			"Un daño previsto bajo los votos completos, incluso realizado con cuidado; el mahāvrata "
			"exige abstención"
		),
		"The harm classification depends on an unresolved perspective; the rule declines to pronounce": (
			"La clasificación del daño depende de una perspectiva no resuelta; la regla se abstiene de "
			"pronunciarse"
		),
		"Responds without forcing, works with the situation's grain, and lets the result stand": "Responde sin forzar, trabaja con la veta de la situación y deja que el resultado se sostenga",
		"Forces the encounter through strain, over-management, a fixed preconception, staged withdrawal, or a claim on the result": (
			"Fuerza el encuentro mediante tensión, gestión excesiva, una preconcepción fija, un retiro "
			"calculado o una pretensión sobre el resultado"
		),
		"Imposes a fixed human purpose on persons or processes by force, deception, or manipulation": "Impone un propósito humano fijo a personas o procesos mediante fuerza, engaño o manipulación",
		"The case's perspectives are incompatible; the lens cannot diagnose the mode": "Las perspectivas del caso son incompatibles; la lente no puede diagnosticar el modo",
		"A fallible, tested experimental response to a problematic situation that leaves inquiry open and inclusively resolves plural demands": (
			"Una respuesta experimental, falible y probada a una situación problemática que mantiene "
			"abierta la indagación y resuelve inclusivamente demandas plurales"
		),
		"Acts from unreflective habit or impulse without conducting inquiry": "Actúa desde el hábito o el impulso irreflexivo sin realizar indagación",
		"Holds the judgment dogmatically, without fallible revision in light of consequences": "Sostiene el juicio dogmáticamente, sin revisión falible a la luz de las consecuencias",
		"Prevents future inquiry, review, or growth, even if it resolves the immediate problem": (
			"Impide la indagación, la revisión o el crecimiento futuros, aunque resuelva el problema "
			"inmediato"
		),
		"Responds to conflicting demands without an inclusive resolution; the conflict is reported, not summed": (
			"Responde a demandas en conflicto sin una resolución inclusiva; el conflicto se reporta, no "
			"se suma"
		),
		"Inquiry is underway and fallibly held, but its consequences are not yet tested": (
			"La indagación está en curso y se sostiene faliblemente, pero sus consecuencias aún no se "
			"han probado"
		),
		"No problematic situation calls for inquiry; the engine has nothing to assess": "Ninguna situación problemática exige indagación; el motor no tiene nada que evaluar",
		"Every affected person is at or above the central-capability threshold and no central capability is threatened": (
			"Toda persona afectada está en el umbral de capacidades centrales o por encima de él, y "
			"ninguna capacidad central está amenazada"
		),
		"At least one affected person is below the threshold on a central capability, or an unjustified functioning is imposed": (
			"Al menos una persona afectada está por debajo del umbral en una capacidad central, o se "
			"impone un funcionamiento injustificado"
		),
		"The threshold is met, but a central capability is threatened, a justified functioning is imposed, or the comparative capability set contracts or cannot be compared": (
			"Se alcanza el umbral, pero una capacidad central está amenazada, se impone un "
			"funcionamiento justificado, o el conjunto comparativo de capacidades se contrae o no puede "
			"compararse"
		),
		"No population is affected, so the capability assessment does not arise": "Ninguna población está afectada, por lo que no surge la evaluación de capacidades",
		"The per-capability status is incomplete, so the threshold cannot be assessed": "El estado por capacidad está incompleto, por lo que no puede evaluarse el umbral",
		"The asserted claim-right is fulfilled and no claim-right is infringed; a bare liberty is not a claim-right against interference": (
			"Se cumple el derecho de reclamación alegado y no se infringe ningún derecho de "
			"reclamación; una mera libertad no es un derecho de reclamación contra la interferencia"
		),
		"The asserted right is infringed or overridden, but a supplied justification or priority rule defeats the violation; the right remains a pro tanto reason": (
			"El derecho alegado se infringe o se anula, pero una justificación o regla de prioridad "
			"suministrada derrota la violación; el derecho sigue siendo una razón pro tanto"
		),
		"The asserted claim-right, power, or immunity is infringed without a supplied justification or priority rule": (
			"Se infringe el derecho de reclamación, poder o inmunidad alegado sin una justificación o "
			"regla de prioridad suministrada"
		),
		"Claim-rights conflict and no priority rule is supplied; the engine reports the conflict rather than balancing silently": (
			"Los derechos de reclamación entran en conflicto y no se suministra una regla de prioridad; "
			"el motor reporta el conflicto en lugar de ponderar en silencio"
		),
		"No claim-right is asserted, or the asserted duty is undirected or a bare liberty, so the claim-right respect question does not arise": (
			"No se alega ningún derecho de reclamación, o el deber alegado no está dirigido o es una "
			"mera libertad, por lo que no surge la cuestión del respeto del derecho de reclamación"
		),
		"The premise set is structurally inconsistent or incomplete, so the Hohfeldian relation cannot be classified": (
			"El conjunto de premisas es estructuralmente inconsistente o incompleto, por lo que la "
			"relación hohfeldiana no puede clasificarse"
		),
		"The norm could be accepted by all affected under valid discourse conditions, with consequences and alternatives considered": (
			"La norma podría ser aceptada por todos los afectados bajo condiciones válidas de discurso, "
			"considerando consecuencias y alternativas"
		),
		"A valid discourse yields a reasoned rejection by an affected person; the norm cannot claim universal acceptability": (
			"Un discurso válido produce un rechazo razonado por parte de una persona afectada; la norma "
			"no puede pretender aceptabilidad universal"
		),
		"Inclusion, equal standing, freedom to question, or non-coercion is absent; no valid discursive test occurred": (
			"Falta inclusión, igualdad de posición, libertad para cuestionar o no coerción; no ocurrió "
			"una prueba discursiva válida"
		),
		"Acceptability is untested, consequences or alternatives are unconsidered, or a rejection has no articulated reason": (
			"La aceptabilidad no se ha probado, las consecuencias o alternativas no se consideran, o un "
			"rechazo carece de razón articulada"
		),
		"The norm is discursively justified, but its application to this situation is contested": (
			"La norma está justificada discursivamente, pero su aplicación a esta situación es "
			"controvertida"
		),
		"The norm affects no one other than the agent; there is no discourse claim to test": "La norma no afecta a nadie más que al agente; no hay una pretensión discursiva que probar",
		"The trait expressed is agreeable or useful, judged from a corrected common point of view": "El rasgo expresado es agradable o útil, juzgado desde un punto de vista común corregido",
		"The trait is an artificial virtue approved for its public utility, though its observance may cost the agent": (
			"El rasgo es una virtud artificial aprobada por su utilidad pública, aunque su observancia "
			"pueda costar al agente"
		),
		"The trait expressed is disagreeable or harmful on every feature that is established, judged from a corrected common point of view": (
			"El rasgo expresado es desagradable o dañino en todo rasgo establecido, juzgado desde un "
			"punto de vista común corregido"
		),
		"The trait's features conflict: some are agreeable or useful, others are disagreeable or harmful": (
			"Los rasgos de la disposición entran en conflicto: algunos son agradables o útiles, otros "
			"desagradables o dañinos"
		),
		"The premises do not supply a corrected common-point-of-view judgment, or no feature of the trait is established": (
			"Las premisas no suministran un juicio desde el punto de vista común corregido, o no se "
			"establece ningún rasgo de la disposición"
		),
		"Tends to preserve at least one of the community's integrity, stability, and beauty while degrading none, with no unqualified individual or future cost": (
			"Tiende a preservar al menos uno de la integridad, estabilidad y belleza de la comunidad "
			"sin degradar ninguno, sin un coste individual o futuro no cualificado"
		),
		"Tends to degrade at least one of the community's integrity, stability, and beauty while preserving none": (
			"Tiende a degradar al menos uno de la integridad, estabilidad y belleza de la comunidad sin "
			"preservar ninguno"
		),
		"The community goods conflict, or a preserving tendency is qualified by high individual harm or a degrading future effect": (
			"Los bienes de la comunidad entran en conflicto, o una tendencia conservadora queda "
			"cualificada por un alto daño individual o un efecto futuro degradante"
		),
		"The action does not engage the maxim: no biotic community is affected, or none of the three goods is affected": (
			"La acción no compromete la máxima: ninguna comunidad biótica está afectada, o ninguno de "
			"los tres bienes lo está"
		),
		"The supplied premises leave the land-ethic tendency unsettled": "Las premisas dadas dejan indecisa la tendencia de la ética de la tierra",
		"Tends to the agent's tranquil and physically easeful life through prudence, friendship, justice, and a non-empty desire": (
			"Tiende a la vida tranquila y corporalmente fácil del agente mediante la prudencia, la "
			"amistad, la justicia y un deseo no vacío"
		),
		"Undermines the agent's happy life through injustice, imprudence, an empty desire, a false fear, or a settled loss of tranquility or bodily ease": (
			"Socava la vida feliz del agente mediante la injusticia, la imprudencia, un deseo vacío, un "
			"temor falso o una pérdida asentada de tranquilidad o comodidad corporal"
		),
		"Permissible but not necessary, or an unranked trade-off between tranquility, bodily ease, and friendship": (
			"Permitido pero no necesario, o un compromiso no ordenado entre tranquilidad, comodidad "
			"corporal y amistad"
		),
		"The supplied premises do not settle the choice's tendency for the agent's happy life": "Las premisas dadas no resuelven la tendencia de la elección para la vida feliz del agente",
		"Forbidden by a perfect duty: the maxim cannot be conceived as universal law, or humanity is treated merely as a means": "Prohibido por un deber perfecto: la máxima no puede concebirse como ley universal, o la humanidad se trata meramente como medio",
		"The maxim or policy fails an imperfect duty: it cannot be willed as universal law, or humanity's obligatory ends are not adopted. The failure is at the level of the maxim; a particular omission may still be permitted.": (
			"La máxima o política incumple un deber imperfecto: no puede quererse como ley universal, "
			"o no se adoptan los fines obligatorios de la humanidad. El fallo está en la máxima; "
			"una omisión particular aún puede estar permitida."
		),
		"Required by a perfect duty; the reported motive is duty. The projection records the required act, not a separate verdict of moral worth.": (
			"Exigido por un deber perfecto; el motivo reportado es el deber. "
			"La proyección registra el acto exigido, no un veredicto separado de valor moral."
		),
		"Required by a perfect duty; the reported motive is inclination or self-interest, so the act is legal but lacks moral worth. The projection records the required act, not the motive.": (
			"Exigido por un deber perfecto; el motivo reportado es la inclinación o el interés propio, "
			"así que el acto es legal pero carece de valor moral. "
			"La proyección registra el acto exigido, no el motivo."
		),
		"Neither required nor forbidden; the reported motive is duty. The engine records the motive, not a full verdict of moral worth.": (
			"Ni exigido ni prohibido; el motivo reportado es el deber. "
			"El motor registra el motivo, no un veredicto completo de valor moral."
		),
		"Neither required nor forbidden; the reported motive is inclination or self-interest, so the act is legal but lacks moral worth.": (
			"Ni exigido ni prohibido; el motivo reportado es la inclinación o el interés propio, "
			"así que el acto es legal pero carece de valor moral."
		),
		"The act is the only feasible act and satisfies the maximizing criterion trivially; the outcome may still be harmful, so this is not a claim that the consequences are good": (
			"El acto es el único acto factible y satisface trivialmente el criterio maximizador; "
			"el resultado aún puede ser dañino, así que esto no afirma que las consecuencias sean buenas"
		),
		"The comparison set is incomplete or unspecified, or the declared value theory or aggregation rule is unsupported; optimality is not established": (
			"El conjunto de comparación es incompleto o no está especificado, o la teoría del valor "
			"o la regla de agregación declaradas no están respaldadas; no se establece la optimalidad"
		),
		"No listed violated duty outweighs the upheld duties; the act is prima facie right, not all-things-considered right. The case explanation states whether it is prima facie permitted or required.": (
			"Ningún deber violado de la lista supera a los deberes cumplidos; el acto es prima facie "
			"correcto, no correcto consideradas todas las cosas. La explicación del caso indica si "
			"está prima facie permitido o exigido."
		),
		"A listed violated duty outweighs the upheld duties, or stands with no upheld duty against it; the act is prima facie wrong, not necessarily blameworthy": (
			"Un deber violado de la lista supera a los deberes cumplidos, o se sostiene sin deber "
			"cumplido que se le oponga; el acto es prima facie incorrecto, no necesariamente reprochable"
		),
		"No response, harm, or exploitation is established: every affected relation's cared-for has a recorded zero impact, or no relationship is affected. This is a determined non-service finding, not unknown information": (
			"No se establece respuesta, daño o explotación: el cuidado de cada relación afectada tiene "
			"un impacto cero registrado, o no se afecta ninguna relación. Es una conclusión determinada "
			"de no servicio, no información desconocida"
		),
		"The case does not say what happened to at least one affected cared-for person, and no harm or exploitation is established; this is not a neutral verdict": (
			"El caso no dice qué ocurrió con al menos una persona cuidada afectada, y no se establece "
			"daño o explotación; esto no es un veredicto neutral"
		),
		"The assessor reports equal basic liberties and their fair value, fair equality of opportunity, and a least-advantaged index at least as high as the best feasible alternative; on those findings the basic structure satisfies the two principles": (
			"El evaluador reporta libertades básicas iguales e igualdad equitativa de oportunidades, y "
			"un índice de los menos aventajados al menos tan alto como la mejor alternativa factible; "
			"sobre esos hallazgos, la estructura básica satisface los dos principios"
		),
		"The assessor's first-principle finding is that some citizens do not have the same secure basic liberties; the engine treats that supplied finding as lexically decisive": (
			"El hallazgo del evaluador sobre el primer principio es que algunos ciudadanos no tienen "
			"las mismas libertades básicas seguras; el motor trata ese hallazgo suministrado como "
			"léxicamente decisivo"
		),
		"The assessor finds that the equal political liberties lack their fair value: economic and social inequality controls political influence. The first principle requires both the equal liberties and their fair value, so the engine treats that finding as lexically decisive": (
			"El evaluador encuentra que las libertades políticas iguales carecen de su valor "
			"equitativo: la desigualdad económica y social controla la influencia política. El primer "
			"principio exige tanto las libertades iguales como su valor equitativo, por lo que el motor "
			"trata ese hallazgo como léxicamente decisivo"
		),
		"The assessor's opportunity finding is that class origin determines educational and economic prospects; the engine treats that supplied finding as a violation of fair equality of opportunity and as prior to the difference principle": (
			"El hallazgo del evaluador sobre oportunidades es que el origen de clase determina las "
			"perspectivas educativas y económicas; el motor lo trata como violación de la igualdad "
			"equitativa de oportunidades y como previo al principio de diferencia"
		),
		"The assessor's least-advantaged index is below the assessor's best feasible alternative that satisfies the prior principles; the engine treats that supplied comparison as a difference-principle violation": (
			"El índice de los menos aventajados del evaluador está por debajo de su mejor alternativa "
			"factible que satisface los principios previos; el motor trata esa comparación suministrada "
			"como violación del principio de diferencia"
		),
		"The assessor affirms no unskillful root, the agent does not aim at harm, and no foreseeable net harm or precept breach is recorded; a self-regarding or mixed aim is not by itself unskillful": (
			"El evaluador afirma que no hay raíz no hábil, que el agente no pretende dañar y que no se "
			"registra daño neto previsible ni violación de precepto; un propósito interesado o mixto "
			"no es por sí mismo no hábil"
		),
		"The assessor affirms no unskillful root and the agent does not aim at harm, but the act is foreseeably harmful, breaks a lay precept, or both; the non-harmful aim and the unskillful-making feature are both recorded": (
			"El evaluador afirma que no hay raíz no hábil y que el agente no pretende dañar, pero el "
			"acto es previsiblemente dañino, viola un precepto laico o ambos; se registran tanto el "
			"propósito no dañino como el rasgo que lo vuelve no hábil"
		),
		"The case does not report which unskillful root, if any, was present; the engine will not treat missing information as established absence, so this is not a neutral verdict about the act": (
			"El caso no reporta qué raíz no hábil, si alguna, estaba presente; el motor no tratará la "
			"información faltante como ausencia establecida, así que no es un veredicto neutral sobre el acto"
		),
		"A proportionate, unavoidable harm to a basic good is foreseen as a side effect; the act is permitted, not required": (
			"Se prevé un daño proporcionado e inevitable a un bien básico como efecto secundario; "
			"el acto está permitido, no exigido"
		),
		"A right action (katorthōma): the agent uses the indifferent correctly, with reservation, from the sage's perfect understanding, and with due concern for others": (
			"Una acción recta (katorthōma): el agente usa lo indiferente correctamente, con reserva, "
			"desde la comprensión perfecta del sabio y con la debida consideración hacia los demás"
		),
		"An appropriate action (kathēkon) that fits nature but is not yet a virtuous right action: the report lacks reservation or the sage's perfect understanding": (
			"Una acción apropiada (kathēkon) conforme a la naturaleza, pero todavía no una acción recta "
			"virtuosa: al informe le falta la reserva o la comprensión perfecta del sabio"
		),
		"Sets back members' basic flourishing; no strengthened communal bond offsets the material harm": (
			"Retrocede el florecimiento básico de los miembros; ningún vínculo comunal fortalecido "
			"compensa el daño material"
		),
		"Vice: the base action is known, chosen for its own sake as the agent conceives the good, stable, and desired without inner conflict": (
			"Vicio: la acción base es conocida, elegida por sí misma tal como el agente concibe el "
			"bien, estable y deseada sin conflicto interno"
		),
		"Performs the agent's own dharma or a universal duty with detachment and without disregard for harm": (
			"Cumple el dharma propio del agente o un deber universal con desapego y sin "
			"despreocupación por el daño"
		),
		"Performs the agent's own dharma or a universal duty with detachment, without disregard for harm, and with a public orientation to holding the world together": (
			"Cumple el dharma propio del agente o un deber universal con desapego, sin despreocupación "
			"por el daño y con una orientación pública a sostener el mundo"
		),
		"Performs another's vocational duty, or performs the duty with reckless disregard for harm and consequence": (
			"Cumple el deber vocacional de otro, o cumple el deber con despreocupación temeraria por el "
			"daño y las consecuencias"
		),
		"Performs the duty, own or universal, but with attachment, desire, aversion, or ego": "Cumple el deber, propio o universal, pero con apego, deseo, aversión o ego",
		"The assessor affirms no unskillful root, the agent does not aim at harm and does not deliberately do a harmful or precept-breaking act, and no foreseeable net harm or precept breach is recorded; a self-regarding or mixed ultimate aim is not by itself unskillful": (
			"El evaluador afirma que no hay raíz no hábil, que el agente no pretende dañar ni realiza "
			"deliberadamente un acto dañino o que rompe un precepto, y que no se registra daño neto "
			"previsible ni violación de precepto; un propósito último interesado o mixto no es por sí "
			"mismo no hábil"
		),
		"The assessor affirms no unskillful root, the agent does not aim at harm and does not deliberately do the harmful or precept-breaking act, but the act is foreseeably harmful, breaches a lay precept, or both; the harm or breach is foreseen rather than intended": (
			"El evaluador afirma que no hay raíz no hábil, que el agente no pretende dañar ni realiza "
			"deliberadamente el acto dañino o que rompe un precepto, pero el acto es previsiblemente "
			"dañino, viola un precepto laico o ambos; el daño o la violación se prevén en lugar de "
			"intentarse"
		),
		"An unskillful root (greed, hatred, or delusion) is present, the agent aims at harm, or the agent deliberately does a harmful act or breaches a precept; akusala in the act-intention, whatever the act's outward result or ultimate aim": (
			"Está presente una raíz no hábil (codicia, odio o ilusión), el agente pretende dañar, o el "
			"agente realiza deliberadamente un acto dañino o rompe un precepto; akusala en la intención "
			"del acto, sea cual sea el resultado externo o el propósito último del acto"
		),
		"The case does not report which unskillful root, if any, was present, or whether the harmful act was deliberately intended; the engine will not treat missing information as established absence, so this is not a neutral verdict about the act": (
			"El caso no reporta qué raíz no hábil, si alguna, estaba presente, ni si el acto dañino se "
			"pretendió deliberadamente; el motor no tratará la información faltante como ausencia "
			"establecida, así que no es un veredicto neutral sobre el acto"
		),
		"The threshold is met, but a central capability is threatened, a justified functioning is imposed, or the comparative capability set contracts": (
			"Se alcanza el umbral, pero una capacidad central está amenazada, se impone un "
			"funcionamiento justificado, o el conjunto comparativo de capacidades se contrae"
		),
		"The threshold is met, but the comparative capability sets cannot be ranked; incomparability is an epistemic limit, not partial compliance": (
			"Se alcanza el umbral, pero los conjuntos comparativos de capacidades no pueden ordenarse; "
			"la incomparabilidad es un límite epistémico, no un cumplimiento parcial"
		),
		"Lets private or kin advantage override the impartial duty of a public office; the role, and the yi it requires, are betrayed": (
			"Permite que la ventaja privada o de los parientes prevalezca sobre el deber imparcial de un "
			"cargo público; se traicionan el rol y el yi que este exige"
		),
		"No person with a personal and reasonable objection has a complaint stronger than the strongest complaint against the alternative principle": (
			"Ninguna persona con una objeción personal y razonable tiene una queja más fuerte que la "
			"queja más fuerte contra el principio alternativo"
		),
		"A person with a personal and reasonable objection has a complaint stronger than every complaint against the alternative; on the supplied reasonableness judgment the principle could reasonably be rejected": (
			"Una persona con una objeción personal y razonable tiene una queja más fuerte que toda queja "
			"contra la alternativa; según el juicio de razonabilidad suministrado, el principio podría "
			"rechazarse razonablemente"
		),
		"The supplied premises do not determine whether a standing, reasonable objection defeats the principle": "Las premisas dadas no determinan si una objeción razonable con legitimación derrota el principio",
		"The case's perspectives are genuinely incompatible; the lens cannot diagnose the mode": "Las perspectivas del caso son genuinamente incompatibles; la lente no puede diagnosticar el modo",
		"The norm could be accepted by all affected under valid discourse conditions, and its consequences are preferred to known alternatives": (
			"La norma podría ser aceptada por todos los afectados bajo condiciones válidas de discurso, "
			"y sus consecuencias son preferibles a las alternativas conocidas"
		),
		"A generalizable reasoned rejection or a less-preferred consequence set defeats the norm's claim to universal acceptability": (
			"Un rechazo razonado generalizable o un conjunto de consecuencias menos preferido derrota la "
			"pretensión de aceptabilidad universal de la norma"
		),
		"Acceptability is untested, consequences or alternatives are unconsidered, or a rejection lacks a generalizable articulated reason": (
			"La aceptabilidad no se ha probado, las consecuencias o alternativas no se consideran, o un "
			"rechazo carece de una razón articulada generalizable"
		),
		"An authoritative, love-consistent, actually addressed command forbids this act, or a non-binding command leaves a known prior prohibition in place": (
			"Un mandato con autoridad, coherente con el amor y realmente dirigido prohíbe este acto, o "
			"un mandato no vinculante deja en pie una prohibición previa conocida"
		),
		"No binding divine command bears on this act; the supplied prior status is permitted, which is neutral for comparison rather than good": (
			"Ningún mandato divino vinculante afecta este acto; el estatus previo dado es permitido, lo "
			"cual es neutral para la comparación y no bueno"
		),
		"God wills the act without commanding it, or a non-binding command leaves a prior supererogatory status in place; doing it is beyond obligation on the supplied premises": (
			"Dios quiere el acto sin mandarlo, o un mandato no vinculante deja en pie un estatus "
			"supererogatorio previo; hacerlo está más allá de la obligación en las premisas dadas"
		),
		"The purported command does not create an obligation and the supplied prior status is permitted or unknown; the verdict does not make the act good": (
			"El presunto mandato no crea obligación y el estatus previo dado es permitido o desconocido; "
			"el veredicto no hace bueno el acto"
		),
		"Tends to preserve all three of the community's integrity, stability, and beauty, with no established individual harm above LOW and no degrading or uncertain future effect": (
			"Tiende a preservar los tres: integridad, estabilidad y belleza de la comunidad, sin daño "
			"individual establecido por encima de LOW y sin efecto futuro degradante o incierto"
		),
		"Tends to preserve some but not all of the community's integrity, stability, and beauty while degrading none": (
			"Tiende a preservar algunos pero no todos los bienes de integridad, estabilidad y belleza de "
			"la comunidad sin degradar ninguno"
		),
		"The community goods conflict, or a preserving tendency is qualified by established individual harm above LOW or by a degrading future effect": (
			"Los bienes de la comunidad entran en conflicto, o una tendencia conservadora queda "
			"cualificada por un daño individual establecido por encima de LOW o por un efecto futuro "
			"degradante"
		),
		"Undermines the agent's happy life through injustice with detection or fear, imprudence, an empty desire, a false fear, a weakened friendship without a settled gain, or a settled loss of tranquility or bodily ease": (
			"Socava la vida feliz del agente mediante la injusticia con detección o temor, la "
			"imprudencia, un deseo vacío, un temor falso, una amistad debilitada sin una ganancia "
			"asentada, o una pérdida asentada de tranquilidad o comodidad corporal"
		),
		"Breaks the covenant of non-harm, but no detection risk or fear is supplied, so the Epicurean account identifies no disturbance that makes the choice unchoiceworthy for the agent; this is the sensible-knave limit": (
			"Rompe el pacto de no dañar, pero no se suministra riesgo de detección ni temor, así que el "
			"relato epicúreo no identifica ninguna perturbación que haga la elección indigna de "
			"elección para el agente; este es el límite del bribón sensato"
		),
		"The mode affirms the agent's freedom and others' freedom, or the critical figure owns a limited project without denying either, while acknowledging the situation's ambiguity": (
			"El modo afirma la libertad del agente y la de los demás, o la figura crítica asume un "
			"proyecto limitado sin negar ninguna de las dos, reconociendo la ambigüedad de la situación"
		),
		"The situation is genuinely constrained, the agent refuses ambiguity, or a self-regarding mode does not affirm others' freedom; the tradition's judgment is not a clean endorsement or condemnation": (
			"La situación está genuinamente restringida, el agente rechaza la ambigüedad, o un modo "
			"interesado no afirma la libertad de los demás; el juicio de la tradición no es una "
			"aprobación ni una condena limpias"
		),
		"The supplied premises do not settle the freedom judgment; the engine does not infer bad faith from a mode report alone": (
			"Las premisas dadas no resuelven el juicio de libertad; el motor no infiere mala fe de un "
			"mero informe de modo"
		),
		"Required (farḍ/wājib) by the assessed revealed ruling; the epistemic strength of the evidence is reported separately": "Exigido (farḍ/wājib) por el dictamen revelado evaluado; la fuerza epistémica de la evidencia se informa por separado",
		"Recommended (mustaḥabb) by the assessed revealed ruling; it is not required, whatever the strength of the evidence": "Recomendado (mustaḥabb) por el dictamen revelado evaluado; no es obligatorio, cualquiera que sea la fuerza de la evidencia",
		"Disapproved (makrūh) by the assessed revealed ruling; it is not forbidden, whatever the strength of the evidence": "Desaprobado (makrūh) por el dictamen revelado evaluado; no está prohibido, cualquiera que sea la fuerza de la evidencia",
		"Forbidden (ḥarām) by the assessed revealed ruling; the epistemic strength of the evidence is reported separately": "Prohibido (ḥarām) por el dictamen revelado evaluado; la fuerza epistémica de la evidencia se informa por separado",
		"Retained public vocabulary for a scope marker; the corrected rule does not produce it, because an opposing reason judgment does not create an interpretive conflict on the declared Ashʿarī reading": (
			"Vocabulario público conservado para un marcador de alcance; la regla corregida no lo "
			"produce, porque un juicio de razón opuesto no crea un conflicto interpretativo en la "
			"lectura asharí declarada"
		),
		"The act fails the standard of carefulness through negligence or insufficient care, although no injury was completed": (
			"El acto no alcanza el estándar de cuidado por negligencia o cuidado insuficiente, aunque no "
			"se completó ningún daño"
		),
		"A harm violates the agent's undertaken vow: under the full vow, harm to a sentient animal or significant or avoidable harm; under the lay vow, a foreseen or negligent killing of a mobile being": (
			"Un daño viola el voto asumido por el agente: bajo el voto completo, daño a un animal "
			"sensible o daño significativo o evitable; bajo el voto laico, una muerte prevista o "
			"negligente de un ser móvil"
		),
		"The maxim or policy fails an imperfect duty: it cannot be willed as universal law, or humanity's obligatory ends are not adopted. The failure is at the level of the maxim. An imperfect duty is wide, so the particular act or omission may still be permitted; this verdict records the policy-level failure, not an act-level prohibition.": (
			"La máxima o política incumple un deber imperfecto: no puede quererse como ley universal, o "
			"no se adoptan los fines obligatorios de la humanidad. El fallo está en la máxima. Un "
			"deber imperfecto es amplio, así que el acto u omisión particular aún puede estar "
			"permitido; este veredicto registra el fallo a nivel de la política, no una prohibición a "
			"nivel del acto."
		),
		"Promotes both the well-being of the body and the well-being of the soul, the twofold object of the Law; the soul is superior in rank": (
			"Promueve tanto el bienestar del cuerpo como el del alma, el doble objeto de la Ley; el "
			"alma es superior en rango"
		),
		"Promotes the well-being of the body, which is anterior in time but inferior in rank; it neither promotes nor harms the soul": (
			"Promueve el bienestar del cuerpo, que es anterior en el tiempo pero inferior en rango; ni "
			"promueve ni daña el alma"
		),
		"Promotes the well-being of the soul, which Guide III.27 ranks superior; it neither promotes nor harms the body": (
			"Promueve el bienestar del alma, que la Guía III.27 considera superior; ni promueve ni daña "
			"el cuerpo"
		),
		"Promotes the inferior well-being of the body while harming the superior well-being of the soul; because Guide III.27 ranks the soul superior, the engine reports this as bad": (
			"Promueve el bienestar inferior del cuerpo mientras daña el bienestar superior del alma; "
			"como la Guía III.27 considera superior el alma, el motor lo reporta como malo"
		),
		"Promotes the superior well-being of the soul while harming the inferior well-being of the body; because Guide III.27 ranks the soul superior, the engine reports this as good": (
			"Promueve el bienestar superior del alma mientras daña el bienestar inferior del cuerpo; "
			"como la Guía III.27 considera superior el alma, el motor lo reporta como bueno"
		),
		"A commanded detail whose rationale is only at the class level, with no reported harm to either perfection; obedience binds, but the detail is not independently rational": (
			"Un detalle mandado cuya razón solo opera a nivel de clase, sin daño reportado a ninguna de "
			"las dos perfecciones; la obediencia obliga, pero el detalle no es independientemente "
			"racional"
		),
		"The supplied legal status and the perfection profile contradict: a commanded act is assessed to harm at least one perfection; the engine reports the conflict rather than overrule either": (
			"El estatus legal suministrado y el perfil de perfección se contradicen: se evalúa que un "
			"acto mandado daña al menos una perfección; el motor reporta el conflicto en lugar de "
			"anular cualquiera de los dos"
		),
		"Leaves an affected group worse off while the total is zero or positive; that aggregate is not benefit to all (yi)": (
			"Deja a un grupo afectado en peor situación mientras el total es cero o positivo; ese "
			"agregado no es beneficio para todos (yi)"
		),
		"A fallible, warranted experimental response to a problematic situation that leaves inquiry open and inclusively resolves plural demands, with consequences tested or adequate available evidence for acting": (
			"Una respuesta experimental falible y justificada a una situación problemática que mantiene "
			"abierta la indagación y resuelve inclusivamente demandas plurales, con consecuencias "
			"probadas o evidencia disponible suficiente para actuar"
		),
		"Inquiry is underway and fallibly held, but the consequences are not yet observed and the available evidence is not adequate to warrant acting": (
			"La indagación está en curso y se sostiene faliblemente, pero las consecuencias aún no se "
			"observan y la evidencia disponible no basta para justificar la actuación"
		),
		"The asserted claim-right, power, or immunity is infringed without a sufficient supplied justification or priority rule": (
			"Se infringe el derecho de reclamación, poder o inmunidad alegado sin una justificación "
			"suministrada suficiente ni una regla de prioridad"
		),
		"The supplied priority rule selects the asserted right as prevailing, but the asserted right is still infringed; priority does not erase the infringement": (
			"La regla de prioridad suministrada selecciona el derecho alegado como prevaleciente, pero "
			"el derecho alegado sigue infringido; la prioridad no borra la infracción"
		),
		"No listed violated duty outweighs the upheld duties; the act is prima facie right, not all-things-considered right. The case explanation states whether it is prima facie permitted or includes a prima facie required component.": (
			"Ningún deber violado de la lista supera a los deberes cumplidos; el acto es prima facie "
			"correcto, no correcto consideradas todas las cosas. La explicación del caso indica si está "
			"prima facie permitido o incluye un componente prima facie exigido."
		),
		"An appropriate action (kathēkon) that fits nature and is morally good, but falls short of the sage's right action (katorthōma): the report lacks reservation or the sage's perfect understanding": (
			"Una acción apropiada (kathēkon) conforme a la naturaleza y moralmente buena, pero que no "
			"alcanza la acción recta del sabio (katorthōma): al informe le falta la reserva o la "
			"comprensión perfecta del sabio"
		),
		"An event outside the agent's control; the question of a virtuous use of an indifferent does not arise, so this is not a moral verdict": (
			"Un suceso fuera del control del agente; no surge la cuestión del uso virtuoso de un "
			"indiferente, así que este no es un veredicto moral"
		),
	},
}


def localized_value(value: str, kind: str, locale: str) -> str:
	"""Return the canonical label with its display gloss, when one exists."""
	labels = LABELS.get(locale, LABELS["en-US"])
	gloss_maps: dict[str, dict[str, str]] = {
		"models": labels["models"],
		"types": labels["types"],
		"verdicts": labels["verdicts"],
		"cores": labels["cores"],
	}
	gloss = gloss_maps.get(kind, {}).get(value)
	if not gloss:
		return value
	return f"{value}{labels['open']}{gloss}{labels['close']}"
