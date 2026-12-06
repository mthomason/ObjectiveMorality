---
layout: landing
lang: es-419
locale: es_419
title: "Agregar un framework"
description: "Implementa un motor moral nuevo, dale un tipo de veredicto y regístralo en un ejecutor."
permalink: /es/guides/add-a-framework/
---

# Agregar un framework

Un motor es una clase pequeña con una sola tarea: leer un `MoralContext` y devolver un veredicto. El veredicto es una subclase de `PhilosophicalMoralValue` que sabe cómo asignarse al núcleo compartido `GOOD`/`BAD`/`NEUTRAL` y explicar su etiqueta.

## El contrato

Un motor hereda de `MoralEngine` e implementa:

```python
def evaluate(self, action: str, context: MoralContext) -> PhilosophicalMoralValue: ...
```

Un tipo de veredicto hereda de `PhilosophicalMoralValue` e implementa:

```python
def to_core(self) -> MoralValue: ...


def moral_quality(self) -> str: ...
```

El ejecutor guarda `value_obj` (tu miembro de enumeración), `value_str` (su etiqueta de visualización), `quality` (tu explicación) y `core` (el valor compartido). No se requiere nada más.

## Ejemplo completo

El ejemplo siguiente define un tipo de veredicto estoico y un motor estoico, registra el motor en un ejecutor e imprime su veredicto. No modifica el registro del paquete.

```python
{% include generated/examples/add_framework.py.txt %}
```

Ejecútalo desde la carpeta del proyecto:

```sh
python3 add_framework.py
```

Espera:

{% include generated/add-framework-output.md %}

El caso devuelve `INDIFFERENT` porque la acción tiene florecimiento neto cero y cooperación estable. El motor estoico considera que eso está fuera del control del agente. Una regla distinta devolvería una etiqueta distinta; el punto es que el motor es explícito sobre qué premisas lee.

## Agrega el motor al paquete

Para que el motor forme parte del registro predeterminado de ocho motores o más:

1. **Impleméntalo** en un archivo nuevo bajo `morals/philosophy/traditions/`, con el nombre de la tradición.
2. **Agrega el tipo de veredicto** a `morals/philosophy/values.py` y a su `__all__`.
3. **Vuelve a exportar la clase del motor** desde `morals/philosophy/traditions/__init__.py`, `morals/philosophy/__init__.py` y la raíz del paquete `morals/__init__.py`.
4. **Regístralo** en `MoralEngineRunner.engines` con un nombre estable. El nombre es una clave pública que usan JSON, la documentación y el código dependiente; no lo cambies después.
5. **Agrégalo al inventario de revisión** en `morals/adapters/revision.py`. `tests/test_revision.py` falla si falta un módulo de filosofía.
6. **Agrega pruebas** para cada veredicto que el motor pueda devolver, un caso que ejercite cada rama y una prueba de que el orden del registro predeterminado sigue siendo el esperado.
7. **Actualiza la documentación**: la tabla de motores, la regla de referencia, el inventario de enumeraciones y cualquier dato generado.
8. **Regenera** con `python3 -m scripts.generate_docs` y ejecuta `python3 -m scripts.check`.

Para un experimento puntual, `runner.register_engine("Stoic", StoicEngine())` es suficiente. El registro es por ejecutor; no modifica el valor predeterminado de la clase, así que las pruebas y otros llamadores no se ven afectados.

## No agregues deberes a la ligera

`DutyType` está cerrado a propósito. Sus siete miembros son los deberes prima facie de W. D. Ross, y los pesos rossianos suponen exactamente esos deberes. Agregar un miembro sin un peso correspondiente, pruebas y documentación cambiaría silenciosamente el modelo rossiano. Si tu motor necesita otro tipo de obligación, dale a tu motor su propio campo o vocabulario de veredictos en lugar de extender `DutyType`.

`RelationshipType` e `ImpactSubject` son más abiertos, pero alimentan la regla de Ethics of Care (ética del cuidado). Una relación nueva sin un peso recurre a 0.5. Agrega un peso, una prueba y una entrada de referencia cuando agregues una.

## Verificaciones de consistencia

El ejecutor registra cuatro tensiones de forma predeterminada. Un motor nuevo no necesita una verificación, pero si hace una afirmación que debería compararse con otro modelo, agrega una verificación en `_perform_consistency_checks`. Mantén la verificación informativa: el registro es una indicación para una persona, no un error.

## Lista de verificación

- [ ] El motor devuelve un `PhilosophicalMoralValue`, no una cadena.
- [ ] `to_core()` asigna cada miembro a `GOOD`, `BAD` o `NEUTRAL`.
- [ ] `moral_quality()` explica la etiqueta en el vocabulario propio del motor.
- [ ] El motor lee solo los campos que documenta.
- [ ] El nombre del registro es estable y único.
- [ ] Las pruebas cubren cada valor de retorno y el orden del registro.
- [ ] Se actualizan la referencia, el inventario generado y la documentación.
- [ ] `python3 -m scripts.check` pasa.

## Páginas relacionadas

- [Referencia del proyecto]({{ '/es/reference/' | relative_url }}) — el ejecutor, la forma del resultado y cada regla existente.
- [Agregar un caso]({{ '/es/guides/add-a-case/' | relative_url }}) — el lado de la entrada.
- [Contribuir]({{ '/es/contributing/' | relative_url }}) — configuración y estándares.
