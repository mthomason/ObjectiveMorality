---
layout: landing
lang: es-419
locale: es_419
title: "Agregar un framework"
description: "Construye un motor tipado con definición de premisa, vista de premisas, contrato, tipo de veredicto, registro y evaluación de un caso evaluado."
permalink: /es/guides/add-a-framework/
---

# Agregar un framework

Un motor lee una vista de premisas pequeña y tipada y devuelve un veredicto. El contrato de premisas
es público: nombra cada hoja que lee el motor, la definición que valida cada valor y la
interpretación que el motor le da.

Esta guía extiende el modelo filosófico sin exigir conocer las interioridades del ejecutor. El
ejemplo completo usa las APIs 0.6 del árbol de desarrollo.

## Las piezas

1. **Un tipo de veredicto** hereda de `PhilosophicalMoralValue` y asigna cada miembro al núcleo
   compartido `GOOD`/`BAD`/`NEUTRAL`.
2. **Una definición de premisa** es un `PremiseDefinition` estable para una hoja que lee el motor.
   Reutiliza una definición integrada cuando coinciden clave, tipo, dominio, propietario y
   `semantics_id`. Define una nueva cuando el significado sea distinto.
3. **Una vista tipada** es un dataclass congelado que solo nombra las hojas que lee el motor.
4. **Un contrato de motor** vincula cada campo de la vista a una definición y declara los tipos de
   vista y veredicto.
5. **El motor** implementa `evaluate_case(action, premises)` sobre la vista.

## Ejemplo completo

El ejemplo estoico reutiliza `consequences.net_flourishing` y añade una premisa booleana propia,
`custom.stoic_control`. La premisa propia es necesaria porque ninguna definición integrada expresa
si el resultado está bajo el control del agente.

```python
{% include generated/examples/add_framework.py.txt %}
```

Ejecuta:

```sh
python3 docs/assets/examples/add_framework.py
```

Resultado esperado:

{% include generated/add-framework-output.md %}

El motor declara su contrato en la clase. El registro en este ejecutor no modifica el registro del
paquete:

```python
runner = MoralEngineRunner()
runner.register_engine("Stoic", StoicEngine())
runner.select(["stoic"])
```

`run_case` evalúa el `AssessedCase` mediante la vista tipada. El ejemplo aporta valores exactos para
la premisa compartida y la propia. Si falta la premisa propia, el motor queda indeterminado en lugar
de inventar un valor.

## Premisas compartidas y definiciones distintas

Una definición es compatible cuando coinciden clave, versión, tipo, restricción de dominio,
propietario y `semantics_id`. Reutiliza `PREMISE_NET_FLOURISHING` solo mientras tu motor use el mismo
significado. Si necesitas otro significado, tipo, dominio o propietario, define una clave y un
`semantics_id` distintos; la composición rechaza una redefinición incompatible de una premisa
integrada.

Debes aportar la definición propia donde se construya o valide la evaluación:

```python
case = AssessedCase.from_entries(
	"returned_wallet",
	{...},
	[PREMISE_NET_FLOURISHING, CONTROL],
)
```

## Identidad de implementación

Un motor propio se registra en un solo ejecutor y tiene `canonical: false` en el documento de
resultado de perfil. Su identificador de implementación nombra la clase (en un script, normalmente
`__main__:StoicEngine`). La revisión del código fuente del paquete cubre solo los motores integrados,
así que la entrada del perfil tiene `revision_covered: false`. La reproducción requiere la
implementación y las definiciones propias; la revisión no es una firma de autenticación.

## Incorporarlo al paquete

Para añadir un motor canónico al paquete:

1. Añade las definiciones nuevas a `morals/philosophy/contracts.py`.
2. Añade la vista tipada a `morals/philosophy/premise_views.py`.
3. Añade el tipo de veredicto a `morals/philosophy/values.py`.
4. Define el `EngineContract` en `morals/philosophy/contracts.py`.
5. Implementa el motor en `morals/philosophy/traditions/` y declara su contrato.
6. Expórtalo desde el paquete de tradiciones, `morals/philosophy/__init__.py` y la raíz.
7. Añade un `EngineRegistration` a `DEFAULT_ENGINE_REGISTRY` con un ID de implementación estable.
8. Añade el módulo a `ENGINE_FILES` en `morals/adapters/revision.py`.
9. Añade pruebas para cada veredicto, la concordancia contrato/vista, el orden del registro, la
   selección y los documentos generados.
10. Ejecuta `python3 -m scripts.generate_docs` y `python3 -m scripts.check`.

El ID y el nombre visible se convierten en identidades públicas. No los renombres tras publicar.

## No añadas deberes sin cuidado

`DutyType` es cerrado. Sus siete miembros son los deberes prima facie de Ross, y los pesos rossianos
dependen de ellos. Si un motor necesita otra obligación, dale su propia premisa y campo en lugar de
extender `DutyType`.

`RelationshipType` e `ImpactSubject` alimentan la regla de cuidado. Una relación nueva sin peso cae a
0.5; añade el peso, las pruebas y la entrada de referencia de forma deliberada.

## Comprobaciones de consistencia

Las comprobaciones canónicas están en `morals/philosophy/consistency.py` y declaran los motores y
premisas que necesitan. Un motor propio no necesita una comprobación. Si hace una afirmación que
debería compararse con otro modelo, añádela allí y mantenla informativa, no como un error.

## Lista de verificación

- [ ] El motor devuelve su tipo de veredicto declarado, nunca una cadena ni `None`.
- [ ] `to_core()` asigna cada miembro a `GOOD`, `BAD` o `NEUTRAL`.
- [ ] La vista contiene solo hojas documentadas y coincide con los enlaces del contrato.
- [ ] Las definiciones compartidas solo se reutilizan cuando el significado es realmente compartido.
- [ ] Las definiciones propias se aportan al construir y validar evaluaciones.
- [ ] El registro y la selección tienen pruebas.
- [ ] La identidad de implementación y la cobertura de revisión se describen con honestidad.
- [ ] `python3 -m scripts.check` pasa.

## Páginas relacionadas

- [Contratos de premisas y evaluaciones]({{ '/design/premise-contracts/' | relative_url }}) (inglés).
- [Empezar con la versión 0.6]({{ '/es/guides/getting-started/' | relative_url }}).
- [Referencia del proyecto]({{ '/es/reference/' | relative_url }}).
