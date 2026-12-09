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
			"Buddhist": "佛教",
			"Confucian": "儒家",
			"Kantian": "康德式",
			"Mohist": "墨家",
			"Natural Law": "自然法",
			"Utilitarian": "功利主义",
			"Aristotelian": "亚里士多德式",
			"Contractualist": "契约主义",
			"Rossian": "罗斯式",
			"Nietzschean": "尼采式",
			"Ethics of Care": "关怀伦理",
			"Rawlsian": "罗尔斯式",
			"Stoic": "斯多亚",
			"Ubuntu": "乌班图",
		},
		"types": {
			"AristotelianMoralValue": "亚里士多德式",
			"BuddhistMoralValue": "佛教",
			"ConfucianMoralValue": "儒家",
			"MohistMoralValue": "墨家",
			"NaturalLawMoralValue": "自然法",
			"CareMoralValue": "关怀伦理",
			"ContractualistMoralValue": "契约主义",
			"KantianMoralValue": "康德式",
			"NietzscheanMoralValue": "尼采式",
			"RawlsianMoralValue": "罗尔斯式",
			"RossianMoralValue": "罗斯式",
			"UtilitarianMoralValue": "功利主义",
			"KantianMoralVerdict": "康德式",
			"RawlsianInstitutionalVerdict": "罗尔斯式",
			"StoicMoralValue": "斯多亚",
			"UbuntuMoralValue": "乌班图",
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
			"Buddhist": "budista",
			"Confucian": "confuciano",
			"Kantian": "kantiano",
			"Mohist": "mohista",
			"Natural Law": "ley natural",
			"Utilitarian": "utilitarista",
			"Aristotelian": "aristotélico",
			"Contractualist": "contractualista",
			"Rossian": "rossiano",
			"Nietzschean": "nietzscheano",
			"Ethics of Care": "ética del cuidado",
			"Rawlsian": "rawlsiano",
			"Stoic": "estoico",
			"Ubuntu": "ubuntu",
		},
		"types": {
			"AristotelianMoralValue": "aristotélico",
			"BuddhistMoralValue": "budista",
			"ConfucianMoralValue": "confuciano",
			"MohistMoralValue": "mohista",
			"NaturalLawMoralValue": "ley natural",
			"CareMoralValue": "ética del cuidado",
			"ContractualistMoralValue": "contractualista",
			"KantianMoralValue": "kantiano",
			"NietzscheanMoralValue": "nietzscheano",
			"RawlsianMoralValue": "rawlsiano",
			"RossianMoralValue": "rossiano",
			"UtilitarianMoralValue": "utilitarista",
			"KantianMoralVerdict": "kantiano",
			"RawlsianInstitutionalVerdict": "rawlsiano",
			"StoicMoralValue": "estoico",
			"UbuntuMoralValue": "ubuntu",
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
		"Passes the categorical imperative test (universalizable without contradiction)": (
			"通过绝对命令检验（可无矛盾地普遍化）"
		),
		"Fails the categorical imperative test (cannot be universalized without contradiction)": (
			"未通过绝对命令检验（无法无矛盾地普遍化）"
		),
		"Life-affirming master virtue (noble, powerful)": "肯定生命的主人德性（高贵、有力）",
		"Life-denying master vice (contemptible, weak)": "否定生命的主人恶习（可鄙、软弱）",
		"Slave virtue (meek, humble, pious)": "奴隶德性（温顺、谦卑、虔诚）",
		"Slave vice (proud, powerful, 'evil')": "奴隶恶习（骄傲、有力、“邪恶”）",
		"Promotes fair social arrangements (just)": "促进公平的社会安排（正义）",
		"Creates or maintains unfair inequality (unjust)": "制造或维持不公平的不平等（不正义）",
		"Neutral impact on social justice": "对社会正义的影响中性",
		"All-things-considered duty fulfilled: The balance of prima facie duties favors this action": (
			"经全面考虑的义务得到履行：初显义务的权衡支持这一行动"
		),
		"All-things-considered duty violated: The balance of prima facie duties prohibits this action": (
			"经全面考虑的义务遭到违反：初显义务的权衡禁止这一行动"
		),
		"Genuine moral dilemma: Competing prima facie duties are too closely balanced to determine an all-things-considered duty": (
			"真正的道德困境：相互竞争的初显义务势均力敌，无法确定经全面考虑的义务"
		),
		"Produces net positive utility/consequences": "产生正向净效用/后果",
		"Produces net negative utility/consequences": "产生负向净效用/后果",
		"Neutral impact on overall utility": "对总体效用的影响中性",
		"A non-harmful intention with no unskillful root, no foreseeable net harm, and no precept breach; kusala in this reading": (
			"无害的意图，无不善根，无可预见的净伤害，且不违犯戒律；在此解读中为善（kusala）"
		),
		"Some skillful and some unskillful features: a good intention combined with harm or a precept breach, a mixed aim, or a self-serving aim with a brahmavihāra": (
			"兼具善与不善的特征：善意伴随伤害或犯戒、混合的意图，或带有梵住的自我服务意图"
		),
		"Rooted in greed, hatred, or delusion, or aiming at harm; akusala in this reading regardless of the act's outward result": (
			"根植于贪、嗔或痴，或意图伤害；在此解读中，无论外在结果如何，皆为不善（akusala）"
		),
		"Violates a perfect duty: the maxim cannot be conceived as universal law, or humanity is treated merely as a means": (
			"违反完全义务：准则无法被设想为普遍法则，或人性仅被当作手段"
		),
		"Fails an imperfect duty: the maxim cannot be willed as universal law, or humanity's obligatory ends are not adopted": (
			"未履行不完全义务：准则无法被意愿为普遍法则，或未采纳人性的必然目的"
		),
		"Required by a perfect duty and done from duty (moral worth)": (
			"完全义务所要求，且出于义务而做（道德价值）"
		),
		"Required by a perfect duty, but done from inclination or self-interest (legality without moral worth)": (
			"完全义务所要求，但出于偏好或自利而做（合乎法则而无道德价值）"
		),
		"Permitted and done from duty (moral worth)": "被允许，且出于义务而做（道德价值）",
		"Permitted, but done from inclination or self-interest (legality without moral worth)": (
			"被允许，但出于偏好或自利而做（合乎法则而无道德价值）"
		),
		"A right action (katorthōma): the agent uses the indifferent correctly, with reservation, and with due concern for others": (
			"正当行动（katorthōma）：行为者正确地运用中性之物，带有保留，并适当关心他人"
		),
		"An appropriate action (kathēkon) that fits nature but is not yet a virtuous right action": (
			"合宜行动（kathēkon）：合乎自然，但尚非有德的正当行动"
		),
		"A wrong action (hamartēma): false valuation, passion, or injustice": (
			"错误行动（hamartēma）：错误评价、激情或不义"
		),
		"Outside the agent's control; not thereby virtuous or vicious": (
			"不在行为者控制之内；并不因此有德或恶"
		),
		"Promotes shared identity grounded on good-will, without denying anyone's standing or harming members' flourishing": (
			"促进以善意为基础的共同身份，不否认任何人的地位，也不损害成员的福祉"
		),
		"Strengthens good-will without weakening shared identity; Metz treats solidarity as morally valuable on its own": (
			"增强善意而不削弱共同身份；梅茨认为团结本身具有道德价值"
		),
		"Strengthens a common identity without strengthening good-will; a 'we' that does not yet act for others' sake": (
			"增强共同身份而未增强善意；一个尚未为他人而行动的“我们”"
		),
		"Strengthens communal ties while setting back members' basic flourishing; not a full harmonious relationship": (
			"增强共同体纽带，却损害成员的基本福祉；并非完全的和谐关系"
		),
		"Weakens shared identity or good-will, encouraging division or ill-will": (
			"削弱共同身份或善意，助长分裂或恶意"
		),
		"Denies someone's standing as a person; a stronger in-group bond cannot make that right": (
			"否认某人作为人的地位；更强的群体内纽带不能使之正当"
		),
		"Leaves shared identity and good-will unchanged; neither promotes nor damages": (
			"不改变共同身份与善意；既不促进也不损害"
		),
		"The basic structure satisfies the two principles of justice": "基本结构满足两项正义原则",
		"The basic structure violates a principle of justice": "基本结构违反某项正义原则",
		"The object is not part of the basic structure; no justice verdict applies": (
			"该对象不属于基本结构；不适用正义判断"
		),
		"Acts with humane concern, ritual and role fit, and rightness over advantage": (
			"以仁心行动，合乎礼与角色，并以义而非利为先"
		),
		"Keeps the ritual and role form but lacks humane concern": (
			"保持礼与角色的形式，但缺乏仁心"
		),
		"Acts with humane concern and rightness but without the fitting ritual form": (
			"以仁心与义行动，但缺乏合宜的礼的形式"
		),
		"Chooses advantage over rightness": "选择利而非义",
		"Fails the filial and elder obligations that root the tradition's ethics": (
			"未能履行作为该传统伦理根基的孝与敬老义务"
		),
		"Extends care without the graded priority of kin that the implemented reading requires": (
			"推广关怀，却未体现所实现解读要求的亲疏差等"
		),
		"Aims at rightness but is neither humane nor ritually formed": (
			"意在以义行动，但既不仁也不合礼"
		),
		"Object and circumstances are rightly ordered and no disordered end is intended": (
			"对象与处境合序，且无意追求失序的目的"
		),
		"Object, end, and good at stake are indifferent; natural law neither commands nor forbids": (
			"对象、目的与所涉善均为中性；自然法既不命令也不禁止"
		),
		"A proportionate, unavoidable harm to a basic good is foreseen as a side effect": (
			"预见对基本善的相称且不可避免的伤害仅作为副作用"
		),
		"The act's object is a privation of a basic human good; a good end cannot justify it": (
			"行为对象是对基本人类善的剥夺；善的目的不能使之正当"
		),
		"The object is not disordered, but the intended end is a privation of a basic good": (
			"对象并非失序，但所意图的目的却是对基本善的剥夺"
		),
		"A basic good is destroyed or damaged as the means to the intended end": (
			"基本善被摧毁或损害，作为实现所意图目的的手段"
		),
		"A foreseen harm is disproportionate or avoidable by a less harmful alternative": (
			"预见的伤害不相称，或可通过伤害更小的替代方案避免"
		),
		"Inclusive care promotes benefit for all; the action is right (yi)": (
			"兼爱促进天下人之利；该行动为义"
		),
		"Benefits all, but its graded care falls short of inclusive care": (
			"有益于所有人，但其差等之爱未达兼爱"
		),
		"The claimed benefit is not established by precedent or evidence": (
			"所声称的利益未得到先例或证据的证成"
		),
		"Neither benefits nor harms; it does not meet the benefit standard": (
			"既无益也无害；不符合利益标准"
		),
		"Produces net harm to all; it is not right (yi)": "对所有人产生净伤害；不义",
		"Excludes others from moral concern; it is not right (yi)": (
			"将他人排除在道德关切之外；不义"
		),
		"Aggressive war against another state; it is not right (yi)": ("对他国发动侵略战争；不义"),
	},
	"es-419": {
		"Excellence of character (right action + right desire)": (
			"Excelencia de carácter (acción correcta + deseo correcto)"
		),
		"Corruption of character (wrong action + wrong desire)": (
			"Corrupción del carácter (acción incorrecta + deseo incorrecto)"
		),
		"Self-control (right action + wrong desire)": "Autocontrol (acción correcta + deseo incorrecto)",
		"Weakness of will (wrong action + right desire)": (
			"Debilidad de la voluntad (acción incorrecta + deseo correcto)"
		),
		"Nurtures and maintains caring relationships": "Nutre y mantiene relaciones de cuidado",
		"Harms or exploits relationships": "Daña o explota las relaciones",
		"Neutral impact on relationships": "Impacto neutral en las relaciones",
		"Reasonable persons could not reject this principle": (
			"Personas razonables no podrían rechazar este principio"
		),
		"Reasonable persons would reject this principle": (
			"Personas razonables rechazarían este principio"
		),
		"Passes the categorical imperative test (universalizable without contradiction)": (
			"Supera la prueba del imperativo categórico (universalizable sin contradicción)"
		),
		"Fails the categorical imperative test (cannot be universalized without contradiction)": (
			"Falla la prueba del imperativo categórico (no puede universalizarse sin contradicción)"
		),
		"Life-affirming master virtue (noble, powerful)": (
			"Virtud del amo que afirma la vida (noble, poderosa)"
		),
		"Life-denying master vice (contemptible, weak)": (
			"Vicio del amo que niega la vida (despreciable, débil)"
		),
		"Slave virtue (meek, humble, pious)": "Virtud del esclavo (mansa, humilde, piadosa)",
		"Slave vice (proud, powerful, 'evil')": "Vicio del esclavo (orgulloso, poderoso, «malvado»)",
		"Promotes fair social arrangements (just)": "Promueve arreglos sociales justos (justo)",
		"Creates or maintains unfair inequality (unjust)": (
			"Crea o mantiene desigualdad injusta (injusto)"
		),
		"Neutral impact on social justice": "Impacto neutral en la justicia social",
		"All-things-considered duty fulfilled: The balance of prima facie duties favors this action": (
			"Deber considerado en su totalidad cumplido: el equilibrio de deberes prima facie "
			"favorece esta acción"
		),
		"All-things-considered duty violated: The balance of prima facie duties prohibits this action": (
			"Deber considerado en su totalidad violado: el equilibrio de deberes prima facie "
			"prohíbe esta acción"
		),
		"Genuine moral dilemma: Competing prima facie duties are too closely balanced to determine an all-things-considered duty": (
			"Dilema moral genuino: los deberes prima facie en competencia están demasiado "
			"equilibrados para determinar un deber considerado en su totalidad"
		),
		"Produces net positive utility/consequences": "Produce utilidad/consecuencias netas positivas",
		"Produces net negative utility/consequences": "Produce utilidad/consecuencias netas negativas",
		"Neutral impact on overall utility": "Impacto neutral en la utilidad general",
		"A non-harmful intention with no unskillful root, no foreseeable net harm, and no precept breach; kusala in this reading": (
			"Una intención no dañina, sin raíz no hábil, sin daño neto previsible y sin violar "
			"un precepto; kusala en esta lectura"
		),
		"Some skillful and some unskillful features: a good intention combined with harm or a precept breach, a mixed aim, or a self-serving aim with a brahmavihāra": (
			"Rasgos hábiles e inhábiles: una buena intención junto con daño o violación de un "
			"precepto, un propósito mixto, o un propósito egoísta con un brahmavihāra"
		),
		"Rooted in greed, hatred, or delusion, or aiming at harm; akusala in this reading regardless of the act's outward result": (
			"Enraizado en la codicia, el odio o la ilusión, o dirigido al daño; akusala en "
			"esta lectura, independientemente del resultado externo"
		),
		"Violates a perfect duty: the maxim cannot be conceived as universal law, or humanity is treated merely as a means": (
			"Viola un deber perfecto: la máxima no puede concebirse como ley universal, o "
			"la humanidad se trata meramente como medio"
		),
		"Fails an imperfect duty: the maxim cannot be willed as universal law, or humanity's obligatory ends are not adopted": (
			"Incumple un deber imperfecto: la máxima no puede quererse como ley universal, "
			"o no se adoptan los fines obligatorios de la humanidad"
		),
		"Required by a perfect duty and done from duty (moral worth)": (
			"Exigido por un deber perfecto y hecho por deber (valor moral)"
		),
		"Required by a perfect duty, but done from inclination or self-interest (legality without moral worth)": (
			"Exigido por un deber perfecto, pero hecho por inclinación o interés propio "
			"(legalidad sin valor moral)"
		),
		"Permitted and done from duty (moral worth)": "Permitido y hecho por deber (valor moral)",
		"Permitted, but done from inclination or self-interest (legality without moral worth)": (
			"Permitido, pero hecho por inclinación o interés propio (legalidad sin valor moral)"
		),
		"A right action (katorthōma): the agent uses the indifferent correctly, with reservation, and with due concern for others": (
			"Una acción recta (katorthōma): el agente usa lo indiferente correctamente, "
			"con reserva y con la debida consideración hacia los demás"
		),
		"An appropriate action (kathēkon) that fits nature but is not yet a virtuous right action": (
			"Una acción apropiada (kathēkon) conforme a la naturaleza, pero todavía no "
			"una acción recta virtuosa"
		),
		"A wrong action (hamartēma): false valuation, passion, or injustice": (
			"Una acción errónea (hamartēma): valoración falsa, pasión o injusticia"
		),
		"Outside the agent's control; not thereby virtuous or vicious": (
			"Fuera del control del agente; no por ello virtuoso o vicioso"
		),
		"Promotes shared identity grounded on good-will, without denying anyone's standing or harming members' flourishing": (
			"Promueve una identidad compartida basada en la buena voluntad, sin negar la "
			"posición de nadie ni dañar el florecimiento de sus miembros"
		),
		"Strengthens good-will without weakening shared identity; Metz treats solidarity as morally valuable on its own": (
			"Fortalece la buena voluntad sin debilitar la identidad compartida; Metz "
			"considera que la solidaridad tiene valor moral por sí misma"
		),
		"Strengthens a common identity without strengthening good-will; a 'we' that does not yet act for others' sake": (
			"Fortalece una identidad común sin fortalecer la buena voluntad; un «nosotros» "
			"que aún no actúa por el bien de los demás"
		),
		"Strengthens communal ties while setting back members' basic flourishing; not a full harmonious relationship": (
			"Fortalece los lazos comunitarios pero retrocede el florecimiento básico de sus "
			"miembros; no es una relación plenamente armoniosa"
		),
		"Weakens shared identity or good-will, encouraging division or ill-will": (
			"Debilita la identidad compartida o la buena voluntad, fomentando la división "
			"o la mala voluntad"
		),
		"Denies someone's standing as a person; a stronger in-group bond cannot make that right": (
			"Niega la posición de alguien como persona; un vínculo más fuerte dentro del "
			"grupo no puede hacerlo correcto"
		),
		"Leaves shared identity and good-will unchanged; neither promotes nor damages": (
			"No altera la identidad compartida ni la buena voluntad; ni promueve ni daña"
		),
		"The basic structure satisfies the two principles of justice": (
			"La estructura básica satisface los dos principios de justicia"
		),
		"The basic structure violates a principle of justice": (
			"La estructura básica viola un principio de justicia"
		),
		"The object is not part of the basic structure; no justice verdict applies": (
			"El objeto no forma parte de la estructura básica; no se aplica un juicio de justicia"
		),
		"Acts with humane concern, ritual and role fit, and rightness over advantage": (
			"Actúa con preocupación humana, ajuste ritual y de rol, y rectitud antes que ventaja"
		),
		"Keeps the ritual and role form but lacks humane concern": (
			"Mantiene la forma ritual y de rol, pero carece de preocupación humana"
		),
		"Acts with humane concern and rightness but without the fitting ritual form": (
			"Actúa con preocupación humana y rectitud, pero sin la forma ritual adecuada"
		),
		"Chooses advantage over rightness": "Elige la ventaja sobre la rectitud",
		"Fails the filial and elder obligations that root the tradition's ethics": (
			"Incumple las obligaciones filiales y hacia los mayores que enraízan "
			"la ética de la tradición"
		),
		"Extends care without the graded priority of kin that the implemented reading requires": (
			"Extiende el cuidado sin la prioridad graduada de los parientes que exige "
			"la lectura implementada"
		),
		"Aims at rightness but is neither humane nor ritually formed": (
			"Apunta a la rectitud, pero no es humano ni está formado ritualmente"
		),
		"Object and circumstances are rightly ordered and no disordered end is intended": (
			"El objeto y las circunstancias están bien ordenados y no se pretende "
			"un fin desordenado"
		),
		"Object, end, and good at stake are indifferent; natural law neither commands nor forbids": (
			"El objeto, el fin y el bien en juego son indiferentes; la ley natural ni "
			"manda ni prohíbe"
		),
		"A proportionate, unavoidable harm to a basic good is foreseen as a side effect": (
			"Se prevé un daño proporcionado e inevitable a un bien básico como efecto secundario"
		),
		"The act's object is a privation of a basic human good; a good end cannot justify it": (
			"El objeto del acto es una privación de un bien humano básico; un buen fin "
			"no puede justificarlo"
		),
		"The object is not disordered, but the intended end is a privation of a basic good": (
			"El objeto no está desordenado, pero el fin pretendido es una privación "
			"de un bien básico"
		),
		"A basic good is destroyed or damaged as the means to the intended end": (
			"Un bien básico es destruido o dañado como medio para el fin pretendido"
		),
		"A foreseen harm is disproportionate or avoidable by a less harmful alternative": (
			"El daño previsto es desproporcionado o evitable mediante una alternativa menos dañina"
		),
		"Inclusive care promotes benefit for all; the action is right (yi)": (
			"El cuidado inclusivo promueve el beneficio de todos; la acción es correcta (yi)"
		),
		"Benefits all, but its graded care falls short of inclusive care": (
			"Beneficia a todos, pero su cuidado graduado no alcanza el cuidado inclusivo"
		),
		"The claimed benefit is not established by precedent or evidence": (
			"El beneficio alegado no está establecido por precedente o evidencia"
		),
		"Neither benefits nor harms; it does not meet the benefit standard": (
			"Ni beneficia ni daña; no cumple el estándar de beneficio"
		),
		"Produces net harm to all; it is not right (yi)": (
			"Produce daño neto a todos; no es correcto (yi)"
		),
		"Excludes others from moral concern; it is not right (yi)": (
			"Excluye a otros de la consideración moral; no es correcto (yi)"
		),
		"Aggressive war against another state; it is not right (yi)": (
			"Guerra agresiva contra otro Estado; no es correcto (yi)"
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
