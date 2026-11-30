# Deep Research — Sistema de corporalidad artificial para el mundo de Nilo

## Síntesis ejecutiva

El mandato de esta investigación es convertir BodyLab, eventualmente, en un **sistema ejecutable, reutilizable y validado de corporalidad artificial** capaz de construir e instanciar organismos físicamente distintos, mantener estados fisiológicos causalmente vinculados a su constitución, permitir desarrollo y deterioro, exponer capacidades sensoriales y motoras físicas, coexistir con otros organismos y quedar preparado —sin realizar todavía esa integración— para Nilo. El archivo adjunto deja explícito que el conocimiento y los prototipos son medios, no el producto final, y que no debe presuponerse una anatomía, especie, química, motor o arquitectura universal. fileciteturn0file0

La investigación realizada hasta ahora **no está equivocada, pero ya llegó al límite de lo que puede resolver su arquitectura experimental actual**. BodyLab ha demostrado, en un dominio muy restringido, balances de materia y energía, actuación situada, contacto e intercambio, desgaste, reparación, regulación local no deliberada, modificación funcional intraindividual y pérdida irreversible de determinadas capacidades. El candidato 0.1 unifica esos mecanismos en una esfera de 0,25 m de radio y 2 kg, restringida a dos traslaciones, con forma, masa e inercia constantes y materia estructural finita. No demuestra crecimiento geométrico, diversidad corporal, reposición estructural sostenida, locomoción general, muerte integral ni vida autosuficiente. citeturn733784view1turn733784view2turn733784view4

El cambio más importante que surge del nuevo objetivo es conceptual: **BodyLab ya no debe optimizar “el cuerpo actual”, sino investigar una representación corporal generativa**. El cuerpo esférico conviene conservarlo como control congelado porque contiene mecanismos causalmente contrastados, pero no debería actuar como plantilla anatómica de los futuros seres. Esta conclusión también es coherente con la aclaración incorporada al objetivo del repositorio el 30 de noviembre de 2026: BodyLab debe aportar corporalidad tanto a Nilo como a los demás seres de su mundo, y el candidato individual actual es una referencia experimental, no una anatomía universal. citeturn575608view1turn916912view0

La recomendación central de este Deep Research es una arquitectura **híbrida y composicional**, no una simulación biológica exhaustiva ni un único formalismo físico. Debería existir un nivel corporal común de **componentes materiales + topología + balances + interfaces locales**, sobre el que puedan existir distintas realizaciones mecánicas: cuerpos rígidos/articulados, estructuras modulares o deformables, y —solo si aporta evidencia adicional— variantes celulares o morfogenéticas. La fisiología debe operar sobre esos componentes y sus flujos, no sobre indicadores globales desconectados. Esta recomendación es una inferencia que combina los resultados de BodyLab con evidencia de simulación modular/multiescala, robótica modular, sistemas celulares y simuladores físicos. citeturn557854search6turn924765search3turn912732search0turn912732search6

La estrategia más prometedora no es adoptar un simulador completo externo. MuJoCo sigue siendo una referencia útil para cuerpos rígidos y ahora soporta deformables; SOFA ofrece FEM y mecánica deformable madura; Genesis World reúne rígidos, FEM, MPM, PBD, SPH y acoplamientos; EvoGym ofrece un espacio voxelado ligero para diversidad morfológica; PhysiCell, CellModeller y BioDynaMo muestran otras estrategias para sistemas multicelulares; Vivarium/Process-Bigraph aporta una arquitectura de composición de procesos heterogéneos. Ninguno resuelve por sí solo el problema de BodyLab, porque ninguno combina exactamente corporalidad generativa, balances materiales propios, fisiología no deliberada y diversidad de organismos bajo los límites conceptuales de Nilo. citeturn912732search0turn912732search4turn912732search6turn912732search8turn924765search0turn924765search2turn924765search1turn514631search0

Por ello, el siguiente paso no debería ser “hacer más compleja la esfera”, ni iniciar inmediatamente morfogénesis abierta. Debe ser una **fase discriminante de representación corporal**: comparar, con el mismo problema físico y presupuesto comparable, al menos tres familias —cuerpo ensamblado rígido/modular, cuerpo voxel/deformable y organización celular/local— para determinar cuál permite diversidad real, crecimiento material, conservación y desarrollo con la menor complejidad suficiente. La rama de plan corporal parcial sigue siendo la principal porque ofrece más control causal; la morfogénesis abierta pasa a ser una alternativa experimental seria, pero debe ganar su lugar mediante evidencia, no por atractivo emergente. Esa orientación prolonga la lógica ya aprobada en D001 y en la metodología de BodyLab. citeturn916912view3turn916912view2

El producto final razonable para una **BodyLab 1.0** no sería “un ecosistema completo”, sino un paquete capaz de: describir un organismo mediante una especificación generativa; instanciar su cuerpo; conservar cuentas de materia y energía; permitir intercambio local con el entorno; producir capacidades sensoriales y actuadoras dependientes de su estructura; permitir reparación, crecimiento o remodelación cuando su plan lo admita; persistir estado; ejecutar varios cuerpos simultáneamente; y demostrar generalización en organismos reservados que no hayan sido usados para construir el sistema. La reproducción, evolución poblacional, química detallada, conciencia y selección deliberada de metas pueden quedar fuera de esa primera versión sin invalidarla. Esta delimitación es consistente con las fronteras vigentes del programa Nilo y BodyLab. citeturn575608view4turn575608view1

## Estado actual de BodyLab y brechas reales

El commit `51fc6f9ac784f097241c72ba755192d4c325096b` existe y corresponde a la aclaración del objetivo hacia Nilo y otros habitantes; la página del commit muestra que modificó `OBJECTIVE.md` y `LOG.md`. El repositorio público sigue mostrando `main`, 156 commits y los archivos esperados. La interfaz web disponible no expone el SHA de HEAD en el fragmento recuperado, por lo que puedo verificar la existencia y contenido del commit indicado, pero no afirmar independientemente mediante API que ese SHA siga siendo el HEAD exacto en este instante. citeturn916912view0turn575608view0

`STATE.json` marca la fase como `U_complete`, gate `GU5_passed_restricted`, con U0–U5 completado, P cerrado en candidato restringido y X como `eligible_not_started_nonblocking`. También registra explícitamente que el siguiente alcance requería una decisión nueva y que no debía iniciarse una etapa sustantiva adicional sin autorización. citeturn575608view2

La ruta histórica E0→E1→E2→E3→P1→P2→F fue metodológicamente adecuada para aislar causalidad: primero balances, luego regulación, luego cuerpo físico fijo, después desarrollo intraindividual y ciclo vital. La rama X de morfogénesis abierta quedó deliberadamente desacoplada para no convertir la emergencia en requisito. Esa decisión tenía sentido cuando la pregunta era “qué mínima corporalidad causal alcanza R1–R7”. citeturn575608view3turn916912view3

La etapa U0–U5 cambió el problema: combinó flujos, actuación, daño, reparación, desarrollo y regulación en un mismo estado persistente. El resultado fue positivo, pero restringido. U5 registra que la entidad puede persistir a través de actividad, captación, daño, reparación y modificación histórica; también registra límites decisivos: la materia estructural no se repone, la masa e inercia son constantes, no existe transporte interno general, el desarrollo no cambia geometría, el controlador sigue siendo externo y la pérdida de viabilidad solo se ha caracterizado en invariantes parciales. citeturn733784view1

El candidato actual posee dos familias: F-local, fija, y P-local, con depósito direccional condicionado por historia. F-local es un baseline especialmente valioso porque permite comprobar si cualquier complejidad nueva agrega realmente capacidad causal. P-local puede modificar una capacidad direccional utilizando recursos, pero no cambió la forma externa y no mostró superioridad adaptativa general. citeturn733784view2turn733784view0

Los negativos obtenidos son importantes para la siguiente etapa. Reparar más rápido no necesariamente mejora el estado final; crecer puede consumir recursos que comprometen mantenimiento; una estructura puede quedar íntegra y aun así agotar su reserva; un puerto de intercambio puede quedar inutilizable aunque exista recurso exterior; y una mejora funcional direccional puede no transferir a otras direcciones. En otras palabras, BodyLab ya tiene evidencia de que **función local, reparación, desarrollo y viabilidad no son equivalentes**. Eso debe conservarse como requisito de diseño. citeturn733784view1turn733784view0

La brecha principal ya no es “falta otra variable fisiológica”. Es que la organización física está todavía **hard-coded como un único cuerpo**. Hoy forma, topología, cantidad de módulos, ubicación de puertos, régimen de movimiento y la mayoría de las relaciones entre estructura y función están elegidos de antemano. Para el nuevo objetivo, la pregunta cambia a: qué descripción suficientemente general puede producir cuerpos realmente distintos sin convertir cada organismo en un programa especial. Esa brecha no está resuelta por U0–U5. citeturn733784view2turn575608view1

También existe una brecha de materialidad: el organismo puede gastar precursor P, pero no incorporar nueva materia estructural desde su entorno ni reciclar fragmentos. U5 identifica expresamente esta limitación y advierte que un organismo con P finito no puede garantizar mantenimiento prolongado. Para investigar crecimiento corporal real, esta brecha se vuelve crítica porque un cambio de forma sin transferencia de materia sería solamente una transformación geométrica. citeturn733784view1turn916912view2

Finalmente existe una brecha de representación espacial. El cuerpo actual puede trasladarse, contactar y actuar, pero no puede girar, deformarse ni cambiar topología. Es suficiente para demostrar que “hay cuerpo” y que ciertas capacidades dependen de él; es insuficiente para demostrar un **sistema de corporalidad diversa**. citeturn733784view2

## Qué aporta la evidencia externa

### Organización material, frontera y automantenimiento

Los modelos de protocélulas muestran una idea que resulta directamente reusable: una frontera corporal puede ser parte del propio proceso que mantiene al sistema, en lugar de ser un contenedor externo inmutable. El modelo de Schwegler y Tarumi incluye explícitamente una superficie cuya dinámica interactúa con difusión y reacción; el de Ono e Ikegami acopla un ciclo metabólico con producción de una membrana autoensamblada; el de Olasagasti y colaboradores integra metabolismo, energía, transporte y estabilidad osmótica. Ninguno debe copiarse como biología para Nilo, pero muestran cómo convertir “frontera” de dato geométrico en **estructura con coste, producción y dependencia causal**. citeturn557854search0turn557854search2turn557854search1

Dynamic Energy Budget aporta otro principio reusable: separar reservas y estructura y contabilizar asimilación, movilización y mantenimiento puede producir una contabilidad causal más rica que un único indicador energético. BodyLab ya utilizó DEB como referencia y concluyó correctamente que su formulación completa no era necesaria para los experimentos iniciales. Para la siguiente etapa conviene conservar la idea de compartimentos y presupuestos, no importar necesariamente una fisiología DEB completa. citeturn557854search3turn916912view1

El trabajo reciente sobre “robot metabolism” es relevante porque demuestra físicamente que un robot modular puede incorporar componentes del entorno y reorganizarse durante su existencia. El artículo demuestra ensamblaje y crecimiento usando módulos tipo truss y plantea reutilización/consumo de material; no demuestra autonomía general ni metabolismo químico. Para BodyLab, su valor no está en copiar la morfología de barras, sino en mostrar que **la incorporación material puede ser una operación estructural explícita y discreta**, una alternativa mucho más simple que simular química o tejidos para estudiar crecimiento. citeturn557854search5turn557854search6

### Morfología, desarrollo y diversidad

La literatura de robótica evolutiva demuestra hace décadas que puede evolucionarse conjuntamente morfología y control, pero eso pertenece a evolución generacional, no al desarrollo de un mismo individuo. Los experimentos de desarrollo morfológico de Kriegman y colaboradores introducen modificaciones de parámetros corporales durante la vida y muestran que desarrollo y evolución interactúan; son una referencia útil para distinguir ontogenia de optimización entre generaciones, distinción que BodyLab ya adoptó. citeturn823606search0turn823606search22

EvoGym ofrece un ejemplo claro de una representación morfológica generativa simple: robots compuestos por voxeles rígidos, blandos y actuadores. Su ventaja experimental es que muchas morfologías pueden describirse mediante la misma gramática de componentes y simularse en un motor ligero. Su limitación para BodyLab es igual de clara: está diseñado como benchmark de co-diseño y control y no incorpora por sí solo metabolismo, materia interna, crecimiento causal o automantenimiento. citeturn823606academia37turn912732search8

Biomaker CA constituye una alternativa más radical: un organismo es un conjunto espacial de células/agentes que perciben vecindarios locales, tienen estado interno, nutrientes e integridad y pueden cambiar especialización y distribuir recursos. Los organismos crecen desde semillas mediante reglas locales. Esto lo convierte en un buen candidato para estudiar morfogénesis abierta o desarrollo distribuido, pero no acredita mecánica general, locomoción animal ni balances termodinámicos suficientes para BodyLab. citeturn823606search2turn823606academia39

Flow-Lenia conserva masa y puede mantener múltiples tipos de patrones cuyos parámetros están localizados en la propia dinámica. Es un antecedente importante para X porque demuestra diversidad y organización espacial en un autómata continuo conservativo. Sin embargo, sus patrones no constituyen por ello un organismo con fisiología, trabajo mecánico, intercambio material situado o viabilidad causal; precisamente este es el tipo de confusión que las reglas de BodyLab buscan evitar. citeturn557854search7turn557854search8

La conclusión documental es que **ninguna representación domina en todos los ejes**. Los cuerpos voxelados son simples y expresivos; los sistemas celulares permiten crecimiento y diferenciación local; los deformables continuos representan mecánica material más rica; los cuerpos rígidos/modulares son baratos y fáciles de auditar. Por eso el próximo gate debe comparar representaciones sobre fenómenos comunes, no seleccionar una por semejanza visual con organismos. Esta es una inferencia apoyada por la diversidad de formalisms anteriores. citeturn912732search0turn823606search1turn823606search2turn557854search6

### Física y motores

MuJoCo ya no está limitado a rigid bodies: sus versiones recientes incluyen elementos `flex` de dimensión 1D, 2D y 3D, con cápsulas, triángulos o tetraedros, contactos y propiedades elásticas. Su documentación también advierte que el coste de los deformables crece rápidamente con los grados de libertad y que algunos integradores y combinaciones siguen en desarrollo. Esto lo convierte en un buen candidato para extender el control existente sin cambiar inmediatamente de motor, pero no en una solución automática de morfogénesis o fisiología. citeturn912732search0turn912732search2

SOFA es una alternativa madura para FEM y dinámica deformable; la versión pública actual recuperada es 26.06.00 y el núcleo está bajo LGPL-2.1-or-later, con excepciones GPL en partes de `applications`. Ofrece múltiples leyes constitutivas, rígidos, mass-spring, SPH básico, integradores y solvers. Su ventaja sería la riqueza física; su desventaja para BodyLab es complejidad de stack y orientación a simulaciones continuas/biomédicas que pueden exceder lo necesario en etapas tempranas. citeturn912732search4turn912732search5turn128506search2

Genesis World ofrece, bajo Apache-2.0, rigid bodies y cinco familias de solvers blandos/continuos: MPM, FEM, PBD, SPH y stable fluids, además de mecanismos de acoplamiento entre varios de ellos. Es técnicamente atractivo para experimentos comparativos porque una misma plataforma puede cubrir materiales muy diferentes, aunque su amplitud aumenta el riesgo de adoptar complejidad antes de saber qué formalismo necesita BodyLab. citeturn912732search6turn912732search7turn128506search0turn128506search1

Por licencia y mantenimiento, MuJoCo y Genesis son particularmente cómodos para investigación reutilizable: ambos usan Apache-2.0 y mantienen repositorios activos. SOFA también está activamente distribuido, pero requiere revisar las licencias por componente y plugin. EvoGym usa MIT y recibió modernizaciones recientes, aunque su representación sigue centrada en un benchmark voxelado 2D. citeturn128506search4turn128506search6turn912732search4turn912732search9

### Fisiología, transporte y composición

COPASI y Tellurium pueden simular redes bioquímicas dinámicas y estándares como SBML; COBRApy sirve para modelos metabólicos basados en restricciones; ReaDDy agrega reacción-difusión espacial a nivel de partículas. Son herramientas maduras, pero todas añaden niveles de detalle que solo se justifican si una pregunta concreta de BodyLab no puede resolverse con balances y flujos más simples. COPASI usa Artistic-2.0; Tellurium, Apache-2.0; COBRApy usa GPL/LGPL; ReaDDy es software abierto de reacción-difusión con C++/Python. citeturn122436search0turn122436search10turn122436search6turn122436search2

Para BodyLab no recomiendo adoptar metabolismo bioquímico detallado en la ruta principal. El problema inmediato es **organización y transferencia de materia entre entorno, reservas y estructura**, no reproducir redes enzimáticas. Un ledger discreto con tipos de material y reglas de transformación explícitas puede responder primero si crecimiento, reparación y deterioro son causalmente consistentes. COPASI/Tellurium o una red de reacciones más detallada deberían incorporarse solo si esa representación agregada produce predicciones ambiguas o impide algún mecanismo requerido. Esta recomendación conserva el principio R6 de mínima complejidad y la metodología vigente. citeturn575608view1turn916912view2turn122436search30

### Arquitectura composicional y coexistencia

Vivarium demuestra una estrategia especialmente relevante: procesos heterogéneos con distintos pasos temporales pueden conectarse mediante stores/ports y ejecutarse como un sistema multiescala; el motor original permite incluso crear, destruir, dividir y mover compartimentos. Vivarium Core 1.0 ya está declarado obsoleto por sus autores y fue reemplazado por Process-Bigraph/Vivarium 2.0, que mantiene interfaces tipadas, procesos, estado compartido y reescritura estructural bajo Apache-2.0. citeturn924765search3turn555637search0turn514631search0

No recomiendo adoptar Process-Bigraph como arquitectura definitiva antes de un prototipo, pero sí estudiar su patrón: **estado explícito + procesos separados + puertos declarados + escalas temporales distintas**. Encaja bien con la separación de BodyLab entre cuerpo, entorno, controlador e instrumentación y podría evitar que la fisiología, la mecánica y el crecimiento queden entremezclados en un único loop monolítico. Esta es una inferencia arquitectónica, no una validación de compatibilidad. citeturn733784view3turn514631search0

PhysiCell muestra que una simulación de agentes celulares con mecánica, volumen, motilidad y microambiente puede escalar aproximadamente linealmente y que el artículo original reporta cientos de miles de células en workstations y millones en nodos HPC. BioDynaMo demuestra que con una arquitectura mucho más optimizada es posible llegar a órdenes de magnitud mayores en servidores. Estas cifras **no son trasladables directamente a los organismos de Nilo**, porque su coste físico y fisiológico será diferente, pero prueban que una representación basada en numerosos componentes no es automáticamente inviable. citeturn924765search0turn924765search1

CellModeller, por su parte, demuestra que pueden acoplarse crecimiento, división, ODE/PDE y mecánica en poblaciones superiores a 100.000 células usando CPU/GPU. Su utilidad para BodyLab sería principalmente conceptual y experimental: mostrar cómo una organización multicelular puede acoplar reglas locales con física y transporte. citeturn924765search2turn924765search6

## Arquitectura objetivo recomendada

La arquitectura propuesta debe entenderse como **hipótesis tecnológica a contrastar**, no como decisión irreversible. Su núcleo sería un modelo de organismo definido mediante cuatro capas: constitución, topología, procesos y frontera. Estas capas no deberían exigir un motor determinado y podrían implementarse inicialmente sobre el motor existente. La separación sigue la evidencia de BodyLab y se inspira en arquitecturas composicionales como Vivarium/Process-Bigraph sin copiar su dominio biológico. citeturn733784view3turn514631search0

**Constitución material.** Cada cuerpo debería contener instancias de componentes materiales con masa, propiedades mecánicas relevantes, capacidad funcional y composición mínima. Un componente puede representar un bloque rígido, volumen deformable, membrana, conducto, actuador, depósito o tejido abstracto. No es necesario que todos los organismos utilicen los mismos tipos. Lo indispensable es que el componente que aparece, crece, se pierde o se repara tenga una cuenta material explícita. Esta recomendación deriva del límite más importante del candidato actual y de ejemplos de incorporación material modular. citeturn733784view1turn557854search6

**Topología corporal.** El organismo debería describir qué componentes están conectados, qué superficies pertenecen a la frontera, qué interfaces permiten intercambio y cómo las fuerzas o materiales se transmiten entre componentes. La topología debe poder ser fija en organismos simples y mutable en organismos con crecimiento o regeneración. Esa decisión permite representar tanto un cuerpo articulado como un agregado modular o multicelular sin que el sistema dependa de una anatomía única. Es una propuesta respaldada por la capacidad de sistemas modulares, voxelados y celulares de expresar morfologías diferentes a través de conectividad. citeturn557854search6turn912732search8turn823606search2

**Procesos fisiológicos.** Metabolismo, transporte, mantenimiento, reparación, desgaste, crecimiento y desarrollo deberían ser procesos que leen estados locales y producen transformaciones con balances. Un organismo podría tener pocos procesos o muchos. Deberían poder ejecutarse a distinta frecuencia que la física mecánica, porque no existe razón para actualizar crecimiento o reparación a cada subpaso de contacto. La arquitectura multirritmo está bien establecida en Vivarium y PhysiCell. citeturn924765search3turn924765search0

**Frontera corporal.** El organismo necesita una frontera material explícita, pero no necesariamente una única piel continua. La frontera puede ser un conjunto de superficies o puertos que regulen intercambio y cuya integridad dependa del estado corporal. Para cuerpos simples puede seguir siendo geométrica; para líneas exploratorias puede convertirse en una estructura producida y mantenida por el propio organismo, como sugieren modelos de protocélulas. citeturn575608view1turn557854search2turn557854search1

**Sensores y actuadores.** No deberían existir como listas arbitrarias anexas al organismo. Deben estar vinculados a componentes o regiones y su capacidad depender de integridad, energía, orientación, contacto y propiedades físicas. El controlador externo debería seguir viendo solo una interfaz pública, mientras que instrumentación conserva acceso completo. Esto ya está expresado en la propuesta de interfaz BodyLab y conviene mantenerlo como invariant arquitectónico. citeturn733784view3

**Descripción generativa.** La especificación de un organismo debería expresar, como mínimo, componentes iniciales, conexiones, materiales, reglas locales de crecimiento o mantenimiento y puertos sensoriomotores. Para algunos organismos podría equivaler a un blueprint estático; para otros, a un programa de desarrollo parcial; y para X, a reglas locales capaces de generar topología. Un único formato declarativo podría admitir estas tres clases sin obligarlas a compartir la misma morfogénesis. Esta es la vía más clara para evitar programar cada especie desde cero sin exigir una “gramática universal de vida”. citeturn916912view3turn823606search2turn823606search22

**Persistencia.** El estado guardable debe incluir constitución material, topología, deformación/configuración mecánica suficiente para reanudar, reservas, defectos, historia necesaria para procesos de desarrollo y reloj(s) internos. La persistencia debe ser semántica, no depender de serializar objetos opacos del motor. Eso permitirá cambiar de backend físico más adelante y comparar implementaciones. Este requisito extiende la lógica de checkpoints/replay ya aplicada por BodyLab. citeturn916912view2turn733784view3

**Individualidad.** En la versión 1.0 conviene definir un individuo operacionalmente como una organización conectada con una frontera e inventario material propio que conserva continuidad de estado a través de modificaciones. No hace falta resolver filosóficamente la identidad ni la reproducción. En organismos que se fragmenten o dividan, el problema de identidad puede estudiarse después como una regla específica de continuidad/topología. Los modelos protocelulares y celulares muestran que crecimiento y división pueden estudiarse, pero no obligan a incorporar reproducción en el núcleo inmediato. citeturn557854search0turn557854search2

### Qué mecanismos serían comunes y cuáles opcionales

El núcleo común debería ser muy pequeño: **masa/material identificable, energía utilizable, frontera, dinámica mecánica, flujos, costes, sensores/actuadores ligados a estructura y estado persistente**. Estos requisitos corresponden directamente a R1–R3 y a los resultados de BodyLab. citeturn575608view1turn733784view0

Crecimiento, reparación, temperatura, transporte interno, agua, deformabilidad, regeneración, división o química explícita no deberían ser universales. Deben existir como capacidades composables cuando la constitución del organismo las requiera. BodyLab ya encontró que agua/calor fueron útiles en bancos específicos pero no discriminaban U0–U5, y su propio método exige justificar cada mecanismo adicional. citeturn733784view1turn916912view2

Esto permite diversidad fisiológica real. Un organismo podría mantenerse reemplazando módulos discretos; otro mediante una masa continua reparable; otro creciendo por células locales; otro podría ser prácticamente rígido y no regenerativo. Lo común no sería “tener órganos equivalentes”, sino obedecer la misma semántica de conservación e interacción. Esa es una propuesta, no un resultado ya demostrado. citeturn557854search6turn823606search2turn912732search6

## Comparación de estrategias y decisión recomendada

| Estrategia | Diversidad corporal | Desarrollo dentro de vida | Causalidad material | Coste inicial | Escalabilidad probable | Riesgo principal | Dictamen |
|---|---:|---:|---:|---:|---:|---|---|
| Extender directamente P-local | Baja | Baja–media | Alta | Bajo | Alta | Quedar atrapado en una anatomía especial | Mantener solo como control |
| Rígida/modular generativa | Media–alta | Media | Alta | Bajo–medio | Alta | Morfologías blandas pobres | **Primera candidata principal** |
| Voxel/deformable | Alta | Media–alta | Alta si hay ledger | Medio | Media | Coste y discretización | Segunda candidata |
| Celular/local | Muy alta | Alta | Media–alta | Medio–alto | Potencialmente alta | Confundir patrón con organismo | Rama experimental |
| Morfogénesis abierta continua/CA | Muy alta | Muy alta | Variable | Alto científico | Potencialmente alta | Viabilidad/función no garantizadas | X, no línea principal |
| Biología multiescala detallada | Alta | Alta | Alta | Muy alto | Baja–media | Complejidad innecesaria | No recomendada ahora |

La primera candidata que conviene estudiar es un **cuerpo generativo modular**: componentes con propiedades físicas y materiales, conectividad mutable y reglas de construcción/reparación. Tiene el menor salto conceptual desde P-local, puede importar materia estructural de forma explícita, permite diversidad topológica y puede ejecutarse inicialmente con rigid bodies o elementos simples. El trabajo sobre robot metabolism demuestra que esta clase de crecimiento material es físicamente coherente sin requerir química detallada. citeturn557854search6turn733784view1

La segunda candidata debería ser un **sustrato voxelado o deformable**. EvoGym permite explorar rápidamente diversidad de topología y materiales; MuJoCo flex podría permitir continuidad con la infraestructura existente; Genesis o SOFA servirían como referencias si la mecánica deformable del candidato ligero resulta insuficiente. No adoptaría Genesis o SOFA de entrada porque sería difícil distinguir el valor científico del mero aumento de fidelidad. citeturn912732search8turn912732search0turn912732search6turn912732search5

La tercera candidata sería **celular/local**, inspirada por Biomaker CA o CellModeller, para responder una pregunta muy concreta: ¿las reglas locales permiten generar organización y desarrollo que un blueprint modular no puede producir con complejidad comparable? Si la respuesta es negativa, X puede cerrarse sin afectar el producto principal. citeturn823606search2turn924765search2turn916912view3

Flow-Lenia no debería convertirse en el fundamento principal de BodyLab. Es una excelente referencia para autoorganización conservativa y diversidad de patrones, pero todavía exige agregar explícitamente frontera funcional, balances energéticos, trabajo mecánico e intercambio. Es más valioso como **control de emergencia**: permite comprobar si un patrón autoorganizado satisface de verdad los requisitos o solo parece organismo. citeturn557854search8turn575608view1

Process-Bigraph/Vivarium merece una prueba arquitectónica separada, no como motor físico. Su patrón de composición puede ser útil para integrar física, fisiología y desarrollo a distintos ritmos; la versión 2.0 es la línea vigente y el repositorio de Vivarium Core indica que 1.0 ya no se desarrolla activamente. Una prueba pequeña debería medir overhead, claridad de estado, replay y facilidad para sustituir procesos antes de adoptarlo. citeturn514631search0turn555637search0

MuJoCo tampoco debería descartarse. Tiene la menor fricción con el candidato actual, licencia Apache-2.0 y soporte deformable creciente. Debe permanecer como backend de referencia hasta que un experimento demuestre que otro motor resuelve una necesidad concreta mejor. citeturn128506search4turn912732search0

## Programa experimental discriminante

La siguiente etapa debería llamarse, provisionalmente, **G — representación corporal generativa**, y no “integración” ni “morfogénesis”. Su propósito sería seleccionar el sustrato mínimo que permita pasar de un cuerpo especial a una familia de organismos.

### Experimento de diversidad estructural

**Hipótesis:** una descripción común basada en componentes y conectividad puede instanciar organismos con diferencias físicas y funcionales no reducibles a cambiar un único parámetro, manteniendo balances y una interfaz corporal común.

**Baseline:** F-local/P-local congelado.

**Tratamientos:** al menos tres cuerpos construidos desde la misma infraestructura: por ejemplo, una estructura axial, una estructura ramificada y una estructura radial/asimétrica. No representan especies; son casos discriminantes.

**Métricas:** número/tipo de componentes, grafo de conectividad, tensor o respuesta mecánica, superficie de intercambio, conjunto sensorial/actuador, gasto material inicial, respuesta a fuerzas y accesibilidad de recursos.

**Aceptación:** la misma infraestructura debe producir diferencias medibles en al menos dos propiedades físicas y dos capacidades funcionales que se expliquen por estructura/topología, sin código especial de simulación para cada cuerpo. No se fija ahora una diferencia porcentual arbitraria; antes de ejecución debe estimarse ruido numérico y elegirse una separación superior al error de referencia.

**Rechazo:** si cada organismo exige ramas específicas de código o las diferencias desaparecen al igualar parámetros físicos, no hay generador general: solo plantillas disfrazadas.

Esta prueba se apoya en el tipo de espacios morfológicos demostrado por EvoGym y en la necesidad explícita del nuevo objetivo. citeturn912732search8turn575608view1

### Experimento de crecimiento material real

**Hipótesis:** un organismo puede aumentar o reorganizar estructura únicamente si incorpora o recicla materia materialmente contabilizada, y ese cambio produce una modificación física real.

**Baseline:** P-local actual, cuyo depósito modifica función pero no geometría.

**Tratamientos:** crecimiento modular y, si el primer ensayo lo justifica, crecimiento voxel/deformable.

**Controles:** material exterior inaccesible; materia disponible sin energía; energía sin materia; crecimiento desactivado; incorporación seguida de pérdida de recurso.

**Métricas:** masa corporal, centro de masa/inercia, geometría/topología, recurso externo consumido, residuos, energía gastada y capacidad física antes/después.

**Aceptación:** el balance conjunto cuerpo+entorno debe cerrar dentro de una tolerancia derivada de precisión/integrador; crecimiento nulo si falta materia; y el cambio estructural debe alterar una magnitud física medida, no una variable decorativa.

**Rechazo:** cualquier crecimiento que cambie geometría sin débito material explícito o que cree capacidad sin coste correspondiente.

Este experimento responde directamente a la brecha de P finito y a la metodología de BodyLab, y puede inspirarse en incorporación modular sin copiar la arquitectura de trusses. citeturn733784view1turn916912view2turn557854search6

### Experimento de desarrollo parcial contra blueprint fijo

**Hipótesis:** reglas locales de desarrollo condicionadas por historia producen variación intraindividual reproducible que no puede explicarse por un blueprint completamente preinstanciado con los mismos recursos.

**Baseline:** organismo con arquitectura final fija.

**Tratamiento:** mismo plan inicial, pero parte de la estructura se materializa o remodela según carga, daño, recurso o señal local.

**Holdout:** cambio de distribución ambiental no usado para definir las reglas.

**Métrica crítica:** diferencia final de estructura y capacidad causada por historia física, no por semilla gráfica ni reloj.

**Aceptación:** dos individuos con la misma especificación inicial y distintos historiales físicos terminan con estructuras distintas y balances consistentes; el efecto desaparece al ablar la señal física relevante.

**Rechazo:** si la estructura final está prácticamente determinada por el reloj o el programa inicial, no se ha demostrado desarrollo condicionado.

Este experimento continúa P1, pero exige ahora que el cambio sea estructural y no solo funcional. citeturn733784view0turn823606search22

### Experimento X de morfogénesis abierta

**Hipótesis:** reglas locales sin anatomía final codificada pueden formar y mantener una estructura funcional que conserve frontera, intercambio y capacidad mecánica bajo perturbación.

**Baselines:** mejor cuerpo modular parcial y control CA/patrón sin exigencias fisiológicas.

**Tratamiento:** sustrato local tipo CA/celular con material finito y procesos de intercambio explícitos.

**Acceptance gate:** no basta que aparezca un patrón. Debe mostrar simultáneamente identidad espacial operativa, ledger material, capacidad física comprobable, recuperación o persistencia ante una perturbación y fallo explicable cuando se ablaciona un mecanismo.

**Cierre de X:** si con presupuesto equivalente no produce una capacidad que el plan parcial no pueda obtener más simplemente, X debe archivarse o conservarse como línea científica separada.

Biomaker CA y Flow-Lenia justifican que esta pregunta es experimentalmente abordable, pero también demuestran por qué patrón y organismo deben separarse. citeturn823606search2turn557854search8

### Experimento de fisiología composicional

**Hipótesis:** los procesos de mantenimiento, daño, crecimiento, transporte e intercambio pueden componerse a diferentes frecuencias sin romper balances ni alterar artificialmente el resultado.

**Baseline:** loop monolítico determinista equivalente.

**Tratamiento:** procesos separados con estado compartido y ritmos distintos.

**Métricas:** residuales materiales/energéticos, sensibilidad a timestep, replay, overhead, divergencia frente a referencia.

**Aceptación:** convergencia al refinar tiempos y ausencia de creación/pérdida silenciosa de material; overhead documentado pero no se fija umbral hasta medir el baseline.

Una implementación mínima puede ser propia o usar un prototipo con Process-Bigraph; la decisión de adopción debe depender de claridad, coste y reproducibilidad, no de sofisticación arquitectónica. citeturn514631search0turn916912view2

### Experimento de generalización reservada

La prueba decisiva para declarar un “sistema de corporalidad” debe reservar organismos que no participen en el desarrollo. A partir de la misma especificación/generador, se instanciarían cuerpos con combinaciones nuevas de topología, material y distribución sensoriomotora. Deben ejecutar los mismos invariantes sin código especial. Si el sistema solo funciona en los organismos usados durante diseño, no hay generalización demostrada. Este criterio extiende el uso de holdouts que BodyLab ya incorporó, pero lo aplica a **morfología**, no solo a escenarios. citeturn733784view1turn916912view2

## Viabilidad computacional

No existe evidencia suficiente para fijar ahora “N organismos a X FPS” porque todavía no conocemos la representación seleccionada. Sí puede establecerse un principio de presupuesto: medir **coste por componente activo, coste por contacto y coste por proceso fisiológico**, además de coste por organismo. Esto permitirá proyectar escalado sin extrapolar desde un único cuerpo. La documentación de MuJoCo advierte expresamente que el coste de deformables crece con sus grados de libertad, mientras que los modelos celulares reportan comportamientos de escalado distintos. citeturn912732search0turn924765search0

Los antecedentes muestran que poblaciones muy grandes son posibles cuando los agentes son relativamente simples. PhysiCell reportó del orden de 10^5–10^6 células en workstations para sus modelos, y BioDynaMo llevó ciertos casos hasta 10^9 agentes en servidores grandes. Esos números son **techos de referencia para representaciones específicas**, no expectativas para Nilo. Un cuerpo deformable con contactos complejos puede ser varios órdenes de magnitud más costoso por componente que una célula de un modelo agent-based. citeturn924765search0turn924765search1

La arquitectura debería permitir multirrate desde el principio: física de contacto a frecuencia alta; metabolismo, reparación y crecimiento a frecuencias menores o por evento; procesos de organismos inactivos potencialmente simplificados cuando se demuestre que ello conserva balances. Vivarium ofrece un ejemplo de procesos con timesteps propios, y PhysiCell también separa intervalos de difusión, mecánica y procesos celulares. citeturn924765search3turn924765search0

El nivel de detalle adaptativo es prometedor pero peligroso. No debe cambiarse la resolución simplemente para ahorrar CPU si al hacerlo cambia la masa, energía, topología o estado fisiológico. Antes de utilizar LOD corporal debería existir un experimento de ida y vuelta: coarse→fine→coarse debe conservar cantidades integrales y las funciones declaradas dentro de tolerancias preregistradas. Esta recomendación deriva de las reglas de conservación de BodyLab; no hay todavía evidencia experimental específica de que una implementación concreta logre esa equivalencia. citeturn916912view2

Como criterio de producto, BodyLab 1.0 debería declarar un **dominio explícito de rendimiento**, no “tiempo real universal”. Por ejemplo: una máquina de referencia, una familia concreta de organismos, un rango de componentes, una frecuencia mecánica y un número de organismos. Los umbrales deberán fijarse después de construir el primer benchmark, porque hacerlo ahora sería arbitrario. El programa Nilo exige registrar coste y no escalar sin evidencia, lo que respalda esta secuencia. citeturn575608view4turn916912view2

## Hoja de ruta hasta un producto funcional

La nueva ruta debería sustituir una tercera etapa centrada en “más fisiología” por una secuencia orientada explícitamente al producto.

**Fundamento generativo.** Primero formalizar la representación común de organismo: componentes, materiales, topología, frontera, procesos, sensores/actuadores, ledger y persistencia. Implementar únicamente lo necesario para expresar F-local como organismo de referencia y dos morfologías adicionales. Gate: demostrar que la representación no introduce código por especie y que reproduce el baseline actual dentro de tolerancias.

**Comparación de sustratos físicos.** Ejecutar los experimentos discriminantes rígido/modular vs voxel/deformable y, solo como contraste acotado, celular/local. MuJoCo debe ser baseline instrumental; EvoGym o implementación voxel simple puede servir para el segundo; Biomaker-like/CA o una implementación mínima para el tercero. SOFA/Genesis solo se incorporan si la fidelidad requerida excede lo que los candidatos simples pueden resolver. citeturn128506search4turn912732search8turn823606search2turn912732search5turn912732search6

**Materia estructural y crecimiento.** Añadir importación, transformación, incorporación y residuos/fragmentos. La primera implementación debe usar pocos tipos de material y balances explícitos. No introducir química completa salvo fallo demostrado del modelo agregado. Gate: crecimiento físico real con conservación y pérdida funcional/reparación verificables. citeturn557854search6turn122436search30

**Desarrollo y plasticidad.** Convertir el plan corporal parcial en reglas de desarrollo intraindividual que puedan afectar topología, geometría o propiedades materiales. Contrastar contra blueprint fijo y holdouts. Aquí P deja de ser “esfera con depósito” y pasa a ser una clase de organismos generables.

**Morfogénesis X.** Ejecutar X1/X2 solamente después de disponer de esa referencia parcial. Si X produce organización funcional con menor prescripción o capacidad adicional justificable, conservarla como segunda familia. Si solo produce patrones interesantes, cerrarla como mecanismo corporal y conservarla como antecedente. citeturn916912view3turn557854search8

**Fisiología composicional.** Incorporar mantenimiento, transporte, temperatura, agua u otros mecanismos únicamente cuando una constitución corporal concreta haga necesaria su representación. Probar composición multirritmo y persistencia. Herramientas bioquímicas externas quedan disponibles, pero no forman parte del core salvo necesidad discriminante. citeturn733784view1turn122436search0turn122436search10

**Biblioteca de organismos de referencia.** Crear una colección pequeña pero deliberadamente diversa: control fijo, organismo modular/plástico, organismo deformable si sobrevive al gate, y al menos un organismo reservado generado posteriormente. El candidato Nilo debe ser **uno de ellos**, no la definición de todo el sistema. Su forma concreta deberá seleccionarse por requisitos posteriores de Nilo, no por comodidad del experimento actual. Esta orientación está explícitamente apoyada por la aclaración de OBJECTIVE. citeturn575608view1

**Coexistencia.** Validar múltiples organismos en el mismo entorno experimental BodyLab: colisiones, competencia por recursos, intercambio, residuos, muerte/desintegración y persistencia. Esto no requiere WorldLab todavía; un sustituto independiente basta, conforme a las reglas de coordinación. citeturn575608view4turn733784view3

**Rendimiento y escalabilidad.** Construir benchmark reproducible por número de organismos, número de componentes, contactos, procesos y timestep. Medir CPU/RAM y error de conservación. Solo después decidir GPU, paralelización o LOD. BioDynaMo y PhysiCell demuestran que optimizaciones profundas pueden posponerse hasta saber qué unidades escalan. citeturn924765search1turn924765search0

**API e interoperabilidad.** Congelar una interfaz corporal versionada solo cuando las semánticas hayan sobrevivido a varios cuerpos y backends. La propuesta 0.1 actual es una excelente base conceptual —pedido ≠ resultado, estado persistente, frontera de conservación, instrumentación separada— pero todavía no debe convertirse en ABI. citeturn733784view3

**Empaquetado.** El cierre tecnológico debería producir un paquete reproducible con formato de especificación corporal, loader/instanciador, runtime, backends aceptados, pruebas de invariantes, ejemplos, organismos de referencia, benchmarks, documentación de interfaces y artefactos de replay. Esta es una propuesta de producto derivada del mandato adjunto. fileciteturn0file0

### Criterios de finalización de BodyLab

BodyLab no debería declararse terminado porque “la investigación está completa”, sino cuando el producto reúna evidencia suficiente en un dominio declarado. El conjunto mínimo que recomiendo es el siguiente:

| Criterio indispensable | Evidencia requerida |
|---|---|
| Sistema ejecutable | Instalación limpia y ejecución reproducible en plataforma de referencia |
| Generación corporal | ≥ varias morfologías estructuralmente distintas usando la misma infraestructura; número exacto a preregistrar según la representación elegida |
| Generalización | Organismos reservados instanciables sin código especial |
| Materialidad | Balances cuerpo+entorno y crecimiento/reparación con materia explícita |
| Física | Masa, contactos, fuerzas y capacidades dependientes de estructura |
| Fisiología | Mantenimiento y al menos un conflicto real entre procesos por recursos |
| Desarrollo | Cambio intraindividual causal por historia en organismos que lo permitan |
| Daño y pérdida | Deterioro y pérdida irreversible de al menos una función sin contador de muerte |
| Sensores/actuadores | Capacidades derivadas de componentes físicos y accesibles por interfaz limitada |
| Persistencia | Save/load/replay con equivalencia dentro de tolerancias |
| Coexistencia | Múltiples organismos compartiendo recursos y contacto sin violar balances |
| Rendimiento | Dominio declarado de componentes/organismos con CPU/RAM medidos |
| Interfaz | Contrato documentado cuerpo↔entorno↔controlador↔instrumentación |
| Candidato Nilo | Al menos un cuerpo de referencia compatible con la interfaz, sin declararlo anatomía definitiva |

Estos criterios no fijan todavía cantidades arbitrarias de especies, componentes o FPS. Cada gate deberá convertirlos en umbrales cuantitativos después de medir baseline, error numérico y presupuesto. Ese procedimiento coincide con la metodología ya vigente: tolerancias justificadas, controles, sensibilidad y criterios preregistrados. citeturn916912view2

No deberían ser requisitos para BodyLab 1.0: reproducción, evolución generacional, química molecular completa, órganos humanos, inteligencia, autonomía deliberada, lenguaje, sociedad, integración efectiva con otros labs, morfogénesis abierta exitosa o simulación “realista” de cualquier organismo terrestre. Esas exclusiones son compatibles con las fronteras actuales de BodyLab y del programa Nilo. citeturn575608view1turn575608view4

### Próximos pasos inmediatos

La siguiente unidad con mayor valor informativo es **diseñar y preregistrar G0 de la tercera etapa: representación corporal generativa**, sin implementar todavía el sistema completo. Debe comparar formalmente tres representaciones candidatas —modular/topológica, voxel/deformable y celular/local— contra F-local/P-local en los mismos requisitos: diversidad, balances, crecimiento, desarrollo, coste, persistencia e independencia del controlador.

En paralelo documental, conviene inspeccionar de forma reproducible cuatro stacks y no más de lo necesario: **MuJoCo flex**, como continuidad mínima; **EvoGym** o un voxel solver equivalente como control morfológico barato; **Genesis World o SOFA**, solo para establecer el techo físico de deformables; y **Process-Bigraph**, únicamente como referencia de composición multirritmo. Biomaker CA debe entrar en la evaluación X, no como dependencia principal. Sus licencias y capacidades actuales permiten hacer esas evaluaciones sin coste de software: MuJoCo y Genesis son Apache-2.0, EvoGym MIT, Process-Bigraph Apache-2.0, SOFA core LGPL. citeturn128506search4turn128506search0turn912732search9turn514631search0turn912732search4

La primera implementación posterior al gate debería intentar **reexpresar F-local como una instancia de un sistema genérico de componentes**, sin cambiar su comportamiento. Si no puede hacerse limpiamente, la abstracción propuesta es incorrecta. Si puede, el segundo paso sería crear un organismo topológicamente distinto usando el mismo motor y procesos. Solo después incorporaría crecimiento estructural. Esta secuencia permite conservar toda la evidencia existente y reducir el riesgo de reemplazar simultáneamente física, fisiología y arquitectura. citeturn733784view2turn733784view0

La principal decisión que debe permanecer abierta es el backend físico definitivo. También deben quedar abiertas la granularidad de los componentes, la necesidad de deformables continuos, la utilidad de morfogénesis abierta, el formalismo de composición de procesos, la cantidad de tipos materiales y la inclusión de temperatura/agua. En cambio, ya existen fundamentos suficientes para fijar cuatro invariantes: **conservación explícita, estructura físicamente causal, separación cuerpo/controlador/instrumentación y ausencia de una política de supervivencia embebida**. citeturn916912view2turn733784view3turn733784view0

La conclusión general es que BodyLab está en un punto favorable: **ya no necesita demostrar que un cuerpo artificial puede tener estados materiales causalmente relevantes; necesita demostrar que esos principios pueden convertirse en un sistema que produzca cuerpos diferentes**. La esfera 0.1 debería sobrevivir como patrón de referencia. El próximo gran salto no es añadirle órganos: es transformar las leyes que hoy están codificadas para una entidad en un sistema de constitución corporal reutilizable, y someter ese sistema a organismos que todavía no existen cuando se diseña. citeturn733784view1turn575608view1