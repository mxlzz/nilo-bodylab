# Plan auditable — aprobado 2026-11-25

Se conserva E0.01 del scaffold original (H0.01 en propuesta de chat). E0 se amplía; E1–E3 originales se refinan. La fase activa y los gates se consultan en STATE.json, fuente canónica. Las fases posteriores son condicionales: ningún protocolo, motor ni tecnología aprobado por anticipado.

| Hito | Dependencia | Resultado y aceptación del gate |
|---|---|---|
| E0 antecedentes y selección | Ninguna | Inventario trazable, requisitos y brechas; alternativas, licencias/versiones/coste de finalistas y protocolo E1 preregistrado. G0 antes de ejecución. |
| E1 bioenergética mínima | G0 | A0 vs candidato de flujos; balances, convergencia, perturbación/recuperación y coste contrastados. G1 decide qué conservar. |
| E2 regulación y límites | G1 | Solo mecanismos necesarios (agua, nutrición, temperatura, fatiga/daño/recuperación según evidencia); perturbaciones combinadas, sin recursos creados ni correcciones ocultas. G2. |
| E3 cuerpo físico fijo | G1,G2 (orden ajustable con razón) | Geometría sencilla, contactos, sensores, actuación y trabajo acoplados; controlador intercambiable, sin acceso privilegiado; balance y replay. G3 valida base común o reformula/cierra. |
| P1 desarrollo condicionado | G3 | Plan corporal parcial vs fijo en condiciones y presupuesto comparables; cambios dentro de una vida por historia/recursos, efecto funcional y coste. G-P1. |
| P2 ciclo vital y robustez | G-P1 | Desarrollo, envejecimiento y muerte cuando pertinentes; escenarios reservados, sensibilidad, ablación y transferencia entre sustitutos; mecanismo mínimo y límites. G-P2. |
| X1 factibilidad morfogénesis abierta | G3 y oportunidad justificada | Pregunta independiente y recurso acotado; comparar modelos locales/celulares/estructurales existentes; no confundir patrón emergente con organismo funcional. G-X1 puede cerrar sin ejecución. |
| X2 contraste abierto | G-X1 | Formación/reorganización dentro de una vida, coste material y continuidad funcional, comparación con fijo y/o P en condiciones equivalentes. G-X2 decide continuar, transferir mecanismo o cerrar. |
| F síntesis | P2 o cierre justificado de P | Dictamen de suficiencia, limitaciones y transferibilidad. X no bloquea P ni F; integrar con Nilo requiere gate/aprobación externos. |

Cada gate requiere auditoría en audits/ y criterio cuantitativo preregistrado por ensayo. No escalar si modelo simple satisface requisitos. Unidades verificables, sucesivas si el usuario solicita y no hay dependencia pendiente. No iniciar campañas paralelas con escrituras conflictivas.

## E0 — tareas
- **E0.01 (siguiente)**: leer objetivo, D001, RESEARCH y auditoría externa Nilo enlazada; matriz R1–R7 → observable → evidencia de referencia → falsificador → exclusión; definir consultas reproducibles, fuentes, inclusión/exclusión y límites antes de búsqueda adicional. Entregable evidence/E0.01.md. Aceptación: cada R tiene observable y falsificador o incertidumbre explícita; cribado y registro de búsqueda definidos; antecedentes internos recuperados sin duplicar auditoría. No seleccionar motor ni escribir simulador. Guardar LOG/STATE/STATUS. Siguiente E0.02.
- E0.02: revisión científica dirigida y búsqueda por citas; extender RESEARCH con fuentes originales, alcance, resultados, brechas y contraejemplos. Aceptación: referencias primarias de finalistas, límites y preguntas abiertas.
- E0.03: cribado técnico (código, licencias por componente, versiones/commits, dependencias, mantenimiento, coste y evidencia). Aceptación: matriz comparable, inaccesibles explícitos, no copiar sin permiso.
- E0.04: comparar adoptar/adaptar/combinar/desarrollar mínimo/cerrar por R1–R7 y coste. Aceptación: decisión fundamentada, descartes y dudas discriminantes.
- E0.05: reproducir únicamente ejemplos mínimos de finalistas si necesario y seguro, con preregistro y controles. Aceptación: resultado verificable o bloqueo con recuperación, sin afirmar validación integral.
- E0.06: protocolo E1: baseline A0, alternativa justificada, fronteras, unidades, ecuaciones, escenarios, métricas/tolerancias, coste, convergencia/replay, condiciones de rechazo. Aceptación: preregistro auditable sin umbrales post hoc.
- E0.07: G0 audita trazabilidad y adecuación; decidir avanzar/corregir/replantear/pausar/cerrar. Aceptación: auditoría registrada, protocolo apto según coordinación Nilo. Respetar gates y solicitar autorización ante cambios sustantivos o costes pagos.

## Hipótesis candidatas, no resultados
H-common: flujos acoplados mejoran coherencia causal frente a indicadores independientes. H-P: plasticidad histórica aporta cambio funcional útil sin coste desproporcionado frente a fijo. H-X: organización abierta puede mantener estructuras funcionales sin anatomía final prescrita. Reformular con E0 antes de ensayar; ninguna confirmación obligatoria.

## E2 — secuencia operativa (2026-11-25, posterior a G1)
Ver evidence/E2.01.md. E2.01 cribado; E2.02 capacidad térmica y balance acoplado E1 (preregistro, implementación, ejecución); E2.03 criba y contraste agua/calor si justificado; E2.04 límites funcionales, daño/reparación si causalmente definidos; E2.05 contraste conjunto y G2. Cada ensayo requiere preregistro propio; diferir mecanismos con razón y no reclamar validación integral. Sin cambio de objetivo ni arquitectura. 

## E3 — secuencia operativa (2026-11-25, posterior a G2)
Ver [evidence/E3.01.md](evidence/E3.01.md). E3.01 cribado; E3.02 referencia mecánica restringida con cuerpo finito, reacción, contacto y ledger; E3.03 comparación de motor reutilizable cuando acceso/licencias/recursos verificados; E3.04 cuerpo fijo situado y frontera sensorial/material; E3.05 perturbación material y disposición de daño/reparación; G3 auditoría de suficiencia para P/X. Cada ensayo preregistrado; no seleccionar motor por anticipado ni confundir referencia guiada con cuerpo completo. Bloqueo de acceso externo solo afecta unidades dependientes; no afirmar contraste realizado si falta. Criterios de gate y tolerancias por ensayo en evidencia/protocolos.

## E3.06 — corrección G3 (2026-11-26)

Dictamen [G3 inicial](audits/G3.md): E3.01–05 completas en alcance restringido; G3 no superado. Contraste conjunto acotado de cuerpo fijo: reserva compartida, locomoción situada, deterioro y reparación material, acceso local, historia sin reset, balances, frontera sensorial, referencia y replay. Cribado → preregistro → implementación → ejecución → revisión → reevaluación G3. Térmica/hídrica solo con causalidad compatible y pregunta discriminante; justificar exclusiones. No abrir P/X antes de dictamen, no agregar requisitos de anatomía, integración, muerte global ni fisiología exhaustiva. 

## P1 — continuidad tras G3 (2026-11-26)

[G3 reevaluado](audits/G3-recheck.md): base fija C02 suficiente en dominio restringido. P1 inicia con cribado de desarrollo individual y plasticidad física, luego preregistro, implementación, ejecución, revisión y G-P1. Fijo conserva reparación, recursos y costes equivalentes; distinguir reparación de cambio funcional por historia. Evaluar crecimiento/redistribución con materia, energía y mecánica explícitas, sin asumir anatomía final ni utilidad adaptativa. X elegible solo por oportunidad justificada y acotada, no bloqueante.

P1-screen completado: [cribado](evidence/P1-screen.md). P1-M01: contrastar depósito funcional condicionado por historia mecánica local con plan fijo equivalente, incluyendo coste y cambio de historia. Preregistro primero; verificar transferencia situada antes de G-P1, no asumirla. Sin elección anatómica definitiva.

P1-M01 revisado: H1 apoyada, H2 rechazada. Ver [revisión](evidence/P1-M01-review.md). Próxima P1-transfer-screen: evaluar transferencia situada acotada del mismo mecanismo a C02, con reparación y desarrollo competidores por recursos, o cierre/replanteo justificado. Diferir reversibilidad hasta demostrar pregunta discriminante; no retocar distribución M01. G-P1 sigue abierto.

P1-transfer-screen completado: [cribado](evidence/P1-transfer-screen.md). P1-C01 contrastará transferencia situada de M01 a C02, con precursor y reserva comunes, desgaste de nuevas regiones y orden de eventos como intervención, no política de supervivencia. Preregistro → implementación → ejecución → revisión → G-P1. Reversibilidad diferida; H2 M01 negativa preservada.

## P2 — continuidad tras G-P1 (2026-11-30)

[G-P1](audits/G-P1.md) superado en dominio restringido. P1-C01 causalidad situada aceptada, utilidad condicionada y H2 M01 negativa. C02 fijo y C01 depósito opcional como controles; no selección definitiva. P2-screen: pérdida funcional acumulada, reversibilidad de agotamiento, irreversibilidad operacional bajo acciones físicamente admitidas; comparar mecanismos y alternativas, preregistro, contraste y G-P2. No muerte por contador, no suponer locomoción como función esencial única. X condicional no bloqueante.

P2-screen completado: [cribado](evidence/P2-screen.md). P2-V01: banco de referencia de intercambio pasivo, desgaste por trabajo de flujo, reparación común, estados recuperables e invariantes de pérdida de automantenimiento; preregistro → implementación → ejecución → revisión, transferencia situada condicional antes de G-P2. Sin criterio de muerte impuesto.

P2-V01 9/9 y revisado; [revisión](evidence/P2-V01-review.md). [Cribado transferencia](evidence/P2-transfer-screen.md): P2-C01 contrasta fallo de intercambio por desgaste en trayectoria situada con contacto real, C02 como base física, sin nueva química ni crecimiento obligatorio. Preregistro → implementación → ejecución → revisión → G-P2. No declarar muerte global.

P2-C01 revisado ([revisión](evidence/P2-C01-review.md)); [G-P2](audits/G-P2.md) superado con alcance restringido. F-synthesis: matriz R1–R7 de suficiencia/insuficiencia, mecanismos reutilizables y controles, negativos, límites de transferencia y disposición explícita. No afirmar candidato integrado ni seleccionar arquitectura; X condicional no bloqueante. Nuevos ensayos solo si pregunta discriminante justificada y alcance aprobado.

## F — disposición (2026-11-30)

[F-synthesis](evidence/F-synthesis.md) completada: fundamentos positivos restringidos, familia de mecanismos y control fijo; no cuerpo integrado. Propuesta de segunda etapa: candidato corporal experimental unificado en BodyLab, con pregunta de competencia de flujos/reparación/desarrollo, controles y protocolo nuevo. No aprobada ni iniciada. X sigue elegible no bloqueante. STATE espera decisión de alcance; no modificar el plan aprobado retroactivamente.

## Segunda etapa U — aprobada 2026-11-30
[D002](decisions/D002.md) autoriza candidato corporal unificado aislado, no integración externa. Objetivo R1–R7 intacto. F histórico cerrado.
- U0 compatibilidad: cribado de C02/P1-C01/P2-C01, banco de referencia de composición (competencia triple, orden, balances, invariancia y reentrada), preregistro/implementación/ejecución/revisión; GU0 exige compatibilidad de stocks/eventos y límites explícitos o replanteo.
- U1 cuerpo situado unificado mínimo: reutilizar control C02 y mecanismos justificados, contrastar ablaciones fijas y plásticas, contacto, balances físicos, orden y referencias; GU1 exige trayectoria única persistente con coexistencia causal, no ventaja plástica obligatoria.
- U2 ciclos persistentes: actividad/recarga/privación, perturbación y reparación repetidas sin reset; recursos externos finitos, comparar historia y condiciones reservadas. Evaluar si reposición/reciclaje estructural es pregunta discriminante, no agregar por defecto; GU2 distingue agotamiento recuperable, pérdida estructural y límites de automantenimiento.
- U3 regulación involuntaria y capacidad de automantenimiento: contrastar leyes locales constitutivas vs calendarios de eventos, coste y perturbaciones; no política de supervivencia ni metas. Reabrir calor/agua únicamente si necesaria dependencia causal (referencias E2). GU3 decide suficiencia o límites.
- U4 robustez y reducción: escenarios reservados nuevos, ablaciones, sensibilidad, coste, referencia y reproducción; comparar complejidad con fijo, no ajustar para garantizar supervivencia. GU4 decide candidato o cierre negativo.
- U5 síntesis, auditoría y propuesta versionada de interfaz, no ABI impuesto ni conexión a otros labs. GU5 dictamina aptitud restringida/inaptitud, próximos riesgos y autorización separada para integración.
Cada unidad exige protocolo congelado, presupuesto, negativos y dictamen; los detalles futuros son condicionales. X permanece elegible no iniciada.

U0-E01 revisado ([evidencia](evidence/U0-E01-review.md)); [GU0](audits/GU0.md) superado restringidamente. U1-screen: inspeccionar fuentes congeladas P1/P2 y diseñar contraste situado con historia mecánica real, contacto y reserva compartida para los tres mecanismos. Preregistro nuevo antes de implementar.

[U1 cribado](evidence/U1-screen.md) y [U1-C01 preregistro](experiments/U1-C01/protocol.md): 19 casos, comparación por orden y presupuesto, historia y contacto real. Implementación congelada antes de corrida.

[U1-C01 revisión](evidence/U1-C01-review.md) y [GU1](audits/GU1.md): superado en dominio situado restringido. U2-screen deberá distinguir sostenibilidad energética de la inversión en recambio, persistencia, acceso repetido y materia finita; no ajustar retrospectivamente U1 ni introducir supervivencia impuesta.

[U2 cribado](evidence/U2-screen.md) y [U2-C01 preregistro](experiments/U2-C01/protocol.md): contraste de persistencia y coste de recambio alrededor del umbral energético .065J, tres ventanas, sin reset. Implementación próxima.

[U2-C01 revisión](evidence/U2-C01-review.md) y [GU2](audits/GU2.md) superado restringidamente. U3-screen: comparar regulación constitutiva local con calendarios y examinar reposición estructural solo ante pregunta discriminante. Mantener controles, negativos y frontera de agencia.

[U3-screen](evidence/U3-screen.md) y [U3-C01](experiments/U3-C01/protocol.md): comparación de reacciones disparadas por estado con agenda U2; oportunidad física desplazada y competencia. Implementar y congelar antes de ejecutar.

[U3-C01 ejecución incompleta](evidence/U3-C01-incomplete.md); [U3-C01a](experiments/U3-C01a/protocol.md) corrección instrumental preregistrada para completar evidencia faltante sin retocar física ni criterios científicos. GU3 abierto.

[Revisión U3-C01a](evidence/U3-C01a-review.md) y [GU3](audits/GU3.md): superado en dominio de reacciones disparadas por estado; timeout original preservado. U4-screen: perturbaciones reservadas y reducción, mantener controles fijo/plástico y negativos, sin imponer supervivencia.

[U4-screen](evidence/U4-screen.md) y [U4-C01](experiments/U4-C01/protocol.md): robustez/reducción en condiciones reservadas y nueva restricción de trabajo de intercambio. H1 física y H2 funcional separadas. Implementación próxima.

[U4-C01 revisión](evidence/U4-C01-review.md) y [GU4](audits/GU4.md): superado restringidamente; conservar fijo local como baseline y extensión plástica histórica. U5 síntesis y propuesta de interfaz versionada, sin integración.

[U5 síntesis](evidence/U5-synthesis.md), [candidato 0.1](docs/CANDIDATE_BODY_0.1.md) y [propuesta interfaz 0.1](docs/BODY_INTERFACE_PROPOSAL_0.1.md) completados. GU5 auditoría final antes de cerrar D002.

[GU5](audits/GU5.md) superado restringidamente: D002 U0–U5 cerrada. Estado espera nueva decisión de dirección según [U5-synthesis](evidence/U5-synthesis.md). No iniciar etapa adicional o integración sin aprobación.

## D003 — Ruta aprobada hacia BodyLab 1.0 (2026-11-30)
I E0–E3/P1/P2/F cerrada; II U0–U5 cerrada (GU5 restringido). No repetir salvo necesidad de transferencia. Los siguientes gates son nuevos, no sustituyen G0–G3 históricos; detalles condicionales al contraste.
| Etapa | Unidades | Gate |
|---|---|---|
| III representación generativa | G.01 requisitos/incertidumbres/criterios; G.02 herramientas y representaciones; G.03 modular/articulada; G.04 deformable/voxelada; G.05 factibilidad celular/local; G.06 selección provisional; G.07 generador; G.08 transferencia 0.1 | GG: cuerpos estructural y funcionalmente distintos sin código por organismo, balances, coste y contraste con controles |
| IV organismos dinámicos | D.01 incorporación/transformación materia; D.02 distribución recursos/energía; D.03 crecimiento/remodelación; D.04 desarrollo histórico; D.05 percepción/actuación; D.06 mantenimiento/daño/recuperación; D.07 regulación involuntaria; D.08 envejecimiento/pérdida de viabilidad/muerte; D.09 consolidación | GD: transformaciones materiales y fisiología causal, persistencia y muerte operacional integral contrastadas |
| V generalización y coexistencia | V.01 diversidad; V.02 morfologías reservadas; V.03 interacción física; V.04 competencia por recursos finitos; V.05 persistencia; V.06 rendimiento; V.07 optimización si necesaria | GV: generalización y coexistencia con balances y dominio de coste medido |
| VI BodyLab 1.0 | T.01 consolidación runtime; T.02 especificación/generador; T.03 biblioteca; T.04 candidato Nilo; T.05 interfaces y sustitutos; T.06 empaquetado/documentación; T.07 auditoría | GT: criterios OBJECTIVE D003 completos, instalación limpia y evidencia reproducible, o declarar brechas/inaptitud |
G.03–05 pueden explorarse independientemente con presupuesto acotado tras G.02; no obligación de ejecutar todas si cribado suficiente. G.06 selecciona, combina o descarta, no garantiza arquitectura. P principal, fijo permanente, X no bloqueante: G.05 factibilidad, X2 tras referencia parcial si justificado; no retrasar IV–VI por X. Medir tiempo/RAM por componente/contacto/proceso desde primeras pruebas. Revisar hitos y coste de oportunidad. No anticipar optimización, interfaces obligatorias ni motor final.
G.01 [matriz inicial](evidence/G01.md) completada documentalmente con D003; siguiente G.02 cribado dirigido y protocolo antes de experimentar. 

[G.02 cribado](evidence/G02-screen.md) y [G03-A01 preregistro](experiments/G03-A01/protocol.md): primero referencia de incorporación material con transferencia de momento y disipación explícita; comparación ingenua. G.03 no cerrada, no arquitectura seleccionada. Contrastes de backend y diversidad después de revisión; G.04/05 condicionales según D003.

[G03-A01 revisión](evidence/G03-A01-review.md): C1–C5 true, unión analítica con transferencia de momento necesaria; backend y diversidad siguen pendientes. G.03-backend-screen próximo.

[G.03 backend screen](evidence/G03-backend-screen.md) y [G03-B01](experiments/G03-B01/protocol.md): contraste de reconstrucción y transferencia física; implementar antes de ejecutar. API nativa sólo sondeo.

[G03-B01 revisión](evidence/G03-B01-review.md): C1–C7 aceptados; G.03 factibilidad rígida restringida completada, no backend definitivo. G.04 cribado deformable/voxel y pregunta discriminante siguiente.

[G.04 cribado](evidence/G04-screen.md) y [G04-A01](experiments/G04-A01/protocol.md): enlace elástico axial mínimo frente a unión rígida, referencia independiente y refinamiento. No voxel/continuum completo; implementar antes de ejecutar.

[G04-A01 revisión](evidence/G04-A01-review.md): C1–C7 true, contraste axial elástico vs rígido aceptado restringidamente; voxel/continuum diferido hasta necesidad discriminante. G.05 factibilidad local/celular acotada siguiente.

[G.05 cribado](evidence/G05-screen.md) y [G05-A01](experiments/G05-A01/protocol.md): factibilidad de ensamblaje local con contabilidad exacta y conflicto, no morfogénesis física; implementación próxima, X no bloquea P.

[G05-A01 revisión](evidence/G05-A01-review.md): C1–C7 true en banco local estático, no morfogénesis física; X2 diferida no bloqueante. G.06 selección provisional y diseño G.07 siguiente.

[G.06 selección provisional](evidence/G06-selection.md): grafo de componentes materiales con enlaces rígidos/elásticos, adaptador histórico provisional; X2 diferida. G.07 contraste generador físico genérico, G.08 transferencia de candidato 0.1 antes de GG. No arquitectura final.

[G.07 cribado](evidence/G07-screen.md) y [G07-A01](experiments/G07-A01/protocol.md): compilación física genérica con enlaces rígidos/elásticos, contraste mecánico y casos inválidos; implementar antes de ejecutar. G.08 requerido para transferencia fisiológica.

[G07-A01 revisión](evidence/G07-A01-review.md): C1–C7 true, compilador genérico físico restringido; G.08 transferencia causal de candidato 0.1 antes de GG.

[G.08 cribado](evidence/G08-screen.md) y [G08-A01](experiments/G08-A01/protocol.md): primera transferencia causal de puerto y reparación a dos grafos, banco de contacto real estático. No dinámica ni masa mecánica variable; implementar y evaluar antes de GG.

[G08-A01 revisión](evidence/G08-A01-review.md): transferencia restringida, C1–C7 true; GG pendiente.

[GG auditoría](audits/GG.md): superado en dominio restringido, etapa III cerrada; etapa IV D.01 cribado de incorporación y transformación material. Sin integración ni arquitectura definitiva.

[D.01 screen](evidence/D01-screen.md) and [D01-A01](experiments/D01-A01/protocol.md): dynamic approach and ideal conservative attachment, physical material conversion and rejection, continuous clock. Implement before executing; D.02 dependent.

[D01-A01 review](evidence/D01-A01-review.md): D.01 restricted acceptance; D.02 resource/energy distribution screen next.

[D.02 screen](evidence/D02-screen.md), [D02-A01](experiments/D02-A01/protocol.md): local finite counter-exchange versus common pool, exact resource/energy ledger; implementation next.

[D02-A01 review](evidence/D02-A01-review.md): finite local transport restricted acceptance; D.03 growth/remodeling screen next.

[D.03 screen](evidence/D03-screen.md), [D03-A01](experiments/D03-A01/protocol.md): sequential growth without resets; mass-neutral remodeling conditional after review.

[D03-A01 review](evidence/D03-A01-review.md): sequential growth accepted; D03-B01 mass-neutral remodeling next.

[D03-B01 protocol](experiments/D03-B01/protocol.md): mass-neutral remodeling, physical work, persistent state, reversible configuration with irreversible costs.

[D03-B01 review](evidence/D03-B01-review.md): D.03 restricted pass for growth and remodeling; D.04 history-conditioned physical development next.

[D.04 screen](evidence/D04-screen.md), [D04-A01](experiments/D04-A01/protocol.md): history-conditioned remodeling and angular probe, fixed/ablation/energy controls. Implementation next.

[D04-A01 review](evidence/D04-A01-review.md): history-conditioned physical development accepted in restricted domain; D.05 causal perception/actuation screen next.

[D.05 screen](evidence/D05-screen.md), [D05-A01](experiments/D05-A01/protocol.md): bounded native range, limited observation/command and resource-limited force pair. Implementation next.

[D05-A01 review](evidence/D05-A01-review.md): physical sensory boundary and paid actuation accepted in restricted domain; D.06 screen next.

[D.06 screen](evidence/D06-screen.md), [D06-A01](experiments/D06-A01/protocol.md): native fracture and finite repair, preserve pose/clock/ownership and energy; implementation next.

[D06-A01 review](evidence/D06-A01-review.md): physical damage and finite repair accepted in restricted domain; D.07 screen next.

[D.07 screen](evidence/D07-screen.md), [D07-A01](experiments/D07-A01/protocol.md): local involuntary repair and basal competition, implementation next.

[D07-A01 review](evidence/D07-A01-review.md): local involuntary repair accepted in restricted domain; fast/ scarce negative preserved. D.08 aging/viability/death screen next.

[D.08 screen](evidence/D08-screen.md), [D08-A01](experiments/D08-A01/protocol.md): finite reachability, cumulative wear and integral operational loss; D09 physical coupling required. Implementation next.

[D08-A01 failure/diagnosis](evidence/D08-A01-review.md) and [A01a](experiments/D08-A01a/protocol.md): correct no-wear witness consistency, preserve original failure; D.08 remains open.

[D08-A01a review](evidence/D08-A01a-review.md): joint renewal and structural trap accepted in bounded abstract domain; original C5 false preserved. D.09 common runtime contrast and GD audit next.

[D.09 screen](evidence/D09-screen.md), [D09-A01](experiments/D09-A01/protocol.md): common moving body and joint physiological ledger; implementation next, GD pending.

[D09-A01 review](evidence/D09-A01-review.md): common persistent moving body and physiological ledger restricted acceptance; GD audit pending.

[GD audit](audits/GD.md): restricted stage IV acceptance; V.01 diversity and generalization screen next. Preserve limits and unresolved composition requirements for V/T.

[V.01 screen](evidence/V01-screen.md), [V01-A01](experiments/V01-A01/protocol.md), [V02 reservation](experiments/V02-A01/reservation.md): common graph-local runtime, reserved shapes before implementation; no execution.

[V01-A01 original failure](evidence/V01-A01-review.md) and [A01a correction](experiments/V01-A01a/protocol.md): exact prestate comparison diagnostic, no physical or config changes.

[V01-A01a review](evidence/V01-A01a-review.md): common description-driven runtime accepted restrictedly; original C2 false preserved, exact raw equality. V.02 reserved morphology contrast next.

[V02-A01 protocol](experiments/V02-A01/protocol.md): reserved shapes and roles, unchanged V01 runtime/evaluator, independent references. Driver next.

[V02-A01 review](evidence/V02-A01-review.md): reserved morphology generalization accepted in restricted domain, no runtime changes. V.03 shared physical scene interaction screen next.

[V.03 screen](evidence/V03-screen.md), [V03-A01](experiments/V03-A01/protocol.md): shared native collision and independent physiological stores; implementation next.

[V03-A01 review](evidence/V03-A01-review.md): shared native physical interaction accepted restrictedly; V.04 shared finite resource competition next.

[V.04 screen](evidence/V04-screen.md), [V04-A01](experiments/V04-A01/protocol.md): physical resource competition, shared finite donor; implementation next.

[V04-A01 review](evidence/V04-A01-review.md): situated shared finite donor competition accepted restrictedly; V.05 checkpoint persistence next.

[V.05 screen](evidence/V05-screen.md), [V05-A01](experiments/V05-A01/protocol.md): complete checkpoint restore, fresh process, exact comparison; implementation next.

[V05-A01 review](evidence/V05-A01-review.md): exact fresh-process physical/physiological persistence in fixed-topology domain; V.06 performance screen next.

[V.06 screen](evidence/V06-screen.md), [V06-A01](experiments/V06-A01/protocol.md): measured scale and instrumentation cost, explicit CPU reference target; implementation next.

[V06-A01 negative](evidence/V06-A01-review.md) and [V06-B01 diagnostic](experiments/V06-B01/protocol.md): performance reference met; contact scale dependence requires causal diagnosis before closing V.06.

[V06-B01 review](evidence/V06-B01-review.md), [V06-A02](experiments/V06-A02/protocol.md): contact onset diagnosis and explicit impact-only activation band; full scale verification next.

[V06-A02 review](evidence/V06-A02-review.md): corrected scale contrast accepted, original A01 negative retained; V.07 optimization necessity review next.

[V.07 review](evidence/V07-review.md): optimization not justified for tested workload; reopen upon new measured need. GV audit pending.

[GV audit](audits/GV.md): stage V restricted acceptance; Stage VI BodyLab 1.0 opened conditionally, T.01 reusable runtime consolidation screen next. Preserve limitations for GT.


[T.01 screen](evidence/T01-screen.md), [T01-A01](experiments/T01-A01/protocol.md): common contact/uptake contrast, conditional sequence; implementation next. T.01 open.

[T01-A01 original negative](evidence/T01-A01-review.md), [T01-B01](experiments/T01-B01/protocol.md): global margin/gap intervention diagnostic, no acceptance or relaxed threshold.

[T01-B01 review](evidence/T01-B01-review.md), [T01-A02](experiments/T01-A02/protocol.md): full joint acceptance and historical scale regression; no threshold change, T.01 open.

[T01-A02 review](evidence/T01-A02-review.md): common contact law accepted restrictedly, margin0/gap1e-8; zero scale failure retained. T01-C01 growth/topology checkpoint screen next (A02 identifier used for contact regression). T.01 open.

[T01-C01 screen](evidence/T01-C01-screen.md), [protocol](experiments/T01-C01/protocol.md): growth and topology checkpoint, no execution; T.01 open.

[T01-C01 review](evidence/T01-C01-review.md): shared Scene growth and topology-aware restart accepted restrictedly. T01-D01 history/remodeling screen next. T.01 open.

[T01-D01 screen](evidence/T01-D01-screen.md): history-conditioned paid remodeling, ownership/group separation and explicit work escrow; preregistration next.

[T01-D01 protocol](experiments/T01-D01/protocol.md): matched-history paid remodeling and active checkpoint, C01 regression. Implementation next.

[T01-D01 negative](evidence/T01-D01-review.md), [T01-D02](experiments/T01-D02/protocol.md): physical/physiological contrast passed, exact historical regression failed; diagnose before further mechanisms.

[T01-D02 review](evidence/T01-D02-review.md), [T01-D03](experiments/T01-D03/protocol.md): exact original/extension/archive equivalence; full repeat with provenance, original negative retained.

[T01-D03 review](evidence/T01-D03-review.md): full unchanged repeat accepted restrictedly; T01-fracture-repair-screen next. T.01 open.

[T01-E01 screen](evidence/T01-E01-screen.md): shared compliant fracture/repair, local physiology, topology and checkpoint; preregistration next.

[T01-E01 protocol](experiments/T01-E01/protocol.md): native elastic fracture/repair, shared resource and material ledger, fresh checkpoint and exact regression. Implementation next.

[T01-E01 preflight](evidence/T01-E01-preflight.md): frozen implementation, split pinned CI jobs, no native evidence yet. T.01 open.

[T01-E01 incomplete](evidence/T01-E01-review.md), [T01-E02 diagnostic](experiments/T01-E02/protocol.md): original regression passed; native contrast exceeded cap. Diagnose instrumentation before unchanged full repeat. T.01 open.


[D004](decisions/D004.md): user-approved separation of mechanism evidence and operational budgets; [T01-E03](experiments/T01-E03/protocol.md) full unchanged repeat with 180s/process and original C7 preserved. T01-E02 instrumentation diagnostic deferred, not closed, conditional on extended repeat or actual integrated runtime need. T.01 open, GT unchanged.


[D005](decisions/D005.md): selective parallel DAG, three workstreams. A [E03 review](evidence/T01-E03-review.md) -> [E04 offline diagnostic](experiments/T01-E04/protocol.md) -> regression/contrast disposition; B [T01-F screen](evidence/T01-F-parallel-screen.md) -> isolated preregistration/transfer; C [T02 screen](evidence/T02-parallel-screen.md) -> isolated provisional generator compatibility. B/C may advance on frozen accepted baseline; combined T.01 audit and final T.02 acceptance await dependencies. GT unchanged.


[E04 diagnostic review](evidence/T01-E04-review.md): 4/4, reconstructed partial archive exactly; historical numeric/digest difference localized but causal proof pending. [E05](experiments/T01-E05/protocol.md) indexed diagnostic; [F01](experiments/T01-F01/protocol.md) independent isolated perception/actuation; [T02-A01](experiments/T02-A01/protocol.md) independent provisional description intersection. All three preregistered, implementation/preflight next. Aggregate budget 10 runner-min, max three separate one-thread free runners; T.01 joint gate and final T.02 acceptance unchanged.


[E05 review](evidence/T01-E05-review.md): indexed diagnostic accepted, both values one ULP, E06 deterministic norm screen next; E03 still incomplete. [T02-A01 review](evidence/T02-A01-review.md): provisional intersection accepted, static capability-gap analysis next. F01 implementation still pending. No shared runtime edit or joint gate closure.


[F01 isolated review](evidence/T01-F01-review.md): 7/7, exact historical guard on this host; no concurrent physiology/repair. [E06 screen](evidence/T01-E06-screen.md): deterministic norm alternatives, preregistration next. [T02 gap analysis](evidence/T02-gap-analysis.md): full T.02 waits joint T.01; B waits fracture evidence/disposition, C waits joint acceptance. Stored F01/T02 raw copy verification required before gate. D005 batch completed, GT unchanged.


[E06 preregistration](experiments/T01-E06/protocol.md): numerical witness with bounded dual-runner coverage and B/C archive verification; no shared edit, joint gates unchanged.


[E06 review](evidence/T01-E06-review.md): cross-CPU norm discrepancy reproduced on identical inputs; hypot selected by reference accuracy. B/C archive SHA checks passed. [E07](experiments/T01-E07/protocol.md) full isolated C01 contrast next; all original tolerances and historical evidence retained. T.01/T.02 remain open.


[E07 setup failure](evidence/T01-E07-review-incomplete.md) preserved; [E07a](experiments/T01-E07a/protocol.md) two clean checkout trees, unchanged criteria and source intervention, native CI next. No scientific observation yet.


[E07a review](evidence/T01-E07a-review.md): restricted local C01 equivalence, cross-model coverage incomplete. Defer optional numerical migration; [E08](experiments/T01-E08/protocol.md) original fracture repeat with recovered archive and corrected timing harness, original guard intact. B/C wait, GT open.


[E08 review](evidence/T01-E08-review.md): original native fracture/repair accepted 7/7 including original runtime cap and exact replay/regression. E08 copy verification and joint compatibility screen next; no shared edit, T.01/GT open; C waits joint T.01.


[Joint screen](evidence/T01-joint-screen.md): composition conflicts identified; J01 scoped fracture+paid actuation+physiology contrast preferred, before subsequent growth/remodeling/viability audit. [E08a](experiments/T01-E08a/protocol.md) stored archive verifier activated. C waits joint T.01.


[E08a incomplete review](evidence/T01-E08a-review.md): exact stored archive and completeness observed; verifier exceeded RAM cap before evaluator. [E08b](experiments/T01-E08b/protocol.md) streaming successor under unchanged caps, J01 waits full verification.


[E08b review](evidence/T01-E08b-review.md): exact stored archive and original evaluator verdict, both caps satisfied. [J01 protocol](experiments/T01-J01/protocol.md): joint paid force, fracture/repair and metabolism, implementation next; full T.01 remains open. C waits joint gate.


[J01 implementation checkpoint](evidence/T01-J01-implementation.md): isolated adapter/driver/config written; evaluator, regression and preflight next. No experimental result.


[J01 evaluator checkpoint](evidence/T01-J01-evaluator.md): scalar evaluator and reference-only preflight script written; regression/witness harness and actual preflight next. No native result.


[J01 CI dispatch](evidence/T01-J01-ci.md): reference preflight/regression and dependent native contrast activated under original caps; review required before further work.


[J01 native review](evidence/T01-J01-review.md): 8/8, restricted joint contrast passed; exact stored archive verification and J02 growth/remodeling screen next. T.01/GT remain open.


[J01a protocol](experiments/T01-J01a/protocol.md): exact archived J01 integrity/evaluator check activated; J02 screen follows acceptance.

[J01a review](evidence/T01-J01a-review.md): exact archive and original 8/8 verdict verified. [J02 screen](evidence/T01-J02-screen.md): phase-restricted group-specific growth and invariant material attachment before remodeling and viability audit; preregistration next. T.01/GT open.

[J02 growth protocol](experiments/T01-J02/protocol.md): frozen group-specific growth and material anchor, scalar feasibility gate before native implementation; T.01/GT open.

[J02 local attempt](evidence/T01-J02-reference-local.md): numerical feasibility pass, RAM cap failed. [R01](experiments/T01-J02-R01/protocol.md) unchanged isolated reference retry before native implementation.

[J02-R01 review](evidence/T01-J02-R01-review.md): scalar C1 accepted exactly within original caps. [J02 transaction implementation](evidence/T01-J02-implementation.md): isolated growth and fixture written, strict checkpoint/driver/evaluator/regression pending; T.01/GT open.

[J02 checkpoint/driver](evidence/T01-J02-checkpoint-driver.md): strict composed state and two fresh cuts implemented; separate evaluator, regression and compile/preflight next. No native result, T.01/GT open.

[J02 evaluator](evidence/T01-J02-evaluator.md): scalar comparison, ledger/transaction and checkpoint predicates implemented; regression/CI harness next, no native result.

[J02 native dispatch](evidence/T01-J02-ci.md): frozen regression/compile/scalar preflight and dependent contrast activated, original caps; T.01/GT open.

[J02 original failure](evidence/T01-J02-original-review.md): regression passed, anchor placement failed. [R02](experiments/T01-J02-R02/protocol.md): compile-time site and diagnostic, unchanged contrast.

[R02 review](evidence/T01-J02-R02-review.md): compiled material anchor witness passed; full contrast incomplete at parent checkpoint recipe validation. [R03](experiments/T01-J02-R03/protocol.md) canonical JSON boundary witness and unchanged validator/contrast; verify R02 partial archive before native. T.01/GT open, C waits joint validation.

[R03 native review](evidence/T01-J02-R03-review.md): C1-C7 passed, exact replay, canonical scalar normalization confirmed. [J02a](experiments/T01-J02a/protocol.md) offline archive integrity before restricted growth acceptance and remodeling screen. T.01/GT open, C waits joint validation.

[J02a review](evidence/T01-J02a-review.md): exact archive and original 7/7 verdict accepted within caps. [J03 screen](evidence/T01-J03-screen.md): distinct typed remodeling member, material anchor and finite ledger; reference feasibility preregistration next. T.01/GT open; C waits joint audit.

[J03 protocol](experiments/T01-J03/protocol.md): frozen distinct T ideal latch and scalar feasibility, 22 scenarios and replay; native implementation waits C1. T.01/GT open.

[J03 reference review](evidence/T01-J03-reference-review.md): C1 scalar feasibility accepted, exact replay within caps. [Native contract](experiments/T01-J03/native-contract.md): isolated adapter and budget frozen; archive preflight, checkpoint/driver/evaluator before dispatch. T.01/GT remain open.

[J03 adapter](evidence/T01-J03-adapter.md): isolated native implementation written, strict checkpoint/driver and separate evaluator pending; no native result.

[J03 checkpoint/driver](evidence/T01-J03-checkpoint-driver.md): strict current partition, phase and ledgers, three fresh cuts and malformed controls implemented; separate evaluator and regression/preflight next. No native result.

[J03 evaluator](evidence/T01-J03-evaluator.md): detailed scalar trace and separate evaluator implemented; regression/preflight next. No native result.

[J03 preflight](evidence/T01-J03-preflight.md): compile, exact scalar/archive and frozen native regression/no-option guard activated; review before treatment dispatch. T.01/GT open.

[J03 preflight review](evidence/T01-J03-preflight-review.md): all frozen controls accepted; native contrast dispatched, review and archive verification pending. T.01/GT open.


[J03 native review](evidence/T01-J03-review.md): C1-C7 pass, 22+22 exact replay within caps; [J03a](experiments/T01-J03a/protocol.md) stored archive integrity activated before T.01 joint viability audit. GT open.

[J03a review](evidence/T01-J03a-review.md): exact archive and unchanged full 7/7 verdict verified within caps; restricted remodeling accepted. T.01 joint viability audit next, including remaining composition/sensing/terminal viability gaps. GT open; T.02 waits joint acceptance.

[Joint viability audit](evidence/T01-joint-viability-audit.md): T.01 remains open; [J04-R01](experiments/T01-J04-R01/protocol.md) exact scalar transfer reference first, J05 positive sensing screen independent; C waits joint acceptance.

[J04-R01](experiments/T01-J04-R01/protocol.md): exact scalar reference CI activated, review before native transfer. [J05 screen](evidence/T01-J05-screen.md): native ray reuse and current-group exclusion semantics; independent sizing next. C waits T.01.

[J04-R01 review](evidence/T01-J04-R01-review.md): scalar 5/5 exact replay, archive verification pending, native transfer screen next; J05 independent sizing ready. T.01 open.

[J04 native screen](evidence/T01-J04-native-screen.md): conditional post-remodel continuation, explicit environmental exchange ledger; [J05-R01](experiments/T01-J05-R01/protocol.md) read-only ray and coasting sizing, R01 archive integrity. Native protocols await separate outcomes. T.01 open.

[J05-R01 review](evidence/T01-J05-R01-review.md): 4/4, both coasting witnesses and 682 ray comparisons pass, J04-R01 stored archive verified. [J04 native protocol](experiments/T01-J04/protocol.md) and [J05 native protocol](experiments/T01-J05/protocol.md) frozen independently; implementation/preflight next. T.01 open.

[J04/J05 initial implementation](evidence/T01-J04-J05-initial-implementation.md): isolated continuation/reference and reserved sensor coverage diagnostic; static preflight review before completing native drivers. T.01 open.

[J04/J05 preflight review](evidence/T01-J04-J05-preflight-review.md): J04 reference passed, original J05 coverage failed; [J05-R02](experiments/T01-J05-R02/protocol.md) prospective restricted coverage, original negative retained. Drivers/evaluators next. T.01 open.

[J05-R02 implementation](evidence/T01-J05-R02-implementation.md): paired driver and independent evaluator written; preflight/native dispatch pending. J04 driver/evaluator next.

[J04 implementation](evidence/T01-J04-driver-evaluator.md): continuation driver, exact witnesses and separate evaluator complete; both tracks ready for full preflight and native dispatch.

[Native dispatch](evidence/T01-J04-J05-R02-dispatch.md): independent guarded J04 and J05-R02 workflows activated; review, archive verification, then joint audit. T.01 open.

[Original failure review](evidence/T01-J04-J05-R02-original-review.md): J04 infrastructure-only retry R02 active, J05-R02 exact replay but C2/RAM fail; [J05-R03](experiments/T01-J05-R03/protocol.md) offline correction and full archive verification next. T.01 open.

[J05-R03](experiments/T01-J05-R03/protocol.md): offline exact archive and phase-correct comparison activated; J04-R02 independent retry active. T.01 remains open.

[J05-R03 review](evidence/T01-J05-R03-review.md): corrected offline 6/6, exact native archive, restricted sensing accepted. [J04-R03](experiments/T01-J04-R03/protocol.md): fix overbroad source guard only; original/R02 setup failures retained. T.01 open.


[J04-R03 review](evidence/T01-J04-R03-review.md): native C1–C6 pass, restricted viability contrast. [J04a](experiments/T01-J04a/protocol.md) stored archive verification activated before joint compatibility audit. T.01/GT open.


[J04a review](evidence/T01-J04a-review.md): exact stored evidence and original verdict accepted. [Joint compatibility audit](evidence/T01-joint-compatibility-audit.md): T.01 OPEN; joint mechanism evidence accepted restrictedly, generic common state/operation binding still missing. [K01 screen](evidence/T01-K01-screen.md): minimal extraction and discriminating transfer preregistration next. T.02 waits; GT open.


[K01 protocol](experiments/T01-K01/protocol.md): frozen data-bound runtime transfer, identity renaming and reserved bent competitor; C1 independent reference/preflight implementation next. No native dispatch or T.01 closure. T.02 waits.


[K01 reference implementation](evidence/T01-K01-reference-implementation.md): guarded independent scalar/reference and archive verification CI activated. Review C1 and durable manifest/oracle before native runtime extraction. T.01/GT open.


[K01 original reference review](evidence/T01-K01-reference-original-review.md): all historical archive verdicts exact, new input inverse assertion failed. [K01-R01](experiments/T01-K01-R01/protocol.md) typed ID transformation retry activated, no scientific changes. T.01 open.


[K01-R01 review](evidence/T01-K01-R01-review.md): C1 scalar pass, typed mapping and reserved geometry feasible. [K01a](experiments/T01-K01a/protocol.md) exact durable manifest/oracle and unchanged replay activated before native extraction. T.01/GT open.


[K01a review](evidence/T01-K01a-review.md): exact durable reference accepted, C1 closed. [Native foundation](evidence/T01-K01-native-foundation.md): typed binding and initial common scene/observation/reaction code written, no native execution; transaction layer next. T.01/GT open.


[K01 topology transactions](evidence/T01-K01-native-transactions.md): source implemented on common scene; native validation pending. Continuous phase driver and boundary/escrow next. T.01/GT open.


[K01 continuous phase driver](evidence/T01-K01-native-phase-driver.md): operation adapter, pulse/history escrow, pre-reaction sensor, carrier boundary and phase wear source written; strict persistence next. T.01/GT open.


[K01 checkpoint](evidence/T01-K01-native-persistence.md): schema5 current-model restore and ordered ledger witnesses implemented; native execution pending. Independent evaluator/fresh-process corruption harness next. T.01/GT open.


[K01 technical preflight](experiments/T01-K01-native/preflight-protocol.md): one historical trajectory and corruption/restore harness activated before full evaluator and reserved native batches. T.01/GT open.


[First native preflight review](evidence/T01-K01-native-preflight-review.md): historical physical comparator pass; restore failed, [R01](experiments/T01-K01-native/preflight-r01.md) scoped correction activated. Full native acceptance remains open.


[R01 technical preflight review](evidence/T01-K01-native-preflight-r01-review.md): exact historical native trace and all restores/corruptions pass. [Full harness contract](experiments/T01-K01-native/full-harness-contract.md) next evaluator/streaming implementation and archive sizing before full native batches. T.01/GT open.


[Full physics comparator](evidence/T01-K01-native-full-evaluator-implementation.md): offline C2/C3 source implemented, not executed; streaming harness and C4/C5/cross-variant checks plus archive sizing next. T.01/GT open.


[Streaming harness](evidence/T01-K01-native-full-streaming-implementation.md): full runner/C4 replay verifier and deterministic archive packer written, [historical sizing](experiments/T01-K01-native/full-harness-sizing.md) activated before reserved dynamics. T.01/GT open.


[Initial sizing infrastructure negative](evidence/T01-K01-native-full-sizing-initial-review.md): guard base absent in shallow checkout; [R01](experiments/T01-K01-native/full-harness-sizing-r01.md) explicit base fetch activated, no native observations.


[Historical sizing R01](evidence/T01-K01-native-full-sizing-r01-review.md): complete legacy harness and compression pass; stored indexed archive verification activated before full dispatch.


[Stored historical sizing verified](evidence/T01-K01-native-sizing-archive-review.md): exact compressed evidence and unchanged comparator. [Full dispatch](experiments/T01-K01-native/full-dispatch.md): 32 frozen rows, three runners, cross-variant comparator and post-run durable verification pending. T.01/GT open.


[Full native runner review](evidence/T01-K01-native-full-batch-review.md): all three variant C2/C3/C4/replay verdicts pass. Durable archives and mapped actual joint comparison remain before K01 and T.01 closure.


[Full archive transfer](evidence/T01-K01-native-full-archive-transfer.md): 259 chunks stored; [offline verification](experiments/T01-K01-native/full-stored-verification.md) activated. Joint audit remains pending.


[K01 stored R02 review](evidence/T01-K01-native-full-stored-R02-review.md): exact archive/replay and 20/20 cross-variant comparisons accepted. Restricted K01 transfer complete; joint T.01 audit pending, GT open.


[T.01 joint audit](audits/T01.md): restricted consolidation accepted, T.02 full contract preregistration unblocked. GT remains open; unsupported combinations and product gaps explicitly retained.


[T.02 full contract screen](evidence/T02-full-contract-screen.md) and [B01 protocol](experiments/T02-B01/protocol.md): 14 frozen rows, explicit capability adapter, reserved line morphology and reserve contrast; independent C1 reference before implementation. T.02/GT open.


[B01 independent reference](experiments/T02-B01/reference.py): guarded scalar feasibility and exact replay activated; C1 review before adapter. T.02/GT open.


[B01 reference review](evidence/T02-B01-reference-review.md): scalar 14/14, exact replay; stored reference verification activated before constructor. No native result.


[B01 stored reference review](evidence/T02-B01-reference-stored-review.md): C1 accepted. [Description adapter source](experiments/T02-B01/constructor.py) written; C2 preflight next, no native result.


[B01 C2 preflight](experiments/T02-B01/preflight-protocol.md): 14 mappings/23 negatives, actual native initial readback and replay activated; no dynamic treatment.


[B01 C2 review](evidence/T02-B01-preflight-review.md): accepted. [Dynamic runner source](evidence/T02-B01-dynamic-runner-source.md) written; independent evaluator and historical sizing next.


[B01 dynamic evaluator](evidence/T02-B01-dynamic-evaluator-source.md) and [historical sizing](experiments/T02-B01/historical-sizing.md): source/preregistration complete; historical direct/adapter test next.


[B01 historical sizing workflow](.github/workflows/t02-b01-historical-sizing.yml): active; review evidence and cost before reserved dynamics.


[B01 historical sizing review](evidence/T02-B01-historical-sizing-review.md): historical runner passes; stored verification pending. Original two dt batch caps retained.


[B01 historical stored review](evidence/T02-B01-historical-stored-review.md): accepted. [Full matrix](.github/workflows/t02-b01-full.yml) activated; both dt results, evidence and refinement pending.


[B01 full runner review](evidence/T02-B01-full-runner-review.md): 14/14 native, archive transfer pending before stored readback and T.02 audit.


[B01 full stored verification](experiments/T02-B01/full-stored-verification.md): all 118 chunks copied and lengths verified; offline SHA/member/physics/refinement readback activated before B01/T.02 audit.

[B01 full stored review](evidence/T02-B01-full-stored-review.md): C1–C5 accepted. [T.02 scope audit](audits/T02-scope.md): active-body diversity gap remains; static discriminating screen before T.02 disposition; no native dispatch. T.03 waits, GT open.

[Active diversity screen](evidence/T02-active-diversity-screen.md): select matched-geometry B relay-path functional contrast with unchanged A, reuse V01a interpreter; isolated C01 preregistration and scalar feasibility first. Mobile core geometry remains unvalidated; T.02/GT open.

[C01 protocol](experiments/T02-C01/protocol.md): 16 matched rows, fixed/ungrown and wear/no-wear controls, exact independent relay/stock/closure predictions, original physical tolerances and bounded free resources. C1 scalar implementation next; no native work before C1. T.02/GT open.

[C01 reference source](experiments/T02-C01/reference.py) and [scalar workflow](.github/workflows/t02-c01-reference.yml): binary path recurrence, A D09 and frozen geometry checks, exact replay activated. Review before native changes.

[C01 scalar review](evidence/T02-C01-reference-review.md): 16/16 and exact replay, frozen predictions confirmed; stored verification activated before C1 acceptance and native contract changes.

[C01 stored reference review and isolated contract source](evidence/T02-C01-reference-stored-review.md): C1 accepted, B direct/relay admission implemented; C2 initial mapping/preflight next. No native result.

[C01 C2 preflight](experiments/T02-C01/preflight-protocol.md): frozen initial readback, direct historical pairs, 29 invalids and exact replay activated; no dynamic steps. Review pending.

[C01 C2 initial negative/R01](evidence/T02-C01-preflight-initial-negative.md): preserve failure; correct legacy material order without changing geometry or manifest; zero-step repeat activated.

[C01 C2 R01 acceptance and dynamic harness](evidence/T02-C01-preflight-review.md): 16/16, 8 historical pairs, 29 invalids, exact replay. Dynamic runner source written, independent evaluator next; no dynamic execution.

[C01 independent evaluator source](evidence/T02-C01-dynamic-evaluator-source.md): exact C01 path ledger and original physical checks, historical direct comparison, persistence and refinement; historical sizing next, no native execution.

[C01 historical sizing](experiments/T02-C01/historical-sizing.md): one historical direct row only, independent physical/replay and archived comparison, guarded free workflow activated; review pending before treatment.

[C01 sizing initial negative/R01](evidence/T02-C01-historical-sizing-initial-negative.md): source guard rejected newly added protocol, no native steps; corrected guard base and repeat activated.

[C01 historical sizing R01 review](evidence/T02-C01-historical-sizing-review.md): direct row0 runner passes, seven chunks stored and offline verification activated; no reserved dispatch.

[C01 historical stored review / full activation](evidence/T02-C01-historical-stored-review.md): historical evidence accepted; two independent full dt jobs activated, original criteria; results pending.

[C01 full stored verifier preparation](evidence/T02-C01-full-stored-verifier-preparation.md): offline source prepared during independent frozen jobs; full runner review remains next.

[C01 full initial negative/R01](evidence/T02-C01-full-initial-negative.md): both pair projection assertions at first reaction; diagnose empty subtree artifact, prospective minimal correction and bounded repeat. No acceptance.

[C01 full R01 runner review](evidence/T02-C01-full-runner-review.md): both pass, all eight refinement pairs, coarse archive stored, fine transfer pending before final readback.

[C01 full stored verification](experiments/T02-C01/full-stored-verification.md): fine80 transferred, 124 total; clean checkout offline verification activated before T.02 scope audit.


[C01 full stored review](evidence/T02-C01-full-stored-review.md): C1–C5 accepted restrictedly, 124 chunks/112 members, both exact verdicts and all eight refinement pairs. Final T.02 scope audit next; T.03 waits, GT open.


[T.02 final audit](audits/T02-final.md): accepted restricted experimental construction profiles A01 (initial-only), B01 (structural dynamic), C01 (functional dynamic); no single public generator or arbitrary mobile-core support. T.03 library screen unblocked; T.04 waits, GT open. Preserve profile envelopes, controls and evidence; no untested combination claim.


[T.03 library screen](evidence/T03-library-screen.md): select minimal literal catalog with explicit isolated B01/C01 profiles and exact validated admission, not merged runtime. A01 and historical controls remain reference-only; T03-A01 preregistration next, T.04 waits, GT open.


[T03-A01 protocol](experiments/T03-A01/protocol.md): catalog identity, profile admission, native regression/restart; C1 implementation next, GT open.


[T03-A01 C1 extraction](experiments/T03-A01/extract.py), [independent verifier](experiments/T03-A01/verify_catalog.py) and [workflow](.github/workflows/t03-a01-catalog.yml) activated. Runner review and stored verification before C2.


[C1 runner review](evidence/T03-A01-C1-runner-review.md): 30 rows/28 entries exact replay and independent verifier pass, eight chunks transferred, clean stored check activated before C1 acceptance.


[C1 stored acceptance](evidence/T03-A01-C1-stored-review.md): both archives exact and original verdict reproduced; C1 accepted, C2 implementation ready. GT open.


[C2 entrypoint source](evidence/T03-A01-C2-entrypoint-source.md): strict catalog admission and isolated step-zero workers implemented; independent evaluator and guarded workflow next. No native run.


[C2 evaluator source](evidence/T03-A01-C2-evaluator-source.md): independent physical readback, 23 negatives, three initialization modes and archived comparison; guarded workflow activated. C2 runner review next.


[C2 runner review](evidence/T03-A01-C2-runner-review.md): native zero-step validation passed, all 23 controls, exact baseline/replay and 30 archived comparisons; four archives transferred, clean readback activated.


[C2 stored acceptance](evidence/T03-A01-C2-stored-review.md): four archives exact, full original verdict reproduced offline. C2 accepted, C3 implementation ready; T04 waits.


[C3 entrypoint source](evidence/T03-A01-C3-entrypoint-source.md): original four cases statically confirmed, 4080 steps/pass, 1140 suffix steps; native run/restore entrypoint and direct baseline source, evaluator and workflows next.


[C3 evaluator source](evidence/T03-A01-C3-evaluator-source.md): exact full trajectory and suffix comparisons, 22 checkpoint negatives, two sequential profile jobs and lossless archive with explicit exact aliases; workflow activated.


C3 activation diagnostic: first workflow not recorded, one normal retry with complete frozen source guard; no change to acceptance or resource caps.


C3 activation fallback: explicit single B01 job, then separate C01 after review; unchanged scientific and aggregate resource criteria. Both prior matrix activations unrecorded.


[C3 activation diagnosis](evidence/T03-A01-C3-activation-diagnostic.md): explicit B01 run registered; review before C01, no duplicate dispatch; underlying trigger issue not attributed conclusively.


[C3 B01 runner review](evidence/T03-A01-C3-B01-runner-review.md): B01 positive, 1920 steps/pass, 450 suffix, 11 negatives; archive transferred, C01 activation sequentially. Joint C3 acceptance pending.


[C3 C01 runner review](evidence/T03-A01-C3-C01-runner-review.md): both profiles positive, 4080 steps/pass and 1140 suffix, 22 negatives; both archives transferred and clean readback activated before C3/C4 acceptance.


[C3/C4 stored acceptance](evidence/T03-A01-C3-C4-stored-review.md): both archives and complete verdicts exact, all job and mode caps met; restricted T03 scope audit next, T04 waits.


[T.03 final audit](audits/T03-final.md): restricted exact executable scene library accepted, C1–C4 complete. T.04 candidate screen next: independent body/scene boundary, bounded live command/observation and causal persistent candidate; compare prior assets and alternatives before new implementation. GT open, no product acceptance.


[T04 candidate screen](evidence/T04-candidate-screen.md): separate body/scene/instance identity and explicit command from construction, preserve native baseline; staged T04-A01 protocol next. No final anatomy or integration.


[T04-A01 preregistration](experiments/T04-A01/protocol.md): four frozen B01 cases, exact body/scene separation, explicit initial command and neutral construction, no-command physical prefix, staged gates and resource caps. C1 implementation next; arbitrary placement and fresh successor restart remain follow-on gaps.


[C1 contract source](evidence/T04-A01-C1-contract-source.md): immutable template, explicit identity and scene composition, legacy projection; independent evaluator and guarded preflight next.


[C1 evaluator source](evidence/T04-A01-C1-evaluator-source.md): isolated worker, exact original mappings, mapped identity and alias controls, twenty negatives, replay and lossless archive; preflight activated.


[C1 runner review](evidence/T04-A01-C1-runner-review.md): exact mappings/replay and 20 negatives passed; seven chunks stored, clean readback activated before C2.


[C1 stored acceptance](evidence/T04-A01-C1-stored-review.md): exact archive, original/mapped records and negative controls verified. C1 accepted; C2 neutral construction and explicit admission source next.


[C2 successor source](evidence/T04-A01-C2-source.md): minimal isolated neutral initialization and explicit admission; unchanged native dynamics, independent evaluator and guarded preflight next.


[C2 evaluator source](evidence/T04-A01-C2-evaluator-source.md): isolated runtime, direct baseline/pre-debit scene and independent exact comparisons, guarded workflow; runner review next.


[C2 initial negative/R01](evidence/T04-A01-C2-initial-negative.md): exact paid record comparison failed; minimal historical numeric representation correction and diagnostic, repeat activated under original criteria.


[C2 R01 runner review](evidence/T04-A01-C2-runner-review.md): exact paid and neutral comparisons, all controls and replay passed, eleven archive chunks transferred; clean readback before C3.


[C2 stored acceptance](evidence/T04-A01-C2-stored-review.md): exact archive and original verdict verified; C3 source next, original protocol and scope retained.


[C3 trajectory source](evidence/T04-A01-C3-source.md): bounded external caller, lossless native and public streams, historical control and command-free variants; independent evaluator and staged workflow next.


[C3 no-command evaluator source](evidence/T04-A01-C3-no-command-evaluator-source.md): independent scalar accounting and physiology checks; paid historical comparison and orchestration next, no run.

## D006 — Prioridades y agrupación operativa aprobadas (2026-12-08)
[Decisión D006](decisions/D006.md): cerrar T04-A01 C3/C4 sin extensión innecesaria; siguiente candidato persistente y funcionamiento no guionado, diversidad activa real, desarrollo/mantenimiento/deterioro/viabilidad integral, interfaces y producto con prueba PC y GT. Prioridades de inversión, preparar independientes según D005. Agrupar unidades compatibles, automatizar controles y conservación de evidencia; no reducir rigor, criterios, límites ni alcance D003. T04-A01 permanece abierto, C3 siguiente.

[C3 grouped evaluator and activation](evidence/T04-A01-C3-evaluator-source.md): complete frozen matrix/orchestration, historical physical verdict, independent no-command accounting, lossless aliases and guarded coarse job. Review and consolidate before fine. D006 operational grouping, no criteria change.

[C3 coarse runner review](evidence/T04-A01-C3-coarse-runner-review.md): 4320 steps, all coarse criteria passed; lossless archive and clean readback activated before fine.

[C3 coarse stored acceptance](evidence/T04-A01-C3-coarse-stored-review.md): exact evidence and verdict confirmed; fine activation under frozen protocol and unchanged evaluator.

[C3 fine runner review](evidence/T04-A01-C3-fine-runner-review.md): 8640 steps, all fine criteria passed; 19 lossless chunks transferred and clean readback activated before C3 acceptance and C4 audit.

[T04-A01 audit](audits/T04-A01.md): C1–C4 accepted restrictedly, fine archive verified. [Persistence contract](experiments/T04-A01/persistence-v1.md) frozen, [T04-A02 protocol](experiments/T04-A02/protocol.md) fresh early-cut restore prerequisite for persistent candidate; grouped implementation/evaluator/dispatch next. T04/GT open; unscripted extended viability and diverse active body still required.

[T04-A02 persistence source](evidence/T04-A02-persistence-source.md): versioned early-cut loader and isolated capture/restore/negative worker, exact readback and actual native advance count; evaluator and dispatch pending, no accepted restoration.

[T04-A02 evaluator/activation](evidence/T04-A02-evaluator-source.md): grouped full matrix, exact fresh suffix, original physical evaluators, negative controls and lossless aliases; coarse activated, fine depends on stored acceptance.

[T04-A02 coarse runner review](evidence/T04-A02-coarse-runner-review.md): six exact fresh restores, 24 invalid states rejected, zero mechanical replay in loader; evidence transferred and clean readback activated before fine.

[A02 coarse stored acceptance](evidence/T04-A02-coarse-stored-review.md): exact evidence and six-restore/24-negative verdict confirmed; fine activation on frozen sources.

## D007 — Replanteo estratégico aprobado (2026-12-09)
[Decisión](decisions/D007.md) y [plan operativo vigente B0–B5](REFERENCE_ROADMAP.md). Este documento conserva historial T01–T07 y gates; no se eliminan requisitos ni se declara GT. [B0 cribado](evidence/B0-component-screen.md), [B1.0 preregistro](experiments/B1.0/protocol.md), primera entrega funcional sobre núcleo rígido genérico sin cronograma. A02 fine passed; archived readback runs independently.

[A02 final acceptance](audits/T04-A02.md) and [reference implementation](reference/README.md): historical persistence closed restrictedly, B1.0 coarse grouped experiment activated. Follow REFERENCE_ROADMAP.md.

[B1.0 coarse runner review](evidence/B1.0-coarse-runner-review.md): 13200 steps, four cases, replay/restore and ten negatives passed. Archive transferred; clean readback before fine. [Rust screen](evidence/D007-rust-screen.md) deferred migration, D007 remains operative.

[B1.0 coarse stored acceptance](evidence/B1.0-coarse-stored-review.md): exact archive and full frozen verdict verified, fine activated under original criteria.

[B1.0 fine runner review](evidence/B1.0-fine-runner-review.md): both resolutions pass, full fine archive transferred; final readback pending.

[B1.0 accepted](audits/B1.0.md) and [B1.1 preregistration](experiments/B1.1/protocol.md): local paid contact actuation, external perturbation, original fixed baseline preserved. B1/GT open.

[B1.1 implementation](evidence/B1.1-implementation.md): successor source, explicit command and perturbation, neutral regression and independent evaluator; coarse run activated, no result yet.

[B1.1 coarse review](evidence/B1.1-coarse-runner-review.md): 24000 steps, all physical and exact regression controls passed; archive transferred, clean readback before fine.

[B1.1 coarse stored acceptance](evidence/B1.1-coarse-stored-review.md): exact archive and frozen verdict verified; fine activated.

[B1.1 fine runner review](evidence/B1.1-fine-runner-review.md): both native resolutions passed; fine archive stored and exact cross-resolution verification pending.

[B1.2 and B1 restricted exit](audits/B1.md): final stored/refinement verified; D007 B2 active diversity next. T04/GT open.

[B2 restricted exit](audits/B2.md): active declarative diversity and persistence verified; D007 B3 life cycle next. T04/GT open.

[B3 restricted exit](audits/B3.md): actual development, recovery and declared metabolic trap verified; D007 B4 shared scene next. T04/GT open.

[B4 restricted exit](audits/B4.md): shared scene accepted within 1–2-body domain; B5 product, scale and GT open.
