# Antecedentes — inventario de partida E0

2026-11-25. Revisión preliminar recuperada del diseño y verificación documental selectiva de fuentes primarias/documentación. No revisión sistemática cerrada, prueba local ni auditoría de licencias/versiones de estos candidatos. E0.01 registra estrategia de búsqueda, E0.02/03 amplían y verifican.

| Referencia documental | Aporte | Límite |
|---|---|---|
| [DEB portal](https://debportal.debtheory.org/docs/) | reservas, asimilación, mantenimiento, desarrollo; DEBtool | parametrización biológica; no asumir especie |
| [Kearney y Porter, NicheMapR](https://doi.org/10.1111/ecog.04680), [tutorial DEB](https://mrke.github.io/NicheMapR/inst/doc/deb-model-tutorial.html) | acoplamiento calor, agua, energía, nutrición y ciclo vital | ecofisiología terrestre, no agente artificial |
| [Grand et al. Creatures 1997](https://eem.foo/ccarchive/Sites/fp.cyberlifersrch.plus.com/articles/agents_%2797_paper.htm) | bioquímica artificial y modulación hormonal | no asumir conservación física ni importar conducta |
| [Keramati y Gutkin 2014](https://elifesciences.org/articles/04811) | estado interno y motivación | recompensa no requisito de BodyLab |
| [MuJoCo](https://mujoco.readthedocs.io/en/stable/overview.html) | mecánica, contactos y sensores | no fisiología; comparar alternativas simples |
| [MyoSuite](https://github.com/MyoHub/myosuite) | músculo, fatiga, acoplamiento motor | anatomía/tareas específicas; no adoptar RL por defecto |
| [Sims 1994](https://doi.org/10.1145/192161.192167) | evolución de morfología y controlador | selección generacional, no prueba ontogenética |
| [Kriegman et al. 2018](https://www.nature.com/articles/s41598-018-31868-7) | cambios morfológicos durante vida de robots blandos | desarrollo fijado por optimización evolutiva |
| [Biomaker CA](https://google-research.github.io/self-organising-systems/2023/biomaker-ca/) | desarrollo tipo vegetal con nutrientes/reglas locales | no acredita actuación animal ni organismo integral |
| [Flow-Lenia](https://research.google/pubs/flow-lenia-towards-open-ended-evolution-in-cellular-automata-through-mass-conservation-and-parameter-localization/) | autómata continuo conservativo de masa | conservación no equivale a metabolismo/agencia |

## Inventario adicional a verificar (no adopción)
Bioenergética: Add-my-Pet, JOS-3, pythermalcomfort, nicho termodinámico, sistemas abiertos. Vida artificial: openc2e, Chreatures, ALIEN, Framsticks, Polyworld, Stringmol, Genesis Engine (identidad exacta a verificar), autopoiesis/protocélulas. Fisiología humana: Pulse, BioGears, HumMod, Physiolibrary (Modelica); probablemente demasiado específicos para adoptar enteros. Mecánica: Box2D, OpenSim, OpenWorm/Sibernetic; Voxelyze y EvoGym como candidatos adicionales de cuerpos blandos/voxel. Bioquímica/composición: COPASI, Tellurium, Vivarium, COBRApy; evaluar si flujos sencillos no bastan. Conceptual: Di Paolo, autopoiesis/adaptividad, interocepción, alostasis, plasticidad y morfogénesis. Nilo histórico como baseline conceptual, no obligación de reactivar.

## Antecedentes internos recuperados
[Auditoría externa Nilo 24/11](https://github.com/mxlzz/Nilo_public/blob/main/docs/AUDITORIA_DESARROLLOS_EXTERNOS_2026-11-24.md) y [coordinación](https://github.com/mxlzz/Nilo_public/blob/main/docs/PROGRAMA_INVESTIGACION_NILO.md). CYMONIA: pruebas upstream y defectos adversariales de contención agregada y frontera observacional; Bigville: divergencia de restauración corregida en ensayo al igualar modos; MineWorld: pruebas de kernel/contratos; Chreatures: lectura y recibos sin reproducción independiente. Consultar alcance exacto en auditoría. No importar reflejos obligatorios, testigos privilegiados ni motores completos. No repetir campañas cerradas.

## Decisión provisional
No se ha comprobado solución integral para todos los requisitos. Comparar DEB/NicheMapR con balances mínimos y bioquímica artificial; mecánica sencilla vs MuJoCo/Box2D, fatiga dirigida si necesaria; morfogénesis abierta X condicional. No privilegiar stack. En E0 comparar madurez, licencia, versión, dependencias, coste, evidencia, compatibilidad y encaje R1–R7. Las consultas de inicialización fueron dirigidas a DEB/NicheMapR, Creatures, homeostatic RL, MuJoCo, Sims, desarrollo morfológico, Biomaker CA, Flow-Lenia y MyoSuite. Sin exhaustividad ni lectura íntegra acreditadas. Registrar búsqueda por fecha, consulta, fuente, inclusión/exclusión y nivel de evidencia.

## E0.02 — Revisión científica dirigida (2026-11-25)
[Registro de búsquedas, fuentes, exclusiones, limitaciones y preguntas](evidence/E0.02.md). A partir de la literatura consultada, DEB es referencia primaria para reserva, estructura, asimilación, movilización y mantenimiento; no se ha demostrado que su formulación completa sea necesaria para BodyLab. [Sousa et al. 2010](https://pmc.ncbi.nlm.nih.gov/articles/PMC2981977/), [Jusup et al. 2017](https://pubmed.ncbi.nlm.nih.gov/27720138/), [comparación de topologías](https://www.sciencedirect.com/science/article/abs/pii/S1385110111001419). El baseline abstracto no debe ser deliberadamente inferior: también puede conservar recursos. Contrastar la utilidad de compartimentos bajo perturbaciones y límites de tasa. [NicheMapR](https://doi.org/10.1111/ecog.04680) permite estudiar acoplamiento térmico, hídrico y metabólico en E2, sin importar opciones de comportamiento. Creatures y HRL sirven de referencias de señal y frontera, no de conservación demostrada ni recompensa obligatoria.
Nuevas referencias: [Robot metabolism 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12266095/) demuestra reconfiguración modular material en ensayos dirigidos, no autonomía conductual; [Flow-Lenia 2025](https://doi.org/10.1162/artl_a_00471) conserva masa pero no implica bioenergética; [autopoiesis crítica](https://doi.org/10.1007/s11084-012-9297-y) alerta sobre correcciones del modelo original, sin verificar aquí el defecto primario; [Genesis Engine](https://github.com/teknium1/genesis-engine) identificado, afirmaciones de autores no comprobadas. Reparación/daño y desarrollo se mantienen condicionales. No seleccionar motor ni implementar antes de G0. Próximo E0.03: criba técnica de herramientas DEB y balance mínimo; licencias/versiones/dependencias/coste; otros mecanismos solo si discriminan E1. Alcance de búsqueda limitado y ronda de citas parcial, sin revisión sistemática ni ejecución.

## E0.03 — Cribado técnico (2026-11-25)
[Comparación, fuentes fijadas y lectura estática](evidence/E0.03.md). Se identificó PyDEB como alternativa Python; DEBtool animal/flux.m calcula balance elemental; NicheMapR DEB_var ofrece estómago y reserva con entradas variables, pero incorpora reglas propias. PyDEB aplica límites de no-negatividad en integración; riesgo de corrección sin ledger a contrastar, no fallo ejecutado. COPASI se posterga por resolución química no justificada; SciPy 1.17.0 disponible como auxiliar numérico, no modelo fisiológico. Licencias raíz y commits registrados; faltan pruebas de runtime y revisión transitiva. R/MATLAB/Octave/PyDEB no disponibles localmente. Próxima E0.04 compara adoptar, adaptar, combinar, desarrollar mínimo o cerrar; familias posteriores diferidas por dependencia de gates. Ninguna tecnología seleccionada ni experimento ejecutado.

## E2.01 — Regulación y límites
[Cribado](evidence/E2.01.md): referencia térmica transitoria NicheMapR onelump y onelump_var, derivación Porter/Kearney y Kearney et al. 2021. Primer ensayo de capacidad térmica y calor E1, agua/evaporación después, fatiga/daño/reparación según causa; gradientes y geometría condicionales. No adoptar conducta de termorregulación.

## E2.04 — Límites funcionales
[Criba](evidence/E2.04.md): fatiga muscular 3CC/3CC-r, MyoSuite, MuJoCo DC y acoplamiento electrotérmico. Contraste mínimo sin estado de fatiga, transductor con tensión limitada y resistencia térmica, sin fijar arquitectura. Daño/reparación diferidos hasta causa material definida.

## E3.01 — Mecánica espacial
[Cribado](evidence/E3.01.md): MuJoCo 4.0.1 candidato provisional por estado de integración/contactos/sensores; Box2D 3.2.0 incluye snapshot experimental; Pymunk 7.4.0 advierte caché de colisiones incompleta al restaurar; Rapier diferido. Referencia analítica restringida como control, no motor general. Versiones, licencias raíz, dependencias, disponibilidad y riesgos registrados. Sin instalación ni ejecución.

## P1 — Plasticidad física intraindividual (2026-11-28)
[Cribado P1](evidence/P1-screen.md): retroacción mecánica local (Huiskes/Ruimerman, Kriegman GECCO), crecimiento finito (Rodriguez), incorporación modular (Robot metabolism) y tracción anisótropa. Depósito de materia funcional dentro de plan parcial como candidato mínimo, con controles fijos equilibrado/especialistas, sin programa de metas. Sin ejecución ni adopción de software.

## P2 — Ciclo vital y viabilidad (2026-11-30)
[Cribado](evidence/P2-screen.md): DEB/fiabilidad, autopoiesis/protocélulas y teoría de viabilidad. HJ 0.7.0 MIT y Viabilitree 2.1-SNAPSHOT licencia declarada AGPLv3 descartados por complejidad/innecesariedad; no ejecutados. Candidato mínimo de conductos de intercambio sujetos a desgaste y reparación costeada por reserva común; analizar invariancia, no reloj de muerte.

## D003 — investigación avanzada
[Informe recibido, 2026-11-30](evidence/D003-deep-research-report.md) conservado íntegro como texto recuperado del adjunto, con marcadores de citas de la sesión original (no portables). [G.01](evidence/G01.md) evalúa brechas y criterios. G.02 debe comprobar directamente fuentes decisivas, versiones y licencias; el informe no equivale a réplica ni inspección propia.
