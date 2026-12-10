---
layout: landing
lang: es-419
locale: es_419
title: "Agregar un framework"
description: "Construye un motor tipado con definición de premisa, vista de premisas, contrato, tipo de veredicto, registro y evaluación de un caso con claves."
permalink: /es/guides/add-a-framework/
---

# Agregar un framework

Un motor lee una vista de premisas pequeña y tipada y devuelve un veredicto. El contrato de premisas
es público: nombra cada hoja que lee el motor, la definición que valida cada valor y la
interpretación que el motor le da.

Esta guía extiende el modelo filosófico sin exigir conocer las interioridades del ejecutor. El
ejemplo completo usa los contratos canónicos 0.8 y documentos de caso con claves.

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

El motor ilustrativo **no** es la tradición estoica canónica. Reutiliza la definición compartida
`PREMISE_NET_UTILITY`, añade una premisa booleana propia, `custom.stoic_control`, y devuelve un tipo
de veredicto propio. La clave propia mantiene esta regla ilustrativa separada del contrato estoico
canónico, que declara su propia premisa `stoic.action_within_control` con semántica estoica.

```python
{% include generated/examples/add_framework.py.txt %}
```

Ejecútalo desde la raíz del proyecto:

```sh
python3 docs/assets/examples/add_framework.py
```

Espera:

{% include generated/add-framework-output.md %}

El motor declara su contrato en la clase. El registro en este ejecutor no modifica el registro del
paquete:

```python
runner = MoralEngineRunner()
runner.register_engine("Stoic Control", StoicControlEngine())
runner.select(["stoic_control"])
```

`parse_case_document` valida el documento con claves contra el perfil seleccionado del ejecutor, y
`run_case` lo evalúa mediante la vista tipada. El ejemplo aporta un valor exacto para la premisa
compartida (`consequences.net_utility = 3`) y otro para la propia
(`custom.stoic_control = true`). Si falta la premisa propia, el motor queda indeterminado en lugar de
inventar un valor.

## Premisas compartidas y definiciones distintas

Una definición es compatible cuando coinciden clave, versión, tipo, restricción de dominio,
propietario y `semantics_id`. Reutiliza `PREMISE_NET_UTILITY` solo mientras tu motor use el mismo
significado. Si necesitas otro significado, tipo, dominio o propietario, define una clave y un
`semantics_id` distintos; la composición rechaza una redefinición incompatible de una premisa
integrada.

Una definición propia viaja con el contrato del motor. Registra y selecciona el motor antes de
analizar el caso, para que el perfil declare la clave propia:

```python
runner = MoralEngineRunner()
runner.register_engine("Stoic Control", StoicControlEngine())
runner.select(["stoic_control"])
loaded = parse_case_document(DOCUMENT, runner.profile)
```

Un documento de caso con claves no puede incrustar una definición: sus claves de premisa deben estar
declaradas por el perfil seleccionado. La ruta de bajo nivel `AssessedCase.from_entries` también
acepta definiciones propias de forma explícita, pero el documento con claves y un perfil
seleccionado es la entrada canónica.

## Identidad de implementación

Un motor propio se registra en un solo ejecutor y tiene `canonical: false` en el documento de
resultado de perfil. Su identificador de implementación nombra la clase (en este script,
`__main__:StoicControlEngine`). La revisión del código fuente del paquete cubre solo los motores
integrados, así que la entrada del perfil tiene `revision_covered: false`. La reproducción requiere
la implementación y las definiciones propias; la revisión no es una firma de autenticación.

## Incorporarlo al paquete

Para añadir un motor canónico al paquete:

1. Añade las definiciones nuevas al módulo del motor, o a `morals/philosophy/contracts.py` cuando
   sean compartidas.
2. Añade la vista tipada donde el motor la declara, o a `morals/philosophy/premise_views.py` cuando
   sea compartida.
3. Añade el tipo de veredicto al módulo del motor o a `morals/philosophy/values.py`.
4. Define el `EngineContract` e implementa el motor en `morals/philosophy/traditions/`, declarando
   su contrato.
5. Expórtalo desde el paquete de tradiciones y las listas `__all__` correspondientes.
6. Añade un `EngineRegistration` a `CANONICAL_ENGINE_REGISTRY` en
   `morals/philosophy/canonical.py` con un ID de implementación estable.
7. Añade pruebas para cada veredicto, la concordancia contrato/vista, el orden del registro, la
   selección y los documentos generados.
8. Ejecuta `python3 -m scripts.generate_docs` y `python3 -m scripts.check`.

El ID y el nombre visible se convierten en identidades públicas. No los renombres tras publicar. La
revisión del motor descubre automáticamente cada módulo de filosofía, así que un módulo nuevo de
tradición no necesita una segunda lista.

## No añadas deberes sin cuidado

`DutyType` es cerrado. Sus siete miembros son los deberes prima facie de W. D. Ross, y los pesos
rossianos dependen de ellos. Si un motor necesita otra obligación, dale su propia premisa y campo en
lugar de extender `DutyType`.

`RelationshipType` e `ImpactSubject` alimentan la regla de cuidado. El motor corregido usa una tabla
de relaciones explícita en `morals/philosophy/traditions/ethics_of_care.py`: cada tipo de relación
tiene un sujeto cuidado declarado. Añadir una relación significa añadir su entrada en la tabla, sus
pruebas y su entrada de referencia de forma deliberada; no hay un peso de reserva silencioso.

## Comprobaciones de consistencia

Las comprobaciones canónicas están en `morals/philosophy/consistency.py` y declaran los motores y
premisas que necesitan. Un motor propio no necesita una comprobación. Si hace una afirmación que
debería compararse con otro modelo, añádela allí y mantenla informativa, no como un error.

## Lista de verificación

- [ ] El motor devuelve su tipo de veredicto declarado, nunca una cadena ni `None`.
- [ ] `to_core()` asigna cada miembro a `GOOD`, `BAD` o `NEUTRAL`.
- [ ] La vista contiene solo hojas documentadas y coincide con los enlaces del contrato.
- [ ] Las definiciones compartidas solo se reutilizan cuando el significado es realmente compartido.
- [ ] El perfil seleccionado declara la definición propia antes de analizar un caso.
- [ ] El registro y la selección tienen pruebas.
- [ ] La identidad de implementación y la cobertura de revisión se describen con honestidad.
- [ ] `python3 -m scripts.check` pasa.

## Páginas relacionadas

- [Contratos de premisas y evaluaciones]({{ '/design/premise-contracts/' | relative_url }}) (inglés).
- [Empezar con el perfil canónico]({{ '/es/guides/getting-started/' | relative_url }}).
- [Referencia del proyecto]({{ '/es/reference/' | relative_url }}).
