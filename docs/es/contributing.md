---
layout: landing
lang: es-419
locale: es_419
title: "Contribuir"
description: "Configura el proyecto, ejecuta las verificaciones y contribuye con un caso, un motor o una corrección de documentación."
permalink: /es/contributing/
---

# Contribuir

El motor y la documentación originales fueron **escritos a mano, con cariño, por Michael Thomason**. El mantenimiento actual lo realizan agentes de programación de IA bajo revisión humana. Las contribuciones de estudiantes, filósofos, ingenieros y revisores son bienvenidas.

No necesitas ser experto en Python para contribuir. Un caso bien argumentado, una premisa corregida, una explicación más clara o una objeción filosófica son tan útiles como un cambio de código.

## Configuración

Se requiere Python 3.11 o posterior. El motor no tiene dependencias en tiempo de ejecución; las herramientas de desarrollo viven en el extra `dev`.

Si solo quieres usar el paquete, instálalo desde [PyPI](https://pypi.org/project/objective-morality/):

```sh
python3 -m pip install objective-morality
```

Los pasos siguientes son para contribuyentes que trabajan en el repositorio.

```sh
git clone https://github.com/mthomason/ObjectiveMorality.git
cd ObjectiveMorality
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
python3 -m pip install -e ".[dev]"
python3 -m pytest
python3 -m scripts.generate_docs --check
```

Ejecuta la demostración y la ayuda de la CLI para confirmar la instalación:

```sh
morals demo
morals --help
```

## En qué trabajar

- **Un caso.** Agrega un documento con claves `objective-morality-case`, un `MoralContext` heredado o una comparación. Consulta [Agregar un caso]({{ '/es/guides/add-a-case/' | relative_url }}).
- **Un motor.** Agrega una tradición con un tipo de veredicto, una regla, pruebas y documentación. Consulta [Agregar un framework]({{ '/es/guides/add-a-framework/' | relative_url }}).
- **Documentación.** Corrige una explicación, agrega un ejemplo o mejora un caso resuelto. Cada ejemplo ejecutable debe estar registrado en `docs/assets/examples/` y cubierto por una prueba.
- **Una traducción.** Mantén las réplicas en chino simplificado y español alineadas con el inglés, guarda las traducciones del README en `translations/` y actualiza las etiquetas generadas y los bloques del README con `python3 -m scripts.generate_docs`.
- **Una prueba.** Agrega un caso de regresión, una prueba de ida y vuelta o una verificación de consistencia.
- **Una revisión filosófica.** Cuestiona un peso, una premisa o un indicador indirecto. Abre un issue con el caso y la lectura en la que se apoya.

## Estándares

Lee [AGENTS.md](https://github.com/mthomason/ObjectiveMorality/blob/main/AGENTS.md). Los puntos no negociables son:

- **Tabulaciones en Python.** La configuración del editor y `ruff format` lo exigen.
- **Tipar todo.** Las funciones, los métodos y las estructuras de datos nuevos llevan anotaciones.
- **Preservar la API pública.** Las claves de motor, las etiquetas de veredicto, los nombres de campos JSON, los nombres de enumeración, las secciones de la CLI y las URL son promesas de compatibilidad.
- **No cambiar un veredicto en silencio.** Agrega una prueba, documenta la razón y actualiza los datos generados.
- **Cada ejemplo documentado se ejecuta.** Ejecuta `python3 -m scripts.generate_docs` después de cambiar un caso, un motor o un ejemplo.
- **Lint local, no en CI.** Ejecuta `python3 -m scripts.check` antes de abrir una solicitud de incorporación. CI ejecuta las pruebas y la verificación de documentos generados.

## Solicitudes de incorporación

1. Crea una rama desde `main` con un nombre descriptivo, como `docs/explain-rossian-weights` o `feat/buddhist-engine`.
2. Mantén el cambio enfocado. Separa el trabajo no relacionado.
3. Ejecuta `python3 -m scripts.check`.
4. Haz commit de los archivos generados junto con el cambio de origen.
5. Abre una solicitud de incorporación con el problema, el cambio y las pruebas que ejecutaste.
6. No fusiones tu propia solicitud de incorporación. El mantenedor revisa y fusiona.

Los agentes que trabajan en este repositorio deben ejecutar las pruebas y la verificación de documentos generados antes de informar que terminaron, y no deben fusionar solicitudes de incorporación.

## Licencia de las contribuciones

Al contribuir, aceptas que tu contribución se licencia bajo la [Licencia MIT](https://github.com/mthomason/ObjectiveMorality/blob/main/LICENSE). Las revisiones anteriores, hasta el commit `26b824a`, se publicaron en el dominio público bajo la Unlicense; esa concesión se conserva en el [texto histórico de Unlicense](https://github.com/mthomason/ObjectiveMorality/blob/26b824a42cd8cf14f9b54a8595b701c71b0263f0/LICENSE). Consulta la [página de licencia]({{ '/es/license/' | relative_url }}) para la explicación en lenguaje llano.

## Páginas relacionadas

- [Referencia del proyecto]({{ '/es/reference/' | relative_url }}) — la arquitectura y cada regla.
- [Agregar un caso]({{ '/es/guides/add-a-case/' | relative_url }}) — el lado de la entrada.
- [Agregar un framework]({{ '/es/guides/add-a-framework/' | relative_url }}) — el lado del motor.
- [Hoja de ruta]({{ '/es/roadmap/' | relative_url }}) — lo que podría venir después.
