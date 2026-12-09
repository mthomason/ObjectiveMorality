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
			"Kantian": "康德式",
			"Utilitarian": "功利主义",
			"Aristotelian": "亚里士多德式",
			"Contractualist": "契约主义",
			"Rossian": "罗斯式",
			"Nietzschean": "尼采式",
			"Ethics of Care": "关怀伦理",
			"Rawlsian": "罗尔斯式",
		},
		"types": {
			"AristotelianMoralValue": "亚里士多德式",
			"BuddhistMoralValue": "佛教",
			"CareMoralValue": "关怀伦理",
			"ContractualistMoralValue": "契约主义",
			"KantianMoralValue": "康德式",
			"NietzscheanMoralValue": "尼采式",
			"RawlsianMoralValue": "罗尔斯式",
			"RossianMoralValue": "罗斯式",
			"UtilitarianMoralValue": "功利主义",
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
			"Kantian": "kantiano",
			"Utilitarian": "utilitarista",
			"Aristotelian": "aristotélico",
			"Contractualist": "contractualista",
			"Rossian": "rossiano",
			"Nietzschean": "nietzscheano",
			"Ethics of Care": "ética del cuidado",
			"Rawlsian": "rawlsiano",
		},
		"types": {
			"AristotelianMoralValue": "aristotélico",
			"BuddhistMoralValue": "budista",
			"CareMoralValue": "ética del cuidado",
			"ContractualistMoralValue": "contractualista",
			"KantianMoralValue": "kantiano",
			"NietzscheanMoralValue": "nietzscheano",
			"RawlsianMoralValue": "rawlsiano",
			"RossianMoralValue": "rossiano",
			"UtilitarianMoralValue": "utilitarista",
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
