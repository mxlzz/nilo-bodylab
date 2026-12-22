# Bitácora

## INIT-001 — 2026-11-25
Usuario aprobó reformulación de corporalidad como fundamento de existencia y bifurcación P/X (D001). Se revisaron cuatro archivos iniciales, coordinación y auditoría externa Nilo; se conserva historial con base b45bb3c0c46b8a16852314feeb5050d9d8af8fb1. Se incorpora inventario preliminar y verificación documental selectiva (RESEARCH.md), plan, metodología, reglas y estado. No se seleccionó tecnología ni ejecutó experimento. E0.01 pendiente; antecedentes no cerrados. Publicación se comprueba por commit y lectura posterior, no auditoría independiente.

## E0.01 — 2026-11-25
Matriz R1–R7 y protocolo de búsqueda en evidence/E0.01.md. Recuperados coordinación, D001 y resultados de auditoría central; sin repetir ensayos. Aceptación documental propia 7/7, sin revisión independiente; no búsqueda nueva, selección técnica ni experimentos. Límites de búsqueda operativos fijados antes del cribado. G0 abierto; próxima E0.02. Base e26c9fdac237698205f0759de2faf10e9dad2071.

## E0.02 — 2026-11-25
Revisión dirigida de literatura: 12 consultas preregistradas y complementarias, fuentes y exclusiones en evidence/E0.02.md; actualiza RESEARCH. DEB como referencia, A0 conservativo vs A1 mínimo como contraste a resolver; NicheMapR para E2. Ronda de citas parcial y fallos de acceso declarados, no revisión sistemática. Aceptación documental propia suficiente para E0.03; no experimentos, coste pago ni selección de tecnología. Base a0eb513e3479b12f5026c07e5488d074dc144030.

## E0.03 — 2026-11-25
Cribado técnico de DEBtool, NicheMapR, PyDEB, COPASI, SciPy y balances mínimos; SHA/licencias raíz, dependencias, lectura estática, riesgos de clipping y comportamiento, disponibilidad y costes cualitativos registrados en evidence/E0.03.md. Sin ejecución, instalación, coste pago ni integración. Familias de gates posteriores diferidas, no excluidas. Aceptación documental propia; G0 abierto, próxima E0.04. Base 20804d36f4685a1771c12b237c01b2c62f5ac17d.

## E0.04 — 2026-11-25
Scoped minimum balance comparison selected; no integration or execution. Evidencia: evidence/E0.04.md. Próxima E0.05. Base b93cf62539766dd0d775acc485c24752fc28e1fd.

## E0.05 — 2026-11-25
Conditional external example reproduction not warranted; analytical reference derived; no execution. Evidencia: evidence/E0.05.md. Próxima E0.06. Base 355b03d81cc3c3502fd508901e9b4d5081593a9f.

## E0.06 — 2026-11-25
Preregistro E1-01 y config congelada; sin implementación ni ejecución. Próxima auditoría G0. Base 7fc390c7f7d473790d50b50d9fd0d94e4978ad19.

## E0.07 / G0 — 2026-11-25
Autoauditoría G0, avanzar a E1-01 con alcance sintético y protocolo congelado. Sin experimento todavía, sin autorización de integración. Base 55b2d9e6eb31d93d114933e88eaa7d23b22c4f55.

## E1-01 implementación — 2026-11-25
Código experimental propio y evaluador analítico congelados antes de ejecución, sin dependencias externas. Próximo ejecutar. Base 8c396a919638e74cf3c04eb9ec84f742a15a7e93.

## E1-01 ejecución — 2026-11-25
70 corridas; 10/10 controles; H1 condicional; primer timeout sin resultado, segunda ejecución sin cambios de modelo exit 0. Salida íntegra gzip y resumen, hashes y limitaciones en evidence/E1-01.md. Próximo G1. Base 5d0a53813ae90b2841121cd0d0f7e52d2d520437.

## G1 — 2026-11-25
Autoauditoría G1 superada con alcance sintético limitado. Conservar A0 y candidato A1 opcional; abrir E2. Sin integración. Base 27e600d6dce2ec952337c46ca1055c00902f7abf.

## E2.01 — 2026-11-25
Criba dirigida térmica/hídrica, NicheMapR fuente fijada; secuencia E2 acotada y omisiones explícitas. Próxima E2-T01 preregistro. Base 828854a774cbfa6dcdc982c5d9b4714e943e620b.

## E2-T01 preregistro — 2026-11-25
Contraste capacidad térmica vs equilibrio, calor de E1, controles y tolerancias congelados. No ejecución. Base fee060f46210bf06432d47b3d032b96fc0da5a2c.

## E2-T01 implementación — 2026-11-25
Código congelado, referencia analítica separada, E1 reutilizado sin modificar. Sin ejecución. Base 1844f9f858989cddfd3301cc527f6b6a24eaa736.

## E2-T01 enmienda previa 01 — 2026-11-25
Control activity: deducción algebraica detecta que el tramo de reposo original seguiría calentando; mantenimiento 0.05 en tramo 2. Enmienda explícita, sin ejecución ni cambio de criterios/código. Base 53692d26df805e004842e86a94febef98ff54a9e.

## E2-T01 ejecución — 2026-11-25
80 corridas, 13 controles/3 condiciones H1 superados; resultado condicional. Salida exacta gzip, resumen, fuente/config verificados, limitaciones en evidence/E2-T01.md. Base 5f9d0a4113e09d120e3be10b5d0043d459eecb98. Próxima revisión; G2 abierto.

## E2-T01 revisión — 2026-11-25
Resultado verificado y aceptado para nodo térmico sintético; T0 control de equilibrio válido, T1 candidato, sin retroacción fisiológica. Próxima E2.03. Base 5220177c7692db21a4f06dea5f31689429e7c6ef.

## E2.03 / E2-W01 preregistro — 2026-11-25
Criba hídrica, contraste de fase acotado; protocolo y configuración congelados sin código/ejecución. Base 4a92fc9497b2cb4d8a7ce3ab4624471f439b97a5.

## E2-W01 implementación — 2026-11-25
Código y referencia analítica congelados antes de ejecución. E1 reutilizado sin modificación. Base 1b3b1e79a638b2eaa16783fbf45924bb40a2399a.

## E2-W01 corrección previa — 2026-11-25
Inspección previa detectó denominador de residual combustible incluía soporte seco. Se corrige a max(1,combustible inicial), como exige protocolo. Sin corrida ni cambio de criterio. Base 2cdabacd85126296a828e643f3ed474f48041e6f.

## E2-W01 ejecución — 2026-11-25
70 corridas, 14/14 controles; evidencia, salida exacta comprimida y resumen. Próxima revisión; G2 abierto. Base d80b968337206e21adb57193ba19c14ff1249e87.

## E2-W01 revisión — 2026-11-25
Salida y evidencia verificadas; aceptación condicional a balance de fase, no regulación ni sed. Próximo E2.04, G2 abierto. Base f2ee1d1337a2073dbf59cd47905a9e34e8b29cd7.

## E2.04 / E2-F01 preregistro — 2026-11-25
Criba de mecanismos y preregistro electrotérmico. No motor elegido, daño/reparación diferidos por ausencia de mecanismo material, sin ejecución. Base 383af87944f56e991051fab148f407c703a51553.

## E2-F01 implementación — 2026-11-25
Fuente y referencia analítica/RK4 congeladas antes de ejecutar. Base eca658736ca2fbb3618d28a2169927edc2ca8719.

## E2-F01 ejecución — 2026-11-25
60 corridas, nueve controles, H1 condicional; salida íntegra y evidencia. DNS de descarga falló, hashes verificados por copia local. G2 abierto. Base 316b0ccb3799b20068ab9fcc81af93ca936f2af4.

## E2-F01 revisión — 2026-11-25
Readback verificado, límite electrotérmico aceptado condicionalmente, sin contador adicional de fatiga. Potencia potencial distinta de efectiva; daño/reparación diferidos. Próximo E2.05; G2 abierto. Base 7fce0a142d8711c59da7c307f8ffe11aedd1511e.

## E2-C01 preregistro — 2026-11-25
Contraste factorial de mecanismos existentes, referencia analítica/RK4, escenarios y criterios congelados. Sin ejecución. Base cb2466e1aed30cd57d080c287e0a9e929c3d96cc.

## E2-C01 implementación — 2026-11-25
Fuente y referencia congeladas antes de ejecución. Base 7c7ddc2194ebac465f4481a32ed9e242a6b70306.

## E2-C01 ejecución — 2026-11-25
80 corridas, 9/9 criterios, interacción factorial 6.052 J; no mejora de eficiencia, consumo mayor. Salida íntegra xz, hashes y límites. E2.05 concluida como contraste; próxima auditoría G2, aún abierto. Base fc0349667f672cf31aed8e63601ac99c9d637217.

## G2 — 2026-11-25
Autoauditoría de E2, 45/45 controles de cuatro contrastes sintéticos según resúmenes verificados, interacción condicional sin ganancia de eficiencia. G2 superado con alcance limitado; E3.01 cribado físico abierto. No se declara fisiología completa. Cabecera ROADMAP actualizada para referir STATE; sin cambio de plan. Base add5cc55cd4ee057402d120e9a569d12b66cbe3f.

## E3.01 — 2026-11-25
Cribado de cuatro motores y referencia analítica, secuencia E3 y requisitos de G3. MuJoCo candidato provisional; ningún motor instalado ni ejecutado, red local sin resolución DNS. Próximo E3.02 preregistro de banco mecánico, no integración. Base 5ed5ae05ab0cd5414273fa65554847e565417aac.

## E3-M01 preregistro — 2026-11-25
Banco mecánico restringido, frontera, controles, referencia y criterios congelados antes de implementación. Sin elección de motor ni ejecución. Base 75a04704ea6db816e6a4e67d04966166c1389201.

## E3-M01 implementación — 2026-11-25
Fuente y referencia por segmentos congeladas antes de ejecución; sin dependencias externas. Base b4118eee186d81eb4d6d265e1ca69e4e1370da6b.

## E3-M01 ejecución — 2026-11-25
40 corridas, 9/9 criterios, salida íntegra gzip y evidencia con hashes. Fallo DNS, copia local exacta verificada; exit 0. Próxima revisión, G3 abierto. Base 5ce19e1ffb21eb5ebe20095baefac9722b2c0b17.

## E3-M01 revisión / E3.03 preflight — 2026-11-25
Referencia revisada y readback verificado. Canal local de descarga falló; se documentan wheel oficial, runner gratuito y preflight sin ejecución de motor. Base fc8b440153198259001e04bb66eea87bcafe94c3.

## E3.03 — workflow de acceso — 2026-11-25
Preflight sin instalar/importar motor, runner estándar público, timeout 3 min, sin secretos ni acciones de terceros. Resultado pendiente. Base c4579b41f7cfc1e78b7856aa541a314fbbb78a1f.

## E3.03 acceso — 2026-11-25
Run 45647156945 success, hash wheel y metadata verificados en job 139321109993. Runner Python 3.12.3; usar wheel compatible, sin instalación aún. Próximo preregistro de contraste; G3 abierto. Base 76933a133e9767f20f79c5fa176f19a91e1820a8.

## E3-M02 preregistro — 2026-11-25
Contraste de MuJoCo headless contra referencia M01 en dominio compartido, contacto blando diferenciado, hashes de wheels y criterios congelados. Sin instalación ni ejecución. Base 06db4d59e1c84c0b5d8db3949f46b6afddcbe087.

## E3-M02 implementación — 2026-11-25
Fuente propia congelada, separación de contacto blando y referencia rígida; no ejecución. Base 3505df0f8057c65b0b09a8362a239011b1f5c2dd.

## E3-M02 disparo CI — 2026-11-25
Workflow de contraste acotado, runner público estándar, dependencias hash-pinned, inspección previa y venv offline. Pendiente confirmar ejecución. Base 464a66ed177b91bcadf718af0291bdb6c17401f7.

## E3-M02 resultado negativo — 2026-11-25
Run 45647841518, exit 1 por C2: residual energía contacto supera umbrales. 24 corridas, 6/7 criterios, datos íntegros y hashes preservados. No motor aceptado; próxima revisión. Base e9cdc727fbd2fdfd410aebace9aa392f0cc5864d.

## E3-M02 revisión / E3-M03 preregistro — 2026-11-25
Readback íntegro del negativo; hipótesis defecto de trabajo Euler derivada, refinamiento x8 preregistrado con mismos criterios y D1 diagnóstico. No relajar C2 ni corregir residual; no ejecución. Base 480d90d73f7b3d4cbf875f594e65a10878ff608a.

## E3-M03 implementación — 2026-11-25
Código M02 reutilizado, solo diagnóstico Euler y D1; ningún cambio de dinámica/ledger ni ejecución. Base aa4a365d0c017afd76342270e564e758707db70a.

## E3-M03 disparo CI — 2026-11-25
Workflow acotado equivalente M02, nueva resolución y diagnóstico; hashes y límites conservados. Base 2cfd078434811c40d9c21a816162e8057250054c.

## E3-M03 — ejecución (2026-11-25)

Run 45648237706; 24 corridas, 266000 pasos; 8/8, error fino 0.0313349711 J sin alterar criterios. M02 negativo preservado. Evidencia en evidence/E3-M03.md. Próximo: revisión.

## E3-M03 — revisión y E3.03 (2026-11-25)

Readback íntegro verificado contra log. Primer intento de escritura falló GraphQL; HEAD intacto, reintento exitoso. Autoevaluación: E3.03 cerrada solo en dominio restringido, M02 negativo preservado; MuJoCo candidato provisional. Coste x7.8 por refinamiento x8. Próximo E3.04-screen; G3 abierto. Ver evidence/E3-M03-review.md.

## E3.04 — cribado (2026-11-25)

Alternativas de reacción, percepción e intercambio cribadas. Selección provisional de instrumento de tracción de dos masas y puerto de intercambio 1:1; sin elección anatómica ni ejecución. Próximo preregistro. Base 72b9be3840155ffbe3cd6106b40187ad820a8e3c. Ver evidence/E3.04-screen.md.

## E3-S01 — preregistro (2026-11-25)

13 casos dinámicos, 7 contrafactuales sensoriales, referencias y criterios C1–C9 fijados; sin ejecución. Base 05edee1e0e70168438d5f0a3832d542a4907c9bc.

## E3-S01 — implementación (2026-11-25)

Fuente y controlador separado congelados, ledger, referencias y trazas por tick; sin ejecución. Base 5b89d2f3e9213d7570b9f90c0637931a4705eb93.

## E3-S01 — disparo CI (2026-11-25)

Workflow acotado derivado de M03 con timeout 45 s para contraste y hashes de controlador/fuente; dependencias y recursos conservados. Primer intento de escritura falló GraphQL; HEAD intacto y reintento. Base 9b54d96d4160322828bef19274cfa2dd86316b15.

## E3-S01 — ejecución (2026-11-25)

Bloqueo de publicación resuelto por CAS al commit preparado, sin cambios de protocolo/fuente. Run 45654354822 success, 39 corridas, 7 escenas, 9/9, evidencia y raw JSONL preservados. Próxima revisión; G3 abierto. Base b92d8611c776c31835a8edf453bd60ba634ffb02.

## E3-S01 revisión / E3-S02 preregistro (2026-11-25)

S01 aceptado en dominio restringido; contacto ~.08 s omitido por muestreo fino en mando .25 s, no fallo de C4. Cribado y preregistro S02, alternativa integral local nativa; ampliar E3.04 con locomoción sin cable tras revisión. Sin ejecución. Base b64dcbc793d2c9d3b9862a5372fd4f0ade1b29f9.

## E3-S02 implementación (2026-11-25)

Fuente congelada antes de ejecución, sensor nativo, baseline sin sensor, referencia por momento, restauración de acumulador. Base 0d5e7ddee6db83c091c3d386821cff2d139e6a59.

## E3-S02 disparo CI (2026-11-25)

Workflow público acotado, mismas dependencias, timeout 20 s ejecución. Base 3c373ebaf469ee0709615b10323564d426b4ab85.

## E3-S02 ejecución (2026-11-25)

Run 45655669089, 7/7, 14 pares, 10 intervalos omitidos por lectura puntual y ninguno por integral, cero interferencia. Evidencia y JSONL guardados. Base e84abc70e0778044d020381e942087446d9c437d.

## E3-S02 revisión (2026-11-25)

Readback de 15 registros idéntico al log, 7/7 en dominio restringido. Próxima criba locomoción sin cable, G3 abierto. Base 69102179cd0991ea0d00c221300a01d722f47955.

## E3.04 locomoción — cribado (2026-11-25)

Alternativas y fuentes contrastadas, tracción por superficie móvil viscosa elegida como banco mínimo, sin anatomía ni motor definitivo. Sin ejecución ni integración. Próximo preregistro S03. Base 9b5d8504ee4ccfee1a731d7c8ba37234eb6c6ee1.

## E3-S03 preregistro (2026-11-25)

Ley viscosa, balances, reserva/fuga basal, puerto, referencia analítica, controles y criterios C1–C9 fijados; sin ejecución. Base 48fbeaf7eba15d0f18401fc1f832ecc228e81135.

## E3-S03 enmienda geométrica ex ante (2026-11-25)

Control remote cara 3→2.25 m por cálculo analítico, visible en tick de válvula sin contacto; criterio reforzado antes de implementación y ejecución. Base 316404b9a0d620882b076eb9f43046c455429e95.

## E3-S03 enmienda energética ex ante (2026-11-25)

Presupuesto analítico de sostén podía agotar R antes de puerto. Casos dock/remote/barrier/dry R=.45,u=.4, remote cara 2.0, mismos criterios y contraste de acceso. Sin ejecución. Base bb8d77cff666fb1ba24649c5763f4cb68d1b50af.

## E3-S03 implementación (2026-11-25)

Fuente congelada tras revisión estática, controlador separado, ley de superficie viscosa y balances, referencia, replay. Sin ejecución. Base f35ebade713ebfb8b74f48f1ba5a4375fbdb48bc.

## E3-S03 disparo CI (2026-11-25)

Workflow público acotado, mismas dependencias, timeout 60 s ejecución. Base ccf5f076436040a9c3b50760341d0ed22698ba6f.

## E3-S03 ejecución (2026-11-25)

Run 45664613141, 9/9, 24 corridas, llegada y retirada sin cable, intercambio .08 kg solo por puerto local, replay exacto. Datos y revisión pendiente, G3 abierto. Base 9f09abef7f4a1d004865167d4c5aa58fa19890c4.

## E3-S03 revisión / cierre E3.04 (2026-11-25)

Readback de 25 registros idéntico al log; 9/9 en dominio restringido. E3.04 cerrada, no locomoción autónoma ni suelo general, próximo E3.05 cribado. G3 abierto. Base 3ea5e1009a92c9b6233a7248586435cabe2c360e.

## E3.05 cribado (2026-11-26)

Archard, desgaste energético, reparación extrínseca/intrínseca y LAMMPS contrastados documentalmente. Banco mínimo de módulos adheridos/fragmentos retenidos y precursor finito; no HP, sin muerte impuesta. Próximo D01 preregistro. Base 92afa32d4f3c3e83c5269ec2a75bdfd5664a818c.

## E3-D01 preregistro (2026-11-26)

Ley de daño, superficie efectiva, fragmentos, reparación finita, banco y referencia exacta por eventos, 9 casos, C1–C8 fijados. Sin ejecución. Base d9746c904c426cd5988753a4375d1904b9f9b96b.

## E3-D01 implementación (2026-11-26)

Fuente propia sin dependencias externas, ley de fractura local y reparación por lotes, referencia exacta, balances y replay; sin ejecución. Base a0f245efb1bb1d3a338cf33e9f2b19ce6f29574f.

## E3-D01 disparo CI (2026-11-26)

Runner estándar público, biblioteca estándar, timeout 20 s, revisión congelada. Base 5f4417fb2b8ab5b0ead20844321dd66d5706baa8.

## E3-D01 ejecución (2026-11-26)

Run 45810169617, 8/8, 27 corridas y replay exacto; daño material y reparación finita, igual reserva en prueba funcional. Datos y evidencia registrados; próxima revisión. Base 45b425d11c459d71eea0cafcd38195b6aa2285d4.

## E3-D01 revisión / cierre E3.05 (2026-11-26)

Readback de 28 registros idéntico al log, 8/8. Pérdida funcional irreversible solo respecto de operaciones admitidas, no muerte; no-energy recuperable potencialmente con nueva ventana. Próxima auditoría G3, aún abierto. Base ecd74746696a38094d5e87587f7dd07a38cd80ae.

## G3 primera auditoría (2026-11-26)

Verificación de CI, fuentes congeladas y salidas; M02 negativo preservado. Autoauditoría: G3 no superado por ausencia de contraste conjunto situado con reserva compartida, daño y reparación. Ajuste E3.06 dentro del plan; P/X no iniciadas. Ver audits/G3.md. Base 2fca4d48fdf31fd75cea4cdbb4474c1ce2869291.

## E3.06 cribado (2026-11-26)

Revisión de compatibilidad S03/D01/A0 y alternativas previas, partición de energía de interfaz, estimaciones analíticas de contraste de reparación dependiente de recarga. Diferir térmica/hídrica con razón. Próximo preregistro E3-C02. Base 98395db751cb470cca410a214b0ad948916692a1.

## E3-C02 preregistro (2026-11-26)

12 casos, dos dt, reparación dependiente de recarga, reserva común, referencia libre y controladores, criterios C1–C9 congelados. Sin ejecución. Base 3f51404f60eba9fbe695d08a381f3877f6c41373.

## E3-C02 implementación (2026-11-26)

Adaptación S03 y ley D01, ledger común, reparación y acceso local, trazas, referencia libre y replay. Fuente congelada antes de ejecución. Base bf12ae7993186efb4657db9cf2fd9ba9a451b7f1.

## E3-C02 disparo CI (2026-11-26)

Runner público, mismas dependencias verificadas, timeout 90 s proceso y 4 min job. Base 6da1cc8d6fce81c8e7e349b950c1c76626b163fd.

## E3-C02 ejecución (2026-11-26)

Run 45832676159, 9/9, 24 corridas, reparación dependiente de ingreso local y precursor, recuperación funcional sin reset. Salida íntegra y resumen registrados; próxima revisión. Base 2995e725e1cf7af66786fb2c55c6d1b1aa8fd384.

## E3-C02 revisión / cierre E3.06 (2026-11-26)

Readback idéntico de 25 registros, fuentes congeladas verificadas; 9/9, recuperación situada dependiente de materia y energía sin reset. Dry conserva movilidad; no supervivencia demostrada. Próxima reevaluación G3. Base a07ff2a7b1062a8b67e058d9701384cf83ae08be.

## G3 reevaluación (2026-11-26)

G3 superado en dominio restringido: E3.06 cierra brecha de acoplamiento, no vida autónoma ni validación empírica. Fijo C02 como control; P1-screen próximo, X condicional no bloqueante. Autoauditoría y límites en audits/G3-recheck.md. Base 73942bc3aedf3ff149e5b6906da67680d7156d63.

## P1 cribado (2026-11-28)

Antecedentes de crecimiento/remodelación y tracción anisótropa contrastados documentalmente; elegir depósito funcional en plan parcial con precursor finito y señal local, comparación justa con fijo equilibrado/especialistas. No software externo adoptado. Próximo P1-M01 preregistro. Base 925234e833f29c609c9c21139882925e7cbd0fa7.

## P1-M01 preregistro (2026-11-28)

30 casos, 3 dt, depósito por historia de disipación, controles fijos con coste equivalente, utilidad separada de causalidad, referencia analítica, replay y presupuesto. Sin ejecución. Base 477635711cacb0ca30cba294e06ca62cd1a08b06.

## P1-M01 implementación (2026-11-28)

Fuente propia stdlib, integración Euler y referencia exponencial, depósito local, controles y métricas H1/H2 separados, replay anterior al evento. Sin ejecución. Base b6506d8f4c485eb530a8188bb8d3f946fe08fa3b.

## P1-M01 disparo CI (2026-11-28)

Runner público estándar, stdlib CPython3.12, timeout 60 s, hashes de fuente/config/protocolo. Base 1f4075c7c76faa130bc201fe9868a51d4195f94f.

## P1-M01 ejecución (2026-11-28)

Run 46196463674, 90 corridas, C1–C9 superados, H1 apoyada y H2 rechazada bajo distribución preregistrada. Negativo y salida íntegra registrados; próxima revisión. Base ec39a5517d572349327823b5375a416ad421eff1.

## P1-M01 revisión (2026-11-28)

Readback idéntico de 91 registros, blobs congelados verificados. H1 causal aceptada en banco libre; H2 negativa preservada; explicación de concavidad y sensibilidad descriptiva sin cambiar criterios. Priorizar cribado de transferencia situada antes de reversibilidad. Base 60b4d5b9a94581f4a1b3d218523aa28fcd73c477.

## P1 transferencia situada: cribado (2026-11-28)

Compatibilidad C02/M01 derivada por componentes, precursor y energía comunes, durabilidad específica de módulos, escasez aislada y orden de eventos. Factibilidad estimada con C02 previo, no nueva simulación. Próximo preregistro P1-C01. Base d2e2d34e2fd65f6f672eab572896ed4a2ce6a93d.

## P1-C01 preregistro (2026-11-28)

26 casos, 52 corridas y 26 replay, escasez material/energética aisladas, órdenes experimentales, controles fijos/programados, desgaste y reserva, referencias y límites CPU. Sin ejecución. Base 5420de02098d4280f5943aeb9b68634ee1150ccb.

## P1-C01 enmienda ex ante (2026-11-30)

Referencia libre: historia 1→.75s por velocidad analítica .01044>.01 m/s al depósito; .75s predice .00569. No se ejecutó P1-C01 ni se modificó criterio. Base 8dda1d7096e68637b015c4da2df8e84ba0f73db0.

## P1-C01 implementación (2026-11-30)

Adaptación C02 conservando motor y contactos, tensor diagonal por componentes, desgaste de nuevos depósitos, competencia de stocks, trazas de orden, referencia analítica, replay y evaluador agregado. Sin ejecución. Base ac49efccf4011a93a03cb9db6b6f9369a2940634.

## P1-C01 disparo CI (2026-11-30)

Tres bloques preasignados, max-parallel 1, timeout 90s por proceso, hashes fuentes y ruedas, sin artefactos. Base d38549d04392c71ee2bf7ee7528fd6d8dcab3597.

## P1-C01 bloque 1 (2026-11-30)

Run 46417129429/job 141842561828, 16 corridas, 8 replay, 43.109 s. Salida íntegra del log registrada; sin dictamen agregado. Base 6597322304463e9e7027aaff24fbe078624aac18.

## P1-C01 bloque 2 (2026-11-30)

Run 46417129429/job 141842562362, 16 corridas, 8 replay, 72.010 s. Salida íntegra registrada; sin dictamen agregado. Base 824e55c5877897ac495a2fb2f3ab5edf6ddb2493.

## P1-C01 bloque 3 (2026-11-30)

Run 46417129429/job 141842562381, 20 corridas, 10 replay, 57.073 s. Salida íntegra registrada. Evaluador congelado disparado tras verificación de hashes. Base b89731df3f957c99c5d48a4d8cf4f77651080f93.

## P1-C01 ejecución y revisión (2026-11-30)

52 corridas, 26 replay exactos, 172.192s, evaluación congelada 9/9, hashes recalculados y readback íntegro. Competencia causal verificada; resultados negativos de escasez y utilidad preservados. Base 1a564a8725da02fc89cabe4a739b915b1b3235a4.

## G-P1 (2026-11-30)

Superado restringidamente. Plasticidad material candidata, no superioridad general; fijo control permanente. P2-screen próximo; no integración. Autoauditoría en audits/G-P1.md.

## P2 cribado (2026-11-30)

Antecedentes documentales DEB, fiabilidad, autopoiesis y viabilidad, alternativas HJ/Viabilitree inspeccionadas sin ejecución. Selección de dependencia mínima intercambio/desgaste/reparación, análisis externo de irreversibilidad. Próximo P2-V01 preregistro. Base b0ac9bf46f59b7751680244e897d46be04380e10.

## P2-V01 preregistro (2026-11-30)

16 condiciones × tres subdivisiones, flujos por paquetes, trabajo externo, conductos reparables, reversibilidad/invariancia, bypass y reservado. Sin código ni ejecución. Base 1253cd9e19c1f4dbdd91a62995b6fce4aba14371.

## P2-V01 aclaración previa (2026-11-30)

No-wear/decoupled R0=0 como config congelado, no .25; corregida ambigüedad de frase, sin cambios de condiciones/criterios. Base a65c44e27d5c5f7f6f9b16678ce1065851d90ae1.

## P2-V01 implementación (2026-11-30)

Flujos por eventos y trabajo externo, fractura por dosis, reparación, replay, referencia analítica y evaluación independiente de transiciones. Sin etiqueta de muerte ni ejecución previa. Base f11a95ca756b81c817a8a7faffe538663230a07e.

## P2-V01 disparo CI (2026-11-30)

Runner público stdlib, timeout 30s, hashes de fuente/config/protocolo. Base 041d6147f1216f752616e48805f2b8eb8adce90b.

## P2-V01 ejecución (2026-11-30)

Run 46419994957, 48 corridas/16 replay, 9/9. Pérdida de intercambio por desgaste y recuperación dependiente de R/P, negativos y bypass preservados. Próxima revisión. Base 3de38ed724eae212830a5d037b13001b0a893268.

## P2-V01 revisión y P2 transferencia situada (2026-11-30)

Readback íntegro, fuente por blob, 9/9; irreversibilidad relativa a operaciones, no muerte global. Cribado de acople con C02 y contacto real, estimaciones de margen ex ante, conservar reservado V01. Próximo preregistro P2-C01. Base 5521d7d089e1a272d510f4a9f9b6153bf06a7298.

## P2-C01 preregistro (2026-11-30)

10 casos, 20 corridas/10 replay; puerto degradable, contacto real, recuperación con holgura y controles, fuente de trabajo explícita. Sin ejecución. Base d0414a7bba85af36984c97a42d32250fd2402bc4.

## P2-C01 implementación (2026-11-30)

Adaptación C02/V01, puerto sujeto a desgaste, reparación y trabajo externo explícito, contacto real y evaluador algebraico separado. Sin ejecución. Base 4df60ec567b32047c34eeaeb95852ebd9c19777e.

## P2-C01 disparo CI (2026-11-30)

Dos bloques preasignados max-parallel 1, 90s límite por bloque, ruedas y fuentes con hashes. Base 30fe088d5e5e649515dc98143f84734e174a6b0b.

- 2026-11-30 — P2-C01: run 46421513727, both blocks successful, 20 trajectories, 537500 main steps, 68.800758301 s combined, 62.84375 MiB peak. Raw and manifests committed; frozen evaluation triggered, verdict pending.

## P2-C01 evaluación y revisión / G-P2 (2026-11-30)

CI 46422180240, job 141859868112: ambos bloques y fuentes SHA256 verificados, 9/9, 20 corridas/10 replay, H1 apoyada. Negativos de coste de reparación y reservado preservados. G-P2 superado restringidamente; F-synthesis habilitada, sin muerte integral ni integración. Autoauditoría en audits/G-P2.md. Base 7df15228d04dc566fc0bdb3471a60c1f245c646d.

## F — síntesis y disposición (2026-11-30)

Matriz R1–R7, mecanismos reutilizables, negativos y limitaciones en evidence/F-synthesis.md. Fundamentos cerrados con alcance restringido, sin cuerpo unificado ni muerte integral. Recomendar nueva etapa aislada de candidato corporal, pendiente decisión de usuario. X elegible no iniciada; sin integración ni nuevos ensayos. Base 08abb68631a980501f74c94d08b4d36baf21ff0a.

## D002 y U0 cribado (2026-11-30)

Autorización usuario registrada, plan U0–U5, compatibilidad algebraica P1/P2 y elección de referencia por eventos antes de cuerpo situado. No simulación nueva. Base 98d59eefd79985f1a4c9fbb46ca9516154616c16.

## U0-E01 preregistro (2026-11-30)

18 condiciones, competencia triple y reentrada, referencias manuales C1–C8, unidades exactas. Sin código ni ejecución. Base b0d9699b2124c0f48baa1642eac087d47d37c150.

## U0-E01 implementación (2026-11-30)

Banco exacto Fraction y evaluador de referencias manuales independientes de funciones de transición. Sin ejecución. Base abf5072ce74da9a22e1a2655680f9f6f85318f2d.

## U0-E01 disparo CI (2026-11-30)

Runner público, checkout exacto, stdlib, timeout20s por proceso, sin artefactos; raw y veredicto en log. Base ccb6b1d3d86e53798b8ff7e511ed57dd44700231.

## U0-E01 ejecución/revisión y GU0 (2026-11-30)

CI 46437476253/job 141913227892, 18 condiciones/18 replays, 8/8, .0213s y 17.57MiB. Raw y veredicto preservados. GU0 superado en composición discreta; U1-screen siguiente. Base bb8d43d9197158910bc94c908d8a0c314c45f787.

## U1 cribado y U1-C01 preregistro (2026-11-30)

Inspección de fuentes y trazas P1/P2, estimaciones previas de factibilidad, 19 casos en cuatro bloques, criterios C1–C9 congelados, sin ejecución. Base 3bdd46647f5c114d74f5e2fde133b1df141dff73.

## U1-C01 implementación (2026-11-30)

Adaptación P1-C01 run.py con funciones de puerto P2-C01, contabilidad conjunta, operación ordenada y evaluador algebraico derivado de P2. Controlador P1 y requisitos P2 idénticos. Sin ejecución. Base 73e9e627041e75d91ca08c7a57bb5e9191807ef2.

## U1-C01 disparo CI (2026-11-30)

Workflow adaptado de P2-C01: checkout exacto, ruedas verificadas, CPU público, cuatro bloques seriales, 90s proceso por bloque. Base b721baf5a1d64080c1c1ba50efc5ff09e69bc07d.

## U1-C01 bloque 1 (2026-11-30)

CI 46438576545/job 141917123848, 12 trayectorias, 6 replay, 34.7968s y 64.92MiB. Raw/manifiesto preservados; falta dictamen global. Base 3ab035b8a77ef7dc44d1cca430af3f2dce433de4.

## U1-C01 bloque 2 (2026-11-30)

CI 46438576545/job 141917123484, 12 trayectorias, 6 replays, 46.10836710500001s y 64.74609375MiB. Raw/manifiesto preservados; falta dictamen global. Base 44cce143ee6f171412257e3998e4280b98d5ba9d.

## U1-C01 bloque 3 (2026-11-30)

CI 46438576545/job 141917123935, 12 trayectorias, 6 replays, 46.16447023700002s y 64.4765625MiB. Raw/manifiesto preservados; falta dictamen global. Base a976c10bc830b520a4e66ab1c6baae6bef815953.

## U1-C01 bloque 4 y evaluación agregada (2026-11-30)

CI 46438576545/job 141917123925, 2 trayectorias, 1 replay, 9.155614639000078s y 61.87109375MiB. Los cuatro bloques completos, raw/manifiestos preservados; verificación SHA256 y evaluación congelada disparadas. Base 4fcc72540c5a0700c4c526f9727e7b15d2fba81d.

## U1-C01 revisión y GU1 (2026-11-30)

Evaluación 46439334026/job 141919811363, cuatro bloques y fuentes SHA256 verificados, 38/19, 9/9, 136.225s/64.92MiB. GU1 superado restringidamente. Agotamiento incluso con restauración completa, negativo preservado. U2-screen siguiente. Base 71c77de8b3530ee212543346670a1e4365971bfa.

## U2 cribado y preregistro (2026-11-30)

Límite analítico de recambio de puerto, durabilidad bajo/alto/equilibrio, tres exposiciones con retorno físico, recursos finitos y 12 condiciones, protocolo congelado. Sin ejecución. Base 3f1ffac802e6f7645a4638c20d3df81382586fc4.

## U2-C01 implementación (2026-11-30)

Adaptación U1-C01 sin cambiar física, nuevo calendario de comando/eventos y evaluación de continuidad, recambio y presupuesto por ventana y generación de puerto. Sin ejecución. Base 8b5ae7c85cefd231b810f554501587cabbecf35b.

## U2-C01 disparo CI (2026-11-30)

Workflow CPU público reutilizado de U1, checkout exacto, ruedas verificadas, cuatro bloques seriales, timeout90s proceso por bloque. Base c337df10b2644b0691cf339b8cc1976d56dbe551.

## U2-C01 bloque 1 (2026-11-30)

CI 46440757130/job 141924813165, 6 trayectorias, 3 replay, 46.708165018s y 65.23046875MiB. Raw/manifiesto preservados; falta dictamen global. Base eab34d539c71b61f8289aca37600f0ed325bfd88.

- U2-C01 bloque 2: 6 trayectorias; raw y manifest conservados; job 141924813741; SHA-256 06c89da982890a90e2796cbd57e64691f64f12b50e5a3c922eede66aab2b80ed. Sin dictamen agregado.

- U2-C01 bloque 3: 6 trayectorias; raw y manifest conservados; job 141924813743; SHA-256 476622f6ef251b46a55f2171167aaf3c526462443ec2641792103223cdf3493e. Sin dictamen agregado.

- U2-C01 bloque 4: 6 trayectorias; raw y manifest conservados; job 141924813855; SHA-256 f91d0ca13efb75f9d28a6b9e0b11b3699518faeb7d2e5f319cfd651d9132879f. Evaluación agregada solicitada sin alterar criterios.

- U2-C01: evaluación congelada 46441790720, hashes verificados, H1 y C1–C9 aceptados, 24/12. Dictamen/revisión/auditoría GU2 persistidos; abrir U3-screen, sin autorregulación demostrada ni integración.

- U3 cribado y U3-C01 preregistro: antecedentes de reparación por daño/realimentación, reacción local mínima sin agenda, 12 casos congelados; no ejecución. Base 3fe99b5ed7c462a544b8e49eb110a278909c093c.

- U3-C01 implementación: adaptación U2, controlador y dependencias idénticos, referencia algebraica de disparo y transición, generaciones múltiples. Sin ejecución. Base cb172c8ab053ef30dc3a3f7eac6cf991df78585f.

- U3-C01: CI CPU público disparado, checkout exacto, ruedas verificadas, 4 bloques seriales, timeout90s. Base 00ee1cdcdf6fd5318a7201882a6afa35b72465c6.

- U3-C01 bloque 1: 6 trayectorias; raw/manifiesto; job 142078917577; SHA256 76f9cea414061112f647d3e06f65fc5d013ebc541a226a245d52a0a10fd9c570. Sin dictamen agregado.

- U3-C01 bloque 2: 6 trayectorias; raw/manifiesto; job 142078918355; SHA256 218c486f7ca84cc81d421b5b7d86a2a86f383e514d5a39175b02108d42101c27. Sin dictamen agregado.

- U3-C01: bloque3 timeout90s exit124 sin raw; bloque4 cancelado. Log y negativo conservados, C9 original no satisfecho. U3-C01a preregistro instrumental, misma física/condiciones, presupuesto nuevo limitado. Base f409397bef2fdfdf87e138949dc3642460ac32fb.

- U3-C01a implementación: driver reutiliza run original por caso y verifica hashes/tiempos; evaluación combinada separada de C9 original. Sin ejecución.

- U3-C01a CI CPU público disparado, seis casos independientes seriales, fail-fast false, timeout45s. Base ccd3950d5f68879899fbbfc2f3359bcffa50f351.

- U3-C01a casos conservados: [{"case":"local-fixed","elapsed":21.985259735,"conclusion":"success"}]. Base 02fa6ab14c8e7ad974f014f4e741a181f9e4df66.

- U3-C01a casos conservados: [{"case":"signal-off","elapsed":36.547887833999994,"conclusion":"success"}]. Base fa222343766574af09db82d1ae2fa3c269df06dd.

- U3-C01a casos conservados: [{"case":"scarce-repair-first","elapsed":29.445796363,"conclusion":"success"}]. Base bb5492868f5b18b7af61f852d2fb5f6dea81d758.

- U3-C01a casos conservados: [{"case":"scarce-growth-first","elapsed":23.261160219999997,"conclusion":"success"}]. Base d341d5a2f5bc5135e7c65ba5e1cfae684d5759fd.

- U3-C01a casos conservados: [{"case":"dry-local","elapsed":23.070785526,"conclusion":"success"},{"case":"free-reference","elapsed":9.334323157,"conclusion":"success"}]. Base 55001697b7dc28c4577e13ca16862e756e9493d1.

- U3-C01a seis casos completos y preservados; evaluación combinada congelada disparada, sin borrar timeout original.

- GU3: evaluación combinada 46486251593, 24/12, C1–C8/C9a true, C9 original false preservado. U4-screen habilitado. Base 14875b5e6c1e1d42b0f315e553736577ebff7baa.

- U4 cribado y preregistro: ocho casos nuevos, referencia, comparación de reducción y trabajo externo, H1/H2 separadas, sin ejecución. Base 8e0dec0bfba30b27c9d40c653e2eec223d9e5c8c.

- U4-C01 implementación: driver importa U3 sin cambiar transición, config reservado, evaluación independiente H1/H2, salida por caso. Sin ejecución.

- U4-C01 CI CPU público disparado: cuatro bloques seriales, 45s por caso, fail-fast false, salida independiente. Base f60098081448cca2460d33627cbc55689ae6ed30.

- U4-C01 casos conservados: [{"case":"holdout-x-fixed","elapsed":8.595687053999995},{"case":"holdout-x-plastic","elapsed":8.522492890999999},{"case":"holdout-y-fixed","elapsed":8.111866198999998},{"case":"holdout-y-plastic","elapsed":8.139248769999995}]. Base 4a2737355d0c9c8bb85ca25d895bcb11780024ca.

- U4-C01 casos conservados: [{"case":"drive-limited-fixed","elapsed":8.085538864},{"case":"drive-limited-plastic","elapsed":8.134368137000003}]. Base c2f6fcb394013dc7d479713887ac990f9f443325.

- U4-C01 casos finales [{"case":"calendar-miss","elapsed":13.692305717000004,"replay":true},{"case":"free-reference","elapsed":9.232454408000002,"replay":true}]; evaluación congelada solicitada.

- GU4: evaluación 46487684892, 16/8, 9/9 H1/H2, hashes verificados, 72.514s/60.39MiB. Fijo como baseline mínimo, plástico extensión causal R7. U5 habilitado. Base 0534ac3970d7195785d6de4b86456ca6f0d3447b.

- U5 síntesis documental: familia F-local/P-local, R1–R7, límites, negativos, ficha reproducible y propuesta no vinculante de interfaz. No nueva simulación. Base b690b50be6f8fe4679645da3ee3defe1bedb88b8.

- GU5: auditoría final documental, readback de síntesis/ficha/interfaz y fuentes/veredictos; D002 U0–U5 cerrada con candidato restringido. STATE espera nueva decisión de alcance, sin integración ni pago. Base e5e99ab5c93210dc923d78bd16cc6a96ff36b753.

- Aclaración de finalidad por usuario (2026-11-30): corporalidad para Nilo y los demás seres de su mundo; registrada en OBJECTIVE.md. No se altera el alcance experimental vigente ni se abre etapa nueva. GU5 y espera de decisión permanecen. Base 2e25bdc07cb80282eaa78da77504da82c3db56fd.

- D003 aprobada explícitamente; informe recibido conservado, objetivos O1–O10 y ruta III–VI registrados, R1–R7 y GU5 preservados. G.01 matriz documental y criterios discriminantes completos; G.02 habilitado. Sin simulación ni selección de motor. Base 51fc6f9ac784f097241c72ba755192d4c325096b.

- G.02 cribado documental/estático de fuentes versionadas, incompatibilidad EvoGym con entorno U, MuJoCo edición no equivale a conservación, Biomaker/Process-Bigraph diferidos; preregistro G03-A01 banco de unión rígida con momentos y ledger, sin ejecución. Base 5c5fbbe5d80bc62a5ba71c08c3a9ace410796ba8.

- G03-A01 implementation frozen: stdlib reference, negative control and independent-formula evaluator (not independent author), CPU public CI trigger. No execution result yet. Base edc9f8c2861eb47b9bdca154c0765683c179bad0.

- G03-A01: run 46521782025 job 142212173876 success, 8 condiciones/8 replay, C1–C5 true; raw SHA CI c802d7a5010e12dcf641b63201f7736818bb198cdc09032fd266fbb2e54aa4b1; 0.01s/corrida, RSS 12180KiB. Control ingenuo viola balances en contacto con velocidad relativa. Banco no dinámica ni diversidad. G.03 backend screen habilitado. Base 4fc40f7eb6022fae2db7c71f61a48511c7badbea.

- G03-B01 cribado/preregistro: 7 casos, reconstrucción explícita vs copia ingenua, tres configuraciones físicas. Sin ejecución. Base 3d60bc233a0c6136acb0055209ef8d0c3569cd34.

- G03-B01: implementación congelada de generador de cuerpos rígidos, proyección y evaluador separado; sin ejecución. Base bf16d6c53be59f5a1e6ac19b8293e697300ee004.

- G03-B01: workflow CPU público solicitado, ruedas U3 verificadas según U4, checkout exacto, 10s por proceso. Resultado pendiente. Base 51b7159186848e7b74cf69a01930a144ebb3a689.

- G03-B01: CI 46548989427/job 142307119114, 7/7 criterios, 7 casos/7 replay, .13s/57304KiB; raw/veredicto/manifiesto preservados; G.03 restringida, G.04-screen habilitado. Base 9ac70c013061cb32589ece69804851b35a2c7869.

- G04-A01: cribado deformable/voxel y preregistro contraste de enlace elástico vs rígido, 5 casos x2 dt, sin ejecución. Base 35a07831abde0dc07f4700062b5e92af9806bd28.

- G04-A01: implementación congelada de contraste de enlace elástico, rígido y controles, evaluador separado; sin ejecución. Base b61843b6c262bee3186792da681ce17a93fb310f.

- G04-A01: workflow público CPU solicitado, ruedas U3 verificadas, checkout exacto, 10s por proceso. Resultado pendiente. Base 6aa0b366381c816c309888fdbf9d6f2995bc4eda.

- G04-A01: CI 46549487794/job142308822224, 7/7, 10 trayectorias/10 replay, .18/.19s y 56300KiB; raw/veredicto/manifiesto preservados, G.04 restringida, G.05-screen siguiente. Base b551d53cd8f6e4eecaae8082b3002133b67380c9.

- G05-A01: cribado local/celular y preregistro de banco discreto acotado; 9 condiciones incl. reordenamiento; no física dinámica ni ejecución. Base cdf15d35a809dfbb69d503d8437422c7caf0c36d.

- G05-A01: implementación congelada y evaluador independiente de transición; stdlib, sin ejecución. Base 20a37e333ff277f0f8ed914fa66fd25f40741ba5.

- G05-A01: CI stdlib público solicitado, exact checkout, 10s por proceso. Base 11ede4cc7549b63082222b57842f1ba5da65a45f.

- G05-A01: CI 46549961221/job142310406789, 7/7, 9 casos/9 replay, .01s/11732KiB; raw/veredicto/manifiesto preservados; factibilidad local abstracta, G.06 siguiente. Base 6ea4338af6f6da1c034217a5d7163a482c739983.

- G.06: selección provisional de grafo de componentes materiales y enlaces tipados, motor histórico sólo adapter; no CA/voxel completo ni arquitectura final. G.07 siguiente. Base 08529733ae0bccda4a582915be7f1510e56d4a3f.

- G07-A01: cribado/preregistro de compilador genérico, 5 válidos incl. reorder y 8 inválidos, estímulo mecánico instrumental y referencia, sin ejecución. Base a201390c222eb2cbc8ca32c8fcde322b173081a6.

- G07-A01: compilador genérico, fixtures y evaluador congelados, sin ejecución. Base d9d195fceb5ae744edd61929904886ba3f5a46c8.

- G07-A01: inspección estática previa a CI, corregido dtype de dirección del impulso (normalización float), sin cambiar protocolo ni criterios ni ejecutar. Base 32b18b0c16a497be2903b083f76f52d7ac1d5949.

- G07-A01: workflow público CPU solicitado, ruedas U3 verificadas, checkout exacto, 10s por proceso; resultado pendiente. Base 276f695ce49919d8e8f5fb316ab76df2f9a2196c.

- G07-A01: CI 46550596023/job142312618152, 7/7, 13 casos/13 replay, .13/.12s y 56564KiB; raw/veredicto/manifiesto preservados, G.07 restringida, G.08-screen siguiente. Base 09397b38902176cb1cce6417c0a1cf3df8d882c4.

- G08-A01: cribado U3/0.1 y preregistro de transferencia funcional por contacto real estático, 8 casos; sin ejecución. Base 6fa8e190a826087f72879ba640a3dfe2f4171968.

- G08-A01 implementation frozen; G07 adapter adds dock only, static local contact/exchange and repair, evaluator separate. Parent 5f2b1938057a0e27f1e264af57fc8e5d9122b91a.

- G08-A01 CI trigger; exact checkout, pinned reviewed wheels, cost/replay. Parent 3e6eacde346d7d1d46406239b4a64822ee121e01.

- G08-A01 run/review: 8 cases + replay, C1–C7 true, .17/.16 s, 55760 KiB max; raw and verdict persisted. Parent f11e10ebff1ffc5cb1572a595373f893ab7468e6. GG pending.

- GG audit: six machine verdicts reread, all criteria true; structural and functional diversity accepted in restricted domain. Static G08 and abstract G05 limits retained. Stage IV D.01 screen next under D003. Parent ba76c9bb5fcb2b95ed0e03477a0e87875af3a645.

- D01-A01: screen and preregistration, dynamic approach and actual mass/inertia transfer, eight conditions with controls. No execution. Parent 187036c4cdcd6b79e510f88f4b75efbf542000af.

- D01-A01 implementation frozen; no execution. Parent 9a9bef4801f8628841243a3762d43e6f76b420f2.

- D01-A01 CI trigger, exact SHA, reviewed wheels, 10s per process, replay. Parent a7de421d12d111570f8d64419cac350926e616ce.

- D01-A01: CI 46559295944, job 142342309064, C1–C7 true, 8 cases/8 replay, .30/.29s and 57672KiB; raw and review preserved. D.02 next. Base 28dc8eaf79c43ec8b0a51355113654b0d3395d80.

- D02-A01 screen/preregistration: conservative local counter-exchange vs common pool, eight cases, no execution. Parent 845bf7b3562367f952e229e4087f1c916ddeb33f.

- D02-A01 implementation frozen, no execution. Parent 7875f6902d35122b6b1b869461b732308c11495a.

- D02-A01 CI trigger, exact revision, 10s per process, replay. Parent c018b2b5ca9bc20926adbf8985cce49bba4df142.

- D02-A01: CI 46559741608/job 142343832080, C1–C7 true, 8/8 replay, .02s/12136KiB. Raw and review preserved; D.03 next. Base 3b73673a549d9be43440017df507a7fb7cf7d12e.

- D03-A01 screen/preregistration: repeated physical incorporation, two dt, fixed/fuel/disabled controls. No execution. Parent 80ca5e3444f7ce16fe69f4dfd724cf25c4cdf486.

- D03-A01 implementation frozen, D01 build/snap reused, no execution. Parent b6944bfc4391a32651a6c7453ea14844c9136975.

- D03-A01 CI trigger, exact checkout and pinned wheels, D01 reference hash, 10s/process and replay. Parent c6436de191ee3867183b55e1d73ae3a0919b9c0e.

- D03-A01: CI 46560156216/job 142345265730, C1–C7 true, 8 trajectories/8 replay, .22/.21s and 57376KiB; raw and review preserved. D03-B01 next. Base b43643654f5ea476af4cc48a1d7a95fdf32b04a5.

- D03-B01 preregistered: physical internal force and lock, work and numerical defect, fixed/limited/no-energy/no-force controls. Parent 6e85780a4e757cede45df3e06f217a254dcce0f2.

- D03-B01 implementation frozen; no execution. Parent abfce9b32d171360c22f3677a2559509799f68b4.

- D03-B01: transient updateRefs error on implementation commit, checked unchanged HEAD and candidate STATE, retried same commit successfully. CI trigger, exact checkout and pinned wheels, 10s/process. Parent 34c1acd76a6e605c6ddeccd4716def63092b174c.

- D03-B01: CI 46560604687/job 142346794222, C1–C7 true, 10 trajectories/10 replay, .87/.85s and 57452KiB. Raw/review preserved; D.03 restricted closure, D.04 next. Base 5d546cdb5ca7749b5b9ae77ac8c6ee9c948275e2.

- D04-A01 screen/preregistration: opposite physical histories with matched endpoint; local historical state gates actual remodeling and torque probe. No execution. Parent 2e221359effac3f6a0afb44edfe56258b8fe1655.

- D04-A01 implementation frozen; D01 native primitives reused; no execution. Parent 7e98cae535fd8cc5c3738c192e3c2a96a4cb79e2.

- D04-A01 CI trigger; exact revision, pinned wheels, 10s/process and replay. Parent e1813e2e0a9a862929a1bfc33faff3aa78439275.

- D04-A01 CI 46564353668/job 142359449940, 7/7, 16 trajectories/16 replay, 1.58s and 57572KiB; raw/review preserved. D.05 next. Base 8aa830b7eb549f654a369acb9bd36015f3449715.

- D05-A01 screen/preregistration: graph-local finite ray, occlusion, paid force pair and external reaction, controls. No execution. Parent e36f5d22ec3e1003e919b77e412f943235a40c90.

- D05-A01 implementation frozen; graph validator reused, separate controller and reference evaluator. No execution. Parent 7ffb839ecd0f6fd6f149a23466aea33b42bf176e.

- D05-A01 CI trigger; exact revision, pinned wheels, 10s/process and replay. Parent 24b2d93354f95aa0903ebfcc1d4a312f7e9c11aa.

- D05-A01 CI 46564855978/job 142361173178, 7/7, 26 trajectories/26 replay, .67s and 56296KiB; raw/review preserved. D.06 next. Base 03595cf74e9254cb35a37fbb12def76239ba0f84.

- D06-A01 screen/preregistration: measured elastic damage, mechanical disconnection, finite local repair, controls. No execution. Parent a6e14e70e0f67aee746d75d70fcec2e0a708d81d.

- D06-A01 implementation frozen; no execution. Parent 2098b687785a9e225d90982780133e9c78e803ac.

- D06-A01 CI trigger, exact revision, pinned wheels, 10s/process/replay. Parent 11e43e1443d9ec4da7bbc685d9b1a3c62c595c33.

- D06-A01 CI 46565368551/job 142362822721, 7/7, 14 trajectories/14 replay, .23s and 57100KiB; raw/review preserved. D.07 next. Base e0807d51d92b86e2aa1d1b9e60890c94b167788b.

- D07-A01 screen/preregistration: local repair vs calendar, defect timer, basal competition, 28 trajectories. Analytical design sizing only, no native execution. Parent 034a0868e3219d4ceeb602f381e7b7f016f5f989.

- D07-A01 implementation frozen; D06 source reused, separate evaluator; no execution. Parent 1737c32ec553ee741ee88fcd1579c3a221015df4.

- D07-A01 CI trigger; exact revision, pinned wheels, 10s/process and replay. Parent 72b679b7b86836daf04fffe5a368ce903c8a9c08.

- D07-A01 CI 46565842631/job 142364433256, 7/7, 28 trajectories/28 replay, .37/.38s and 57544KiB. Raw/review preserved; D.08 next. Base 1286f52d581dc1428444ef9e078d6b1944b3722e.

- 2026-12-01 D08-A01 screen/preregistration: finite joint renewal cycle and absorbing structural trap, matched aging/recovery controls. No execution. Parent 505ae8ada001add2f96ed0d1f4029dbb7c2ea5f0.

- D08-A01 implementation frozen, independent-formula DFS evaluator, no execution; evaluator resource cap checked by workflow. Parent 8fef8c3fc97d8899b450573d6f1f13e9b8e89070.

- D08-A01 CI trigger; exact revision, 10s/process, replay and evaluator time/RSS check. Parent 327b48db4c7172bd899d7307e2df15b1f42fb73d.

- D08-A01 CI 46577320558/job 142402964599, C5 false, C1–4/C6–7 true; original failure preserved. A01a witness correction preregistered; no physical changes. Base 191c252a7e381467f189c4534b97c069d4b83d9f.

- D08-A01a witness-only implementation frozen, original physical law and requests unchanged. Parent 6cffb072d1ba6d417622bacdc37a4eb07dca571f.

- D08-A01a CPU CI trigger, exact revision, replay/evaluator and equivalence. Parent 5cf2f7ba75a670c13b2f43b97fef84ff370aa474.

- D08-A01a CI 46577533797/job 142403666986, 7/7 and equivalence, original failure preserved, 14 cases/14 replay. .03/.04s, evaluator .06s, compare .02s; D.08 restricted acceptance, D.09 next. Base a3d7d2ad2b472d3bed1401883de8a0ee38ba28e0.

- 2026-12-01 D09-A01 screen/preregistration: common moving physical body with growth, local fuel and renewal loop, actuation and trap; fixed/P controls. No execution. Parent b70109e12187625bbb5c1a0df34d9ecc2d927c3d.

- D09-A01 implementation frozen; D01 and G07 native primitives reused; no execution. Parent 1dcaf3d1bb5037f12fc936b9f4e0e3790dc36d09.

- D09-A01 CI trigger; exact revision, pinned wheels, 10s/process and replay/evaluator cap. Parent 180403ec1407691ebe549ed89b0a9b79c9f69fef.

- D09-A01 CI 46578420162/job 142406622484, 7/7, 22 trajectories/22 replay, .98/.96s, 58460KiB; evaluator .04s. Raw/review preserved. GD audit pending. Base 6ba1986d5e96c6d02d922a0873df7a11c5cf63ce.

- 2026-12-01 GD same-author audit: restricted pass, actual D09 joint physical physiology and operational trap; limitations preserved; V.01 next. Parent f179715addb3e44f3f702135d30ef2931c78bbad.

- 2026-12-01 V01-A01 screen/preregistration; V02 reserve before implementation, no execution. Parent d0545567ac9a7e341fc7da160270b9e22e8f1b27.

- V01-A01 implementation frozen; common data-described graph roles, native D01/G07 primitives and separate reference. V02 not executed. Parent 2bce9fb74c8ff3444992952133ee19662416935e.

- V01-A01 CI trigger; exact revision, pinned wheels, replay and evaluator cap. Parent 89e4a8757a3c38687630daf4f309f7a36fac8788.

- V01-A01 CI 46579245955/job 142409350227, C2 false, other criteria true; original raw/negative preserved, evaluator-only correction preregistered. Base f59405ae46809b9b8efa93a49eaccf34452bc70b.

- V01-A01a implementation frozen; only two lexical substitutions, no physical change. Parent 65e006d74bb103022c6b6db6a0c797f40300adb4.

- V01-A01a CI trigger; pinned wheels, original source equality and raw/replay comparison. Parent 502bab600b5b97e4ec34d63072a92cbc128efbeb.

- V01-A01a CI 46579473768/job 142410102222, 7/7 and original raw equality; V.01 restricted acceptance, V.02 next. .93/.92s, peak57628KiB. Parent c72d8af89da744d06b931e6ec46f24481ce03d4a.

- V02-A01 exact reserved descriptions/preregistration frozen, no execution, unchanged V01 runtime. Parent 88a0791bab9e88e2951ed6c786e28859dfe834f0.

- V02-A01 held-out evaluator wrapper frozen, same V01 runtime/generic evaluator by path. No execution. Parent 93db3374e83ce6f3f3637ea8f467299304da1663.

- V02-A01 CI trigger; reserved descriptions, unchanged source, pinned wheels, replay and evaluator cap. Parent 99c3f9ad4d7609e0d9478d3bac7b22cdcdd3e046.

- V02-A01 CI 46579885249/job 142411452739, 7/7, 10 trajectories/10 replay, .57/.56s and 57456KiB; unchanged source hashes. Raw/review preserved. V.03 next. Base a84e40ba77b7bc82b9831ead4aa6a626af44d6aa.

- 2026-12-01 V03-A01 screen/preregistration, native shared collision contrast; no execution. Parent 17a9f33535981172b852c60fcc2b7b2df3c0651a.

- V03-A01 frozen implementation, no execution. Parent a8cd07b6040a22c8de72f70406a6b98f749a55c5.

- V03-A01 CI trigger, pinned wheels and replay. Parent ce99618e6789be3e8a29975248bb1baba4fbfb90.

- V03-A01 CI 46634085048/job 142595898933, 7/7, 16 trajectories/16 replay, 3.55/3.50s, peak56908KiB; V.03 restricted acceptance, V.04 next. Parent 7e55632605e72514c8fc554a7677d7d693edaa33.

- 2026-12-01 V04-A01 screen/preregistration; shared finite stock, independent organisms, no resource duplication. Parent 8ae1db4fa906039390aaa158bd7c17aed9e7ed94.

- V04-A01 implementation frozen; reused V01 reaction law, single donor ledger. No execution. Parent 10b74c4e776e57ae26dfe5aa35d12b12e18e5573.

- V04-A01 CI trigger, pinned wheels and replay. Parent 83833ae12b29aaaf9e2b9d425f7c230ad2829075.

- V04-A01 CI 46634660855/job 142597876288, 7/7, 16 trajectories/16 replay, .90/.86s, 57100KiB; independent ledgers and shared stock. V.05 next. Parent e6e10c721c2b0862351f77b76f78436a56b54787.

- 2026-12-01 V05-A01 screen/preregistration, native integration state + own ledger and donor cursor, fresh-process restart. Parent 27efb6f26776d142f6e38504da26f61d1d1bf2ec.

- V05-A01 implementation frozen, no execution. Parent d41554e314fb1631a11e518d6cab008a1a035717.

- V05-A01 CI trigger; pinned wheels, fresh process and replay. Parent a8833c114e7a953cd554c194f3e0d067b1efbc0d.

- V05-A01 CI 46635334541/job 142600220684, 7/7, 8 uninterrupted/split pairs plus8 replay, 48 malformed rejections, 2.35/2.34s, peak67340KiB. V.06 next. Parent 41ac57924a23a5ad0e1b895a258a17a515f31c4f.

- 2026-12-01 V06-A01 screen/preregistration, CPU scaling and instrumentation cost, explicit provisional reference target. Parent 51285ddc9cc2a91ba8d8cd2cd956518ddf3d6060.

- V06-A01 implementation frozen; no execution. Parent 2ee2cb5951a7287cc25dcdde397d9298a39db1a6.

- V06-A01 CI trigger, 30s/process cap, pinned wheels and timing-separated replay. Parent 0a9486849fcce9d5f7563198bc65652027631254.

- V06-A01 CI 46636048654/job 142602703565, resource target passed, C2 failed scaled collision invariance; original raw/replay and verdict preserved. V06-B01 preregistered. Parent d3c2b610500b7a9ba473cbcf9709c45af8694108.

- V06-B01 diagnostic implementation frozen, no execution. Parent c3efacd39754d95c27106e34215121a6d444b078.

- V06-B01 CI trigger; pinned wheels and replay. Parent f611d0cc6624e15c9439cb1362d4fe47f169c9cf.

- V06-B01 CI 46636708340/job 142604997721, 7/7, one-step contact onset difference isolated, offset/margin interventions remove it, islands-off does not. A02 preregistered. Parent 144a914163cf12f80d858bcb18b4df9efc034791.

- V06-A02 implementation frozen; no execution, resource law and benchmark unchanged. Parent ca4330195abac6107e305d8e273fa02bba61db22.

- V06-A02 CI trigger; exact revision, pinned wheels, timing-separated replay. Parent a760c7d0c3b7b0d4a99197dab2ac994df5acd618.

- V06-A02 CI 46637084971/job 142606318916, 7/7, corrected collision scaling up to128, original resource signatures identical, 5.08/4.97s and 68340KiB. Different CPU from A01, no speedup claim. V.06 restricted acceptance, V.07 next. Parent bb33e99c45ca291c9d89cd84443e0582816cd680.

- V.07 review: measured reference met, additional optimization deferred; preserve separated instrumentation and reopen when integrated workload/PC budget warrants. GV audit pending. Parent 700ec864f156cc265564f69877818b391bb5fd7e.

- 2026-12-01 GV same-author audit: restricted pass, generalization/coexistence, persistence and measured CPU cost; unresolved composition and actual PC validation retained. Stage VI T.01 next. Parent 15ee6da5cb58509ff4053c31349c58b5da9fdb48.

- 2026-12-01 T.01 screen and T01-A01 preregistration: shared runtime compatibility, explicit combined contact and uptake contrast, audit index reconciled; no execution. Parent bf5fa1f6ab8021005f0d9c05565f3b388cdc6f08.

- T01-A01 implementation frozen: shared native scene and local reaction adapter, explicit common contact law, separate reference evaluator; no execution. Parent 2e1bfce24bef026299d5cfb0f339ee46cd76d7db.

- T01-A01 CPU CI trigger; exact revision, pinned wheels, 10s/process, replay and evaluator cap. Parent 3ff3665a88bbe032ff20798b49bd44c095d5795f.

- T01-A01 CI 46641958750/job142623131841 C1/C3/C4 false, C2/C5/C6/C7 true; original raw and verdict preserved. Tangency activation repulsion suspected; T01-B01 preregistered. Parent 059b6a017481917af1390f1cc236c6fedcf0f49e.

- T01-B01 implementation frozen; parameter-only margin/gap adapter, initial native contact instrumentation, original-equality reference. No execution. Parent ddc85e37d93e97422277fafeb889c962ffd7dedb.

- T01-B01 CPU CI trigger; exact revision, pinned wheels, 30s/process, compressed lossless raw and replay, evaluator cap. Parent 86c9115cb0d5b207f36060fc596cf5ba0b2c9938.

- T01-B01 CI 46642412324/job142624714137 7/7, original raw equality, zero-margin candidates restore subset; T01-A02 full joint/scale guard preregistered including tiny margin. Parent c8e1a5ac80c1a7da8982640958352e22bb9d5b55.

- T01-A02 implementation frozen; exact joint and scale parameter adapters, unchanged A01 evaluator, B01 raw reconstruction check, historical scale reference. No execution. Parent 0dfac2b9f81a74b8d1817e2c33b8e600276c0ab4.

- T01-A02 CPU CI trigger, exact revision, pinned wheels, 45s/process, replay and compressed raw. Parent d55afca9ab051a7b4c8d3b98e819bbc6a3d015b9.

- T01-A02 CI 46643315979/job142627885867: detection/tiny pass, zero scale C3 false retained; shared C4–C7 true, raw/replay preserved; 8.07/7.75s peak65960KiB. T01-C01 screen next. Parent 60b1567dd217e4ed6b3cc61a3552d5ae9922fda6.

- T01-C01 screen and preregistration: stable IDs, material growth in shared scene and topology-aware checkpoint, no execution. Parent 6ed69bc96cbc73bf89eabc8da0bd4ba29c736b8b.

- T01-C01 implementation frozen: reusable Scene runtime and topology transaction, fresh-process checkpoint, separate evaluator. No execution. Parent b48dceb6a63c251288a41c5b3fdac4fc75b5791e.

- T01-C01 CI trigger; pre-execution clarification of remote-first checkpoint topology, existing frozen schedule/criteria unchanged. Exact revision, pinned wheels, 30s/process, replay. Parent fe132a8e946c394335a75f60b01facaf13f7b3e8.

- T01-C01 CI 46644348264/job142631484219 7/7, 12 restart pairs +12 replay, 72 malformed rejections, 5.59/5.57s peak66368KiB; actual growth and dynamic topology checkpoint accepted restrictedly. T01-D01 screen next. Parent 18ab4a43849959f7d35cd8ab842c2ec7faded1e2.

- T01-D01 screen: stable ownership vs multiple mechanical groups, typed ideal lock, integer-to-continuous work escrow, preserve C01 controls; protocol next. No execution. Parent c564c253ba278279e39d0a33be35420ff0fc6e85.

- T01-D01 preregistration: measured signed history, paid mechanical reconfiguration and active episode restart, C01 exact regression. Parent 8d947419bf1cb766c3ac90604a076daf4f6fbe7d.

- T01-D01 pre-implementation analytic correction: plus/minus w difference ~.00147 rad/s, bound .001, exact reference unchanged; angular torque balance explicit. No code/experiment yet. Parent 6adff5a72ea875c9d4b56c88496f56a844f038cf.

- T01-D01 Scene extension and driver implemented; separate evaluator still pending, no execution. Parent f7c05890e1ad6a7fbe99fbb2aff75948c79a45cd.

- T01-D01 independent-formula same-author evaluator frozen, no execution. Parent 83c7723369ff03db70ae7c0b621fdb57b86a3bd8.

- T01-D01 pinned CPU CI trigger; 45s/process, 30s regression, replay, original C01 evaluator and raw identity. Parent 3d084acc128ab144fae61f31ebb1eaaf4565e838.

- 2026-12-02 T01-D01 CI 46881064427/job143459931169: C5 false due historical byte mismatch, all other C true, original C01 evaluator7/7; original raw and machine verdict preserved. T01-D02 same-host regression diagnostic preregistered. Parent ec7d58a22bc3b4665b76722535fd2e2c7ef96b80.

- T01-D02 exact leaf-difference evaluator frozen. No execution. Parent 2883f241d88c3a6e8fa1b4d4e186c066462e70f9.

- T01-D02 pinned CPU CI trigger, four fresh runs, exact difference paths and original evaluator, 30s/process. Parent 2c33069304677cdf6b9346ea9e3fc660a8d9535a.

- T01-D02 CI46881843493/job143462660138 5/5, four exact archived C01 matches; original mismatch not reproduced/cause unknown. D03 full unchanged repeat preregistered. Parent ba9292630206013237395f689a7956371b9017e7.

- T01-D03 guard implemented with frozen D02 comparator; original D01 evaluator unchanged. No execution. Parent 2039d85f5f184db730243525ec2a50698213e161.

- T01-D03 full pinned CPU repeat trigger; original D01 evaluator unchanged, four before/after archival regression controls and distinct raw retention. Parent 2c5aa1469a8f9afc5c83b05d5b11d4506725cc0a.

- T01-D03 CI46885883373/job143476802523 unchanged repeat7/7, archival guard4/4, identical D01 and C01 raw SHA; original mismatch unexplained, retained; restricted acceptance, fracture/repair screen next. Parent 1f0509eaa33f0becaf8adc3a411490c1471a91d7.

- T01-E01 compatibility screen: native tendon D06/D07, actual ownership change, finite local repair in same Scene, preserve C01/D03 regressions. No execution. Parent bff502b88fe7cafd00b66e29c5c1768c4ea3348c.

- T01-E01 preregistration: unequal mass native tendon, local/scheduled/off finite repair, repeated fracture and scarce negative, exact active checkpoint and inherited regression. No execution. Parent 40e813ec9356ca103f6d000c2ab720295c86ee80.

- 2026-12-02 T01-E01 partial implementation: native compliant Scene extension, stable satellite ownership, finite connector ledger, checkpoint validation and 14 fixture descriptions. Driver/evaluator/regression harness pending; no execution or acceptance. Parent cb167e6dd6fbe97bc3782ec7491af8993ed3a0d2.

- T01-E01 deterministic paired driver and no-option regression adapter implemented; explicit subclass checkpoint readback, frozen original child drivers retained. Independent evaluator/CI harness pending, no execution. Parent 27225c22f1b0f000a921f9a92ab2ebe4a9bfe475.

- T01-E01 separate scalar evaluator implemented; criteria include native force/pose, topology, material and energy, physiology, finite repair and negative controls, fresh checkpoint, replay. CI regression verifier/preflight pending; no execution. Parent d493f352dd232dffe72054c02b3bd49b4f05a05f.

- T01-E01 preflight: scalar reference-only arithmetic confirms fast local one repair (2 energy units), second fracture and final defect at both dt; evaluator corrected paid-count translation before native execution, no threshold change. Streaming SHA; regression guard and non-triggering CI draft added. Review cumulative job cap and instrumentation before activation. Parent 8e4316462172f7ef7c0610bfddba6e18fab3a9d8.

- T01-E01 preflight completed; scalar residual bounds checked, actual-event contrasts and initial/checkpoint reference checks, compact split trace with all record hashes; split pinned free CPU CI activated. No native result yet. Parent 0beccb262233294a13d951bc61a57699902ee79d.

- T01-E01 CI46919024481 regression job143594961301 passed exact archived C01/D01 controls, contrast job143596892340 raw timeout124 at60s, no replay/evaluator. Partial raw and provenance retained; T01-E02 diagnosis preregistered. Parent 26f3c432149ecdae492fe26e8dcd2e04f9de8e3b.


- 2026-12-03 D004 user-approved budget separation; T01-E03 preregistered and CI activated using unchanged original driver/evaluator/regressions, 180s contrast process cap, 10min contrast job, original scientific and replay criteria and C7 retained; verify original partial archive before contrast. T01-E02 deferred, not closed. No new native evidence. Parent d6a0f7d6d8091d2fc52f994dd61d7fd8de8a98a4.


- 2026-12-04 D005 approved. E03 CI47196645363 regression failed recurring C01 archive mismatch plus guard timing parse; contrast aborted before native execution on corrupted prior archive. Exact omitted fragment located, replacement separate, raw C01 and evaluator verdicts preserved; E04 offline diagnostic preregistered/activated, not yet verified. B/C independent source screens completed; next preregistration. Parent 7449bdcd1332633977861c667177000394ddcb4b.


- 2026-12-04 E04 CI47320693189/job144999123979 4/4, 1.90s/141036KiB; E01 partial exact reconstruction (27 rows), 2 numerical/6 digest differences in C01; cause unknown, E03 negative retained. A E05/B F01/C T02-A01 isolated preregistrations frozen; aggregate 10 runner-min cap, no new native execution. Parent c137d51d361a654faed75070fadb0a6bca9318b2.

- 2026-12-04 E05 indexed offline diagnostic implemented and bounded CI activated; full leaf paths, ULP/control checks, deterministic replay. No native result. B/C still preregistered. Parent 253274e9aa440125dab26e734eb2d551cb4213b6.

- 2026-12-04 T02-A01 strict description adapter, frozen valid/permuted/invalid cases, native dual-compiler driver and separate scalar evaluator implemented; pinned CPU CI activated. Frozen dependency blob checks; no native result yet. Parent c0b7d66ce9ef6d33e83eaa3ea4d7669a85b09c2d.

- 2026-12-04 E05 CI47326810587/job145019954601 5/5, two one-ULP speed leaves, replay exact, .74/.74s peak22056KiB; no historical criterion change. C T02-A01 CI47327026366/job145020698759 7/7, 8 valid/17 rejected, .13/.11s peak61292KiB, provisional acceptance. Parent ac80c022caa64584c3e0185b6e69daf007f35cc7.

- 2026-12-04 F01 isolated sensor/actuator driver, separate scalar evaluator and original no-option regression implemented; pinned source and wheel checks; bounded CI activated. No native results. Parent 850b8704fe8fc0d4ef8a79ab93cf97f8d696b12a.

- 2026-12-04 F01 CI47327622513/job145022741283 7/7, 26+26 replay exact, four C01 historical regressions exact, 2.43/2.41s peak65268KiB; original E03 negative unchanged. Raw 92 chunks preserved (decompression verification pending). E06 alternatives screen completed; C static gap analysis complete; B/C joint gates await A disposition. Parent 14f7985710f1ac4babac537f4f0a27816b3bf28c.

- 2026-12-04 E06 preregistered frozen archived point inputs, original and explicit norms vs Decimal, threshold controls, dual CPU coverage and independent B/C evidence hashes. Six runner-min maximum; no execution. Parent c38f02ca9c4e0050d3899a117754a69d6e79b769.

- 2026-12-04 E06 witness and independent B/C archive verifier implemented; two pinned free single-thread CI jobs activated, six runner-min cap. No new results yet. Parent dc99a3744964f0f7bfa03a8a86653ca1afda6579.

- 2026-12-04 E06 CI47390242349/jobs145241340265/145241340366 5/5; Intel/AMD original norm differs one ULP on identical input, hypot exact Decimal ref across 16 cases on both, replay exact. F01/T02 raw hashes independently recomputed exact. E07 full C01 norm-only contrast preregistered; no shared edit. Parent 627ce2d4bae832dd7c72ed7727b095513fe82c98.

- 2026-12-04 E07 implemented exact one-line patch in temporary checkout, unchanged original C01 evaluator, exact provenance translation and raw retention, bounded two-runner CI activated. No native result yet. Parent 27482a8dddf747006dc2b89da44b0cfc7a8a601c.

- 2026-12-04 E07 CI47390756184/jobs145243143195/145243143967 failed at pre-native source inventory assertion (checkout wheelhouse vs clean archive). E07a preregistered and activated clean-tree setup correction only, same E07 patch/evaluator/criteria, separate 8 runner-min cap. Parent e693373d98167154af2097750960fe87d4089656.

- 2026-12-04 E07a CI47390957069/jobs145243861352/145243862024 C1-C4/C6 true, C5 unobserved (same CPU model). Actual candidate and replay identical, provenance translation exactly archived C01, no shared edits. E08 original E03 repeat preregistered with harness-only corrections, D004 caps unchanged. Parent a1d638d9df92c7f5994407d6ee8daadc608bb8d6.

- 2026-12-04 E08 implemented and activated: strict E01 recovered archive and E07a copy hash precheck, exact original source comparison, GNU time -q, original drivers/evaluators/guard unchanged. D004 caps retained. Parent 1aea7b9940fbbc5d35960e58316c576758dfeb8a.

- 2026-12-04 E08 CI47392077180/jobs145247809225/145249401749 all C1-C7 true, exact C01/D01 regression, 28+28 exact replay, 36.40/36.51s original cap passes, peak85428KiB, evaluator2.27s; E01/E07a archive checks exact. Full E08 raw copied in 53 files, SHA check pending. B joint screen eligible, C waits T.01. Parent 0f706c16da7749212b04ccdf569de60f8228252b.

- 2026-12-04 joint static compatibility screen complete (ownership/group mismatch, conflicting satellite keys, continuous energy ledger, active-force and checkpoint restrictions); first J01 restricted joint contrast preferred. E08a stdlib exact archive verification and unchanged evaluator activated, <=2min free job. C waits joint gate. Parent d5786efe25b53e47eb4e90737c01ebb4eb068060.

- 2026-12-04 E08a CI47431996377/job145387391387 exact archive SHA, 28 rows, 50919827 bytes, 2.06s/458000KiB; RAM cap failed before original evaluator. E08b streaming row validation preregistered and activated, same criteria and caps, one free runner. B/C wait dependencies. Parent d9ba6ac88bb05ee2995548d436a4e3841c03407e.

- 2026-12-05 E08b CI47451619924/job145454566018 exact archive and original evaluator 7/7, 1.55s/130404KiB, evaluator3.76s/45336KiB; both caps met. J01 joint contrast preregistered with scalar-only sizing predictions, no native run. A accepted restrictedly, C waits T.01. Parent b6a22da868020176d1de9ec03f359dfd65258d03.

- 2026-12-05 J01 isolated adapter, eight fixture config and paired driver with settled checkpoint and 14 malformed controls implemented; no native run. Separate evaluator, regression harness and preflight pending. Parent 1e547815849235988c2e2ad365df0d2af3cc51ee.

- 2026-12-05 J01 stdlib scalar evaluator and reference-only preflight script implemented, reuse frozen E01 predicates; no execution. Regression/witness harness and preflight remain. Parent 51641e52641c00d5ed08b2520bcf541d28229a33.

- 2026-12-05 J01 frozen regression/witness harness and bounded CI activated: static compile and scalar preflight before native, C01/D01/E01 exact archives, F01 unchanged evaluator and six ray witnesses, then dependent native contrast. 14 runner-min aggregate unchanged. No native result. Parent 64eec99876992179efe276750f3644d43050b8b6.

- 2026-12-05 J01 CI47558735444/jobs145794849549/145796152463 C1-C8 true, 16+16 exact replay, 23.22/23.26s peak87144KiB, evaluator1.44s/47136KiB, exact C01/D01/E01/F01 archives. Scarce pulse 4 deficits vs0, second fracture only pulse. Raw 329 chunks copied to 33 files, independent hash verification pending. Parent 4f2e6fb90ac02caa9c3b9ba70c8383b11b551d49.

- 2026-12-05 J01a preregistered and dispatched offline archive integrity, exact J01 evaluator verdict under fixed caps, one free runner <=2min. J02 waits verified archive; C waits T.01. Parent 1eaba1c0e43098bc5110ba6f08dafdd1ab0d8d21.

- 2026-12-05 J01a CI47575705964/job145848410327 exact 31,526,972 bytes/16 rows, 224 negatives, original verdict 8/8 identical; .82s/86956KiB, evaluator1.91s/47592KiB. Both caps pass. J02 static screen: group-specific growth and invariant material anchor before remodeling; no native execution or shared runtime edit. C waits T.01. Parent 2ffbf2e9f2ace73b6425b1aadf19772e55ebec2c.

- 2026-12-05 J02 growth preregistration frozen: nine cases, two dt, explicit material anchor and mass/momentum projection; independent scalar feasibility gate before native code. Initial analytic design sizing only. C waits T.01. Parent 59aad9297d2733fc07dee0382d25c44b6c5bcb4a.

- 2026-12-05 J02 local scalar attempt 18 rows/positive assertions, max residual 4.9895e-5/2.4914e-5J; 1.20s/96668KiB exceeds 64MiB cap. Complete stdout preserved compressed, J02-R01 unchanged isolated reference retry preregistered/dispatched; no native result. Parent d12a7f5678e2e791f55393bab994808f067e56b5.

- 2026-12-05 J02-R01 CI47576752649/job145851713913 exact script/archive/stdout, 18/18, .03s/11792KiB, original cap passes; C1 accepted. J02 isolated group-specific native transaction and archived fixture adapter implemented, no native execution; strict checkpoint, driver/evaluator/guard pending. Parent 3e8ac79fd659324f0443fdce0ce71641489f205d.

- 2026-12-05 J02 strict composed checkpoint schema2 and two-cut driver implemented; explicit current partition/anchor/history/ledger/native readback and 15 malformed controls per cut. No execution. Separate scalar evaluator and frozen regression harness next. Parent 4c346d3e032c14603d1d013499f29a3b4a72cedb.

- 2026-12-06 J02 independent scalar evaluator implemented, full round vectors retained; original thresholds and checkpoint/contrast predicates, no execution. Frozen regression/CI harness next. Parent 4737b22eea15eb3cf2a6f2bb61c76be162d95dba.

- 2026-12-06 J02 regression and dependent native contrast CI dispatched: frozen C/D/E/F/J, exact scalar archive preflight, two native invocations and separate evaluator under original 16 runner-min total. Review required, no native result. Parent 7e9a2ece495d1414718e6a58cd79b57416d0e760.

- 2026-12-06 J02 CI47637544941 regression146044094542 passed frozen C/D/E/F/J, J01 8/8 exact archived SHA; contrast146045445002 exit1 at first candidate anchor placement, .55s/66588KiB, zero rows. R02 explicit compiled site and unchanged contrast dispatched with frozen regression reuse; no native acceptance. Parent b99682fee39235994589d285ac06a43a65ab589f.

- 2026-12-06 R02 CI47638267894/job146046423229 compiled anchor diagnostic passed (.13s/60504KiB), scalar SHA OK; native contrast exit1 4.95s/75884KiB in parent valid checkpoint recipe check during nonzero-force control. Raw partial SHA c88ed343dc76b834e214dde83ba39e2c31c9bd799b288a07dfbb5814b29549c9, 36 chunks preserved in six files, verification pending. R03 preregistered and activated canonical JSON boundary witness, unchanged validator and contrast; no joint gate. Parent 9be6cb12ce76791577dad7ccc71f246bfe2d936c.

- 2026-12-06 R03 CI47639122702/job146049182213 C1-C7 true, exact 18+18 replay, 57.49/58.17s peak86200KiB, evaluator2.41s/46752KiB. R02 partial exact 3 rows; 72 boundary witnesses/4 numpy.float64 normalization. R03 raw 292 chunks/30 files retained, archive verification J02a preregistered/activated under 2 free runner-min. No remodeling or gate closure yet. Parent 653680a3815723592157f69abe38c6aa1d819a00.

- 2026-12-06 J02a CI47640384417/job146053183372 exact 34646149 bytes/18 rows/540 negatives, 72 witnesses/4 changed; original verdict 7/7 exact, .97s/46464KiB and evaluator2.51s/46508KiB, caps pass. J03 static screen completed; distinct member and material anchor, paid ledger and strict checkpoint before reference feasibility; no native run. E08 stale flags reconciled from E08b evidence. Parent a83a79b54ee7212d97d0ca75a5a7f1303e651964.

- 2026-12-06 J03 protocol and stdlib feasibility reference frozen; distinct owned T, matched-history external perturbation, paid internal remodeling with live elastic/physiology and actual growth controls. 22 cases at two dt, exact replay, 2 free runner-min. No native implementation or evidence yet. Parent d2af237f228cd9a0ee74014b2b2a5ddb8e666277.

- 2026-12-06 J03 CI47641408228/job146056429978 scalar C1 accepted, 22 cases and exact replay, .37/.36s peak16936KiB, both original caps passed; full compressed stdout stored, copy SHA preflight pending. Native contract and bounded budget frozen, no native implementation/run. Parent 34dda458b112b35d96f037e4c2564ed53539c00c.

- 2026-12-06 J03 isolated fixture and native adapter written, T latch and material anchors, separate history/paid work and ledgers; parent code frozen. No compile/native run. Strict checkpoint/driver next. Parent 45710d1b23f8c4173eea6ba062398d30e8d526fd.

- 2026-12-06 J03 strict current-recipe schema3 and three-cut driver written; 18 named malformed controls per cut, actual active force and canonical native vector readback. No compile/native run; evaluator and regression/preflight next. Parent d51952637b991c74ef9a4379ead3ede478f8f36a.

- 2026-12-06 J03 detailed scalar instrumentation and separate evaluator written; exact C1 summary and native per-step/transaction/checkpoint/ledger predicates, no execution. Regression/preflight next. Parent 7462f02faca5a30ab27876d3a2832c91e50e2aa4.

- 2026-12-06 J03 frozen regression/preflight activated within original 8 runner-min cap; exact reference, detailed scalar, original archives and native no-option guard, no J03 treatment. Parent c8fdbf363a11f824112500eeb4d55f3bf983cb3c.

- 2026-12-06 J03 preflight CI47653255082/job146093827736 success: exact C1 detail and archive, 6480 no-option steps, J02 archived verdict exact and frozen C/D/E/F/J regressions. Native contrast activated at original cap 15 runner-min; no J03 treatment result yet. Parent e1f48bb3d594cd172c912f7ebdd20260fcee89f5.

- 2026-12-06 J03 CI47657951329/job146108650626 C1-C7 true, 22+22 exact replay, 265.00/261.89s peak133920KiB, evaluator11.48s/140060KiB; 1188 negative controls rejected. Indexed archive 889 chunks/89 files copied; J03a offline integrity preregistered and activated, <=3 free runner-min. T.01/GT open. Parent 7e312c3715e2c150a42effc6201843f866f23af2.

- 2026-12-06 J03a CI47662537668/job146123096096 exact 127806312 bytes/22 rows/1188 negatives, original full C1-C7 verdict equal; 2.00s/94116KiB, evaluator6.95s/140304KiB, both caps pass. Restricted remodeling accepted. Joint viability audit next; T.01/GT open, C waits. Parent ba4422ee194b1e845ed608734e26bf67f8eb0704.

- 2026-12-06 joint viability audit complete, T.01 OPEN: inherited wear=False, J03 checkpoint fixed B uptake/A basal; terminal viability and positive sensing unresolved. Reuse prior V01/D09 laws. J04-R01 exact scalar feasibility preregistered, B independent J05 static screen ready, C waits. No execution. Parent c9733c0c20ebe0276a91345175700b0514dee5a2.

- 2026-12-06 J04-R01 direct scalar model, frozen D09 independent delta/DFS comparison and bounded replay CI activated; J05 passive sensing static screen complete, prospective sizing next. No native evidence. Parent 78982c6ff0ee9d7dfab570a47f33fe2c14441a95.

- 2026-12-06 J04-R01 CI47666116815/job146134349492 C1–C5 pass, 8+8 exact replay, .07/.07s peak15256KiB; wear terminal round9 vs paid round7, five donor units remain; reversible depletion/remote and finite competition controls pass. 49801 bytes compressed copy retained, stored verification pending. Native transfer screen next; J05 sizing independent. Parent e5fb124eb25cb1f6a6bc18cc7577d17b9172e90d.

- 2026-12-06 J04 native transfer screen selects conditional settled .56 post-remodel donor exchange with explicit environmental ledger, no body reset. J05-R01 frozen archived ray and J04 coasting sizing plus R01 exact archive verification preregistered/activated, <=3 free runner-min. No new native execution. Parent 945c36565fcfc654cafc4b31048a225c1d9d36c6.

- 2026-12-06 J05-R01 CI47666616110/job146135930649 C1–C4 true, J04-R01 archive exact, 682 ray observations match (360 in range/230 over/92 absent), both coasting witnesses pass; raw/replay3.70/3.66s peak95584KiB, verify3.75s/94184KiB. Raw 158241 bytes copied, stored verification pending. J04/J05 independent native protocols frozen (aggregate16 free runner-min, no dispatch). Parent eed725255fbdd20d442cd0d2187512c0b6584fab.

- 2026-12-06 J04 D09 scalar recurrence and native continuation/checkpoint adapter written; J05 reserved phase coverage diagnostic and shared offline compile/archive/reference preflight activated, <=3 free runner-min within aggregate planning cap. No native execution, driver/evaluators pending. Parent bc07e6e963c3400f881bdef0e361fbf1217bc1ff.

- 2026-12-06 CI47668474067/job146141793676 completed: archive/compile guards pass, J04 six scalar cases exact (terminal round8, 68 donor remain), J05 coverage FALSE (32/32 positive before growth). Preserve original negative; J05-R02 prospective coverage correction frozen, no threshold changes, no native treatment. Reference2.85s/139196KiB, sensor .02s/17176KiB, verify2.46s/94248KiB. Parent ccd84fbeb49729250dbaf43e35c3eacaeeb49852.

- 2026-12-06 J05-R02 paired sensing driver and separate evaluator written, frozen J03, exact non-observation state hashes and fresh cut/negatives; no compile/native run. J04 driver/evaluator next. Parent eee9b422883ca85773b8d8ed0785f199feb4417d.

- 2026-12-06 J04 continuation driver and independent physical/ledger evaluator written, two fresh cuts and 15 malformed controls; both native drivers complete, full preflight/dispatch next. No native execution. Parent e9dd26f0dc1044f2c54976f709ed3b1e4bc11fc3.

- 2026-12-06 J04 and J05-R02 separate frozen native workflows activated, individual full source/archive/compile guards precede treatment, 7 free runner-min each, original process caps. No result yet. Parent 898b08cf3d5b5dda0020936efac13354f8f4d4e0.

- 2026-12-06 J04 CI47669066476 exit128 shallow metadata before treatment; J05-R02 CI47669066530 exact 8+8 native replay, C1/C3/C4/C5 true, C2 false and evaluator347964KiB exceeds256MiB. Copied 47540787 bytes compressed in 39 files, hash verification pending. J04-R02 single-fetch retry activated; J05-R03 preregistered offline phase/streaming correction. Parent 2212c80258553b189792813006ba88673cd6953c.

- 2026-12-06 J05-R03 strict archive reconstruction and phase-correct streaming evaluator activated, no new native sensing run, original scientific/operational failures unchanged. J04-R02 parallel retry review pending. Parent a86b36a449f6c23de267fc0b82931df5095bba27.

- 2026-12-06 J05-R03 CI47671175120/job146150399573 C1–C6 pass, original initial sensor phase mismatch confirmed in 8/8, no further mismatches, evaluator14.92s/190608KiB, exact 47540787-byte R02 archive verified. Restricted sensing accepted, original R02 failures retained. J04-R02 CI47671051366/job146149999527 exit1 broad diff on 44 new protocols/evidence files, no native observation. R03 exact relevant input guards activated, treatment unchanged. Parent 5324ae31dd0e4ad93e2017990e3e22dd2c6ab0bf.


- 2026-12-06 J04-R03 CI47671391147/job146151096838 C1–C6 pass, six exact replay rows 22771475 bytes SHA e5b2b9635ab58e939ea29618567fcc460ae8301ff292cd4d1104956f3e2cfbd3, raw84.41s/182348KiB replay84.81s/182364KiB evaluator5.98s/141432KiB. Terminal round8 both dt, no-wear and remote renewal controls pass. Copied 109 log chunks in 11 files; J04a strict offline verifier activated. Parent e82d17f748015bd171842fed7098ff6c925c493c.


- 2026-12-06 J04a CI47681296347/job146182715552 exact 22771475 bytes/6 rows/180 negatives; .54s/56000KiB, unchanged evaluator6.03s/143700KiB, exact original verdict and caps pass. Joint compatibility audit OPEN: J03/J04 fixture-specific bindings, J05 not active during wear continuation; common runtime gap. K01 static extraction screen complete, preregistration next. No native job or scope change. Parent 90ff8da75db116c3707e11ec01292e701a19260f.


- 2026-12-06 K01 preregistered on 29d5c57bcf0c3938032ebf6f6259bfd6a5d72d8e: legacy, order-reversing renamed and reserved bent competitor, 18 full+12 prefix+2 sensor-off trajectories, original tolerances, explicit one-scene phase boundary, archive/replay/checkpoint controls, bounded free reference/native batches. No implementation, execution or empirical result. C1 reference implementation next.


- 2026-12-06 K01 independent reference/manifest and guarded archive verification workflow written, C1 CI activated, one free <=3min runner. Original scalar/geometry/closure comparisons and 32 input rows planned; no new native observations. Parent acf00140bfaba45363043b837d49ffd7ab3dd7d8.


- 2026-12-06 K01 CI47686576687/job146199345932 original reference failed at config_for inverse-ID assertion; J03/J04/J05 archives and original verdicts exact. K01-R01 typed ID-slot rename, schema/donor/priority checks and surfaced timing, original config/criteria frozen. Free <=3min retry activated. No native execution. Parent 63b3d7d0fd97d0003ef181fcfb0b27c8c8b633dd.


- 2026-12-06 K01-R01 CI47686782184/job146199990927 C1_PASS=true, 32 input rows, 18 prefix references, original scalar22 and three historical verdicts exact, 5.74s/46644KiB. Stored 4 chunks, exact archive and scalar replay K01a activated, one free <=3min job. No native observations. Parent e52ff45b6c783535a800664bff27a8ff8c3345d7.


- 2026-12-06 K01a CI47687055153/job146200848843 exact stored manifest/oracle and unchanged reference replay, 32/18/18 rows, .05s/18760KiB and5.71s/46612KiB; C1 accepted. Isolated data-bound initial Scene and bindings implemented, no native run. Next transaction layer. Parent 776a0ebc11fbf037debc6d0ed6a8238eefe84e9b.


- 2026-12-06 K01 data-bound fracture/repair, growth and latch candidate transactions written with conservative native/ledger guards. Static code only, no native observation. Next continuous driver and strict persistence. Parent 42ebeab74668847c8f9e0cf58434d16dabbd9de6.


- 2026-12-06 K01 continuous driver and explicit operation contract written, pre-debit/pre-reaction observations, signed work, carrier-only staged exchange, phase wear and balance. No native execution. Strict persistence next. Parent cdfc93874f9508c6a584d0b9aac8b84b6ac53362.


- 2026-12-06 K01 schema5 checkpoint source written, current-model native vector restore and ordered motion/round/topology/boundary witness validation without mechanical replay. No execution. Evaluator, negative matrix and fresh-process harness next. Parent 71598d52104d226c4e396a4ec69f4510aa6c071f.


- 2026-12-06 K01 bounded historical native technical preflight source and workflow activated, 32 input contracts, one legacy .001s full trajectory, scalar comparator and fresh 3-cut restore with negatives; <=3min free job, no native observations yet. Parent 467f1bd2f71d4c4ce7ff7b1f008bfbfeddca1c45.


- 2026-12-06 K01 preflight CI47697708783/job146234402413: raw800/800, 3.04s/69900KiB, comparator .71s/21428KiB, pass; first restore failed with port loop shadowing native record. R01 exact raw SHA and unchanged fresh restore controls activated; AGENTS closing rule updated. Parent 8c395c50a9678a68548d19ea6e9dc0edfb82cda3.


- 2026-12-06 K01 preflight R01 CI47704359971/job146255376776 success; original raw SHA exact, 800 steps, 32 valid/14 invalid inputs, 4 dynamic rejections, 3 fresh exact restore suffixes and67 malformed checkpoints rejected. Raw1.56s/69676KiB, max RAM73036KiB; restricted technical acceptance. Full harness contract recorded, evaluator and archive sizing pending; no full dispatch. Parent 5bc8cee6da4c0f0efe992798192e8dc28fb7f230.


- 2026-12-06 K01 full offline physical comparator written for frozen variants/dt/controls, analytic geometry, ledger, D09 closure, sensor pair, signed balances. Source only, no native execution; streaming harness and C4/C5/cross-variant comparison next. Parent 9a3c154db5841c7e174c4c2d25df2189ff536282.


- 2026-12-06 K01 streaming runner and independent C4/replay evaluator, deterministic archive packer and legacy-only regression/sizing workflow activated (<=3min free job). Reserved comparator member order aligned with declared input, no physical changes. No new native result. Parent add4ca6c4af5fe7456e95ef3d0611b9eef665a90.


- 2026-12-06 K01 sizing CI47705217980/job146258110179 failed before install/native execution, git bad object guard base. R01 fetch exact base and retain unchanged guard; same budget and criteria. Parent 4ed1f4ff57df8cb151bf5c4c256f153e7a2df856.


- 2026-12-06 K01 sizing R01 CI47705291426/job146258345811 success, exact legacy trace/replay, generalized C2/C3 and C4 restricted pass, terminal8, 3 cuts/67 negatives. 13223626 raw bytes/394535 gzip bytes; seven chunks copied; stored SHA/member/evaluator verification activated. No reserved dynamics. Parent d3f33b8e15b1ff510935a2bb74e280d4e758dafd.


- 2026-12-06 K01 stored sizing CI47705556292/job146259168638 exact gzip and nine files, unchanged comparator. Cross-variant comparator source and full frozen 32-row campaign activated, three free <=12min jobs, aggregate36min, no new native observation yet. Parent 2d6b049283112f5f271e7eae8bd99bcf88090bcb.


- 2026-12-06 K01 full campaign CI47706460702 all3 jobs success; {"rows":32,"steps":34080,"cuts":72,"negatives":1592,"raw_bytes":555030940,"gzip_bytes":15491520,"chunks":259,"files":240}; C2/C3/C4/replay pass, indexes/verdicts recorded, archive transfer and cross-variant audit pending. Parent 4335818dded07b267cb333cdac720060929b089f.


- 2026-12-06 K01 legacy archive copied 98/98 indexed chunks; stored SHA verification pending. Parent 414eabbbcd6ff29d44a4f0bb9297c34b0b99a581.


- 2026-12-06 K01 renamed archive copied 81/81 indexed chunks; stored SHA verification pending. Parent 67bb7e9a990096e502797309176ee613791baf71.


- 2026-12-06 K01 bent-competitor archive copied 80/80 indexed chunks; stored SHA verification pending. Parent f2157191af80c2f5d1c8656289439b63bde79461.


- 2026-12-06 K01 full archives 259/259 chunks copied, 15491520 gzip bytes, 240 raw files. Clean-checkout SHA, unchanged physical verdict and 20 mapped pair comparison activated (one offline <=3min job). No native rerun. Parent a1e611b731bc08b8a20464f2f4d779be5517b7f3.


- 2026-12-06 K01 stored verification: CI47708090658/job146267148330 failed checkout exit128; R01 CI47710075733/job146273456425 verified all 240 raw files, original archive hashes and all 32 physical rows/3 exact verdicts; cross comparator timeout exit124 at 60s, incomplete C5, not physical rejection. R02 preregistered unchanged full verification, cross cap180s/job5min/256MiB, old resource failure retained per D004. No native rerun. Parent c91d16f4ff0d96f58f493d3494727f1e9923496d.


- 2026-12-06 K01 stored R02 CI47717596173/job146297445283 success; 240 raw hashes, 3 exact physics verdicts, 20/20 mapped pairs; cross38.62s/18532KiB, old timeout preserved. C5 accepted within D004 successor, joint T.01 audit next. Parent 27ceea22c92e30659e60bfde997f9fe7db2dd50e.


- 2026-12-06 T.01 same-author joint audit accepted restricted common native runtime (K01 C1–C5, all required prior evidence/dispositions). Explicit unsupported operations, PC-domain and product gaps retained; GT open. A/B released; C ready for T.02 full contract preregistration. No new native execution. Parent f90cea7f90ca80bd2539f479b5dc1cd6f4226d12.


- 2026-12-06 T.02 full contract screen and B01 preregistration: strict explicit graph/capability adapter to unchanged K01, 14 frozen rows incl new 4-member line competitor and matched E3 reserve, baseline/direct, fixed/ungrown/wear controls. Independent C1 feasibility before adapter, no native run. Parent 73e674a2c94c8a142cb27ce6c8803f2acd84ab21.


- 2026-12-06 B01 reference source implemented: frozen K01 manifest/oracle and independent J03/D09 equations, explicit literal descriptions, line geometry/ray and E3 competitor recurrence, exact reference replay. Guarded free <=3min CI activated; no native/adapter execution. Parent 0e41455c90f7375ccb6c151d95ead978929d0f33.


- 2026-12-06 B01 scalar CI47718479881/job146300279789 C1 14/14 and exact replay, raw2.97s/30600KiB; literal manifest/oracle copied, clean-checkout verification activated. No native observations. Parent 0fcbc120d660a4f7e71dc6ae2b6a5c91169192b8.


- 2026-12-06 B01 stored reference CI47718696382/job146300965167 exact manifest/oracle and replay, C1 accepted; source-only explicit constructor written, K01 unchanged. C2 preflight next; no native observation. Parent b31878d0f06a8aeb3e06748e931388410c22b822.


- 2026-12-06 B01 C2 bounded initial preflight source activated: 14 exact mappings and actual native initial readback, 23 reject before compile, exact replay, zero steps, <=3min free job. Parent 9615b0eb32186c3a542151244c1824241905697d.


- 2026-12-06 B01 C2 CI47719643805/job146304040335 14/14 initial mapping/native readback, 23/23 before-compile negatives, exact replay, .31s/.30s; dynamic runner source written, no steps. Parent d3200dab915a6d9d6bdc6e135dbb7168f17bf4c3.


- 2026-12-06 B01 dynamic evaluator source adapted from K01 with actual line geometry and E3 integer ledger, persistence/refinement checks and historical-only sizing preregistration. No dispatch. Parent f912f802900d7d35dba20a70afef9f88c2e1020d.


- 2026-12-06 B01 historical sizing workflow activated, frozen sources and rows0/1 only, <=12min free runner, unchanged physics and persistence thresholds. Parent aa3e6281aa81b8ef73cd0b911269ae64646ce433.


- 2026-12-06 B01 historical CI47720256184/job146306024668 C3/C4 historical-only pass; direct/adapter exact, 1600 steps, 6 cuts, 134 corruption negatives, raw22.63s. All 14 archive chunks copied; clean readback activated. Parent 9166538071d05107ab4b9a4972614f6f2f81d4aa.


- 2026-12-06 B01 historical stored CI47720953541/job146308248695 archive/18 members/physics exact; full 14-row matrix activated on two independent dt runners with unchanged 24min aggregate cap. Parent 7175834caaaaf96099a25dfc90d295f8b5a4e520.


- 2026-12-06 B01 full CI47721239356 both jobs pass, 14 rows/15360 steps/34 cuts/754 checkpoint negatives per pass, exact replay/direct pairs, all refinement ratios ~.5, cost pass. Both indexes/verdicts and 42 coarse chunks copied, 76 fine pending. Parent 6d98c11fc601d2419f5500f1eadc3b33b4a63a13.


- 2026-12-06 B01 full archive transfer complete: 76 fine +42 coarse chunks, exact indexed stored lengths, 110 indexed raw members. Clean-checkout offline archive/physics/refinement verifier activated, one free <=5min job; no native rerun. Parent dae678d494b1f9abb1424ba80e585830649c4fa5.

- 2026-12-06 B01 stored CI47723013033/job146314776871 success: 110 exact members, 2 original physical verdicts, 7 refinement pairs, original C4 coverage; max8.05s/31356KiB. B01 C1–C5 accepted restrictedly. T.02 scope audit identifies fixed active-core profile; active-diversity screen next, no native jobs. Parent 14f2465b5ea82fe72c3039d286ce13159ee968e9.

- 2026-12-06 T02 active-diversity static screen: V01a relay/link interpreter already called by K01; select matched B01 line geometry with BP→BC(relay)→N1(converter), same material and unchanged mobile A. Explicit core/latch constraints remain, no native/scalar execution, C01 preregistration next. AGENTS protocol already current. Parent a0686e8b664a096d220a6262241c5ef443d8b062.

- 2026-12-06 T02-C01 preregistered: 16 matched direct/relay rows, 32 cuts, 800 checkpoint negatives and 56 dynamic negatives planned per pass, original tolerances, independent frozen B recurrence/A feasibility and finite closure, free staged budget. No scalar or native execution. Parent 1acef0593355083888318b9357a7e919527cee57.

- 2026-12-06 C01 independent reference source and guarded <=3min free scalar workflow activated; 16 frozen cases, exact archive/direct comparisons, A reach and relay carryover predictions. No execution result or native observations yet. Parent c0ccfc8575a90579ed403fea104fa14010ad0f51.

- 2026-12-06 C01 scalar CI47725330231/job146322181564 success; 16/16, raw5.17s/36924KiB replay5.26s/36464KiB, exact replay, four archive chunks copied (3389+26056 gzip bytes), stored SHA/replay verification activated. No native work. Parent e8008ed129780d9f8097bc90f9a5b68661df41f6.

- 2026-12-06 C01 stored CI47725601093/job146323036166 success, both hashes and exact replay; archive .02s/19596KiB, replay4.27s/37200KiB. C1 accepted; isolated constructor/bindings adapted and four K01 source files copied unchanged, C2 preflight next, no native execution. Parent 8bd7202a76fa840cbd15d55ac65d55c0b410d61d.

- 2026-12-06 C01 C2 zero-step preflight implemented and activated: 16 native initial cases, 8 historical direct initial pairs separate process, 29 invalid controls before compile, frozen source diff/byte guard, <=3min free job. No execution result yet. Parent fa73b383fd91d7d38eb9588ce161525b36fa08c2.

- 2026-12-06 C01 C2 initial CI47726486141/job146325842027 failed before successor compile on stationary line profile; legacy compiler order BC,BP differs from spatial order. R01 isolated constructor/bindings correction, role-based bypass/cycle mutations; original criteria and free job cap unchanged; no native dynamics. Parent 24c4e659c06757f0f4184a2d5c2709c80fcea491.

- 2026-12-06 C01 C2 R01 CI47726763164/job146326728032 success; 16/16 initial, 8 historical pairs, 29 negative before compile, exact replay .39s/.39s, zero steps. Dynamic runner source with original +3 rehashed B checkpoint mutations, no dynamic dispatch; independent evaluator next. Parent 40aac9291db8b106ce42d1d5c91984220dafb186.

- 2026-12-06 C01 independent C3/C4 evaluator source adapted, archived historical comparison, exact per-round role/stock/ops and eight refinement pairs; no native dispatch. Historical-only sizing workflow next. Parent c678d976a7c0f48d7d12eebf7d0db513908f5b6e.

- 2026-12-06 C01 historical direct-only sizing workflow activated; row0 .001, 800 steps/pass, 3 cuts/76 checkpoint negatives/4 dynamic negatives, historical archive comparison, original physics/caps, no reserved relay dynamics. Parent 8a37056d02515ce402aafa2cfc7d2eb8ad6cdece.

- 2026-12-06 C01 historical sizing CI47727998433/job146330612474 failed source guard before Python/native execution, commit file list confirms added preregistration only in guarded paths. R01 guard base corrected; original scope/criteria/caps unchanged, failure retained. Parent 4143834c097d0eadf5224c7233606e2d64c77b5a.

- 2026-12-06 C01 historical R01 CI47728270163/job146331471549 success; 800 steps, 3 cuts,76 negatives, exact replay and historical comparison, raw11.62s/replay11.68s; seven chunks (399008 bytes) stored, offline readback activated. No relay dynamics. Parent 8d257e3ed56e170fc0a6d2545f1243648c4b6fcf.

- 2026-12-06 C01 historical stored CI47729024395/job146333837501 success, 9 members/7 chunks and unchanged physical exact; archive .05s/23384KiB, physics .66s/25220KiB. Historical sizing accepted; full two-dt 16-row jobs activated (<=24min aggregate), no full result yet. Parent ee8ceb1d29ffc32e0b35a80f14b1de3a0545073c.

- 2026-12-06 C01 full CI47729714882 both jobs observed in progress; offline full archive verifier prepared without changing frozen runner/evaluator. AGENTS Chat Monitor already current. No full result. Parent 27278a518ac421febe9043e15c2940389d6b9410.

- 2026-12-06 C01 full CI47729714882 both jobs completed all raw/replay rows and per-row checks, failed matched projection at first reaction (coarse20/fine40). Original logs retained; no full verdict or archive. R01 prospective empty-dict projection correction plus diagnostic gate and raw archive before physics; original runtime/criteria unchanged. Parent fe598427caec9f1d8f4b3b2455b75809341cc942.

- 2026-12-06 C01 full R01 CI47730207772 both jobs success; diagnostic isolates nonphysical link-list shape, 16/16 physical,8 matched/8 historical,32 cuts/800 negatives,56 dynamic controls, exact replay, refinement ratios <=.75. Coarse44 chunks stored, fine80 pending. No final C3–C5 acceptance. Parent 3d41e91637b1870d20b9bdf2b19cf71d80e82629.

- 2026-12-06 C01 full fine80 chunks validated against CI index and stored in 15ce03ae35414a22c60408d37800f05f93b2e407; initial single-request transport failure left HEAD unchanged, eight tree batches composed into one commit. Full 124-chunk/112-member offline readback activated. No final acceptance.


- 2026-12-06 C01 full stored CI47732721090/job146345561308 success; 124 exact chunks/112 members, both physical verdicts exact, original C4 coverage and eight refinement pairs pass. Max13.35s/35824KiB; C1–C5 accepted restrictedly. T.02 scope audit next. No native rerun. Parent b7d1d8ede31ebd15544e5628a5ffd2e77e747183.


- 2026-12-07 T.02 final same-author scope audit: restricted acceptance of data-defined construction/operation profiles after A01/B01/C01 evidence; explicit non-superset C01 domain and mobile-core diversity/product/PC gaps retained. T.03 library screen next; GT open. No new native execution. Parent 38ed4081a362956528d5974522208c43590c9a87.


- 2026-12-07 T.03 library screen complete: static inspection of manifests, constructors, pins and accepted evidence; select literal catalog plus profile-isolated dispatch, preserve historical controls and limits. Expected 30 source rows/28 entries pending exact validation. No native run. AGENTS closing rule current. Parent 7b23e40270eed839c892b58610ae0b7c1bcefb15.


- 2026-12-07 T03-A01 preregistration C1–C4. Previous write request rejected; HEAD unchanged before normal commit. 30 source rows, 28 expected entries, 23 negatives, four dynamic cases, 4080 steps/pass. No execution. Parent 5f2c954a4eb8825f849c6169d35c381e2bc1f21a.


- 2026-12-07 T03-A01 C1 implementation: literal catalog extraction, separate provenance, independent row verifier and deterministic replay workflow activated; exact archive transport specified in workflow. No result or native run yet. Parent 0117dcb0bd501cccde8f4cc52fd500cfaf5ab6c4.


- 2026-12-07 T03-A01 C1 CI47894801762/job146894353032 success; 30 source rows/28 entries, two exact extraction passes, independent verifier .07s/17956KiB; eight archive chunks transferred, clean stored verification activated. No native work. Parent 3046acc95fab99d6e2c8dde7f682af2595c51df9.


- 2026-12-07 T03-A01 C1 stored CI47895737510/job146897665479 success; two exact compressed/raw archives and original 30-row/28-entry verdict, archive .02s/16220KiB, verifier .05s/17976KiB. C1 accepted, C2 implementation next. No native work. Parent 4715ca7368d1f1cd44eceb2ff3ebe0967cbbed98.


- 2026-12-07 T03-A01 C2 source unit: catalog admission/list/inspect, isolated profile initialization and direct baseline workers implemented. Evaluator/23 controls and staged workflow next; no execution. Parent 3907ee667ac34dea37994bbcec4267da8f606070.


- 2026-12-07 T03-A01 C2 evaluator: original scalar readback adapted, 23 negatives, 28 entries per baseline/catalog/replay, exact historical initial member comparison and staged runtime with no results. Workflow activated; no result yet. Parent fb6ce9aca3d46fe248574e284e294b9bd278c7d7.


- 2026-12-07 T03-A01 C2 CI47898312182/job146906754946 success; 84 initializations, 28 entries/30 source rows, 23 negatives, exact baseline/replay, archived comparison pass, max6.17s/61244KiB. Four archives/29 chunks transferred, clean readback activated. Zero native steps. Parent d01068762b847570cbe1516d363c0e9da0017d9e.


- 2026-12-07 T03-A01 C2 stored CI47899018901/job146909231991 success; four exact archives, original full verdict byte-identical, 23 rejection reasons and 30 historical comparisons retained. Offline comparison .58s/33024KiB. C2 accepted, C3 next. Parent 65d13d3f6bae219c7c5ebf36fb25bb8a43337b8a.


- 2026-12-07 T03-A01 C3 source: static fixed-case check, unchanged native trajectory/restore adapters and lossless trace instrumentation. 4080 steps/pass and 1140 suffix steps; manifest guard/evaluator/runner pending. No C3 native steps. Parent 73a9dd651dd0d711910491cdde47eef186aece89.


- 2026-12-07 T03-A01 C3 evaluator and sequential profile workflow activated: 4080 steps/pass, 1140 suffix, 22 checkpoint negatives, full exact comparisons and deduplicated lossless evidence. Run timeout aligned prospectively to 300s, restore 60s, no new physical laws. Results pending. Parent b7329c8db4305026283474dcbc670ba2a4138e52.


- 2026-12-07 C3 activation diagnostic: exact commit 229f3315fddd77a7bfd9684d8a8adb2af35cfe8b contains workflow, but repository runs, commit push runs and combined status show no execution. Cause not established; workflow listing endpoint unavailable. One normal retry with full evaluator/entrypoint source guard and previously used explicit matrix include syntax, identical cases/commands/budgets, no permissions change. No C3 results. Check run and duplicates before acceptance.


- 2026-12-07 C3 activation retry also absent from commit push runs. Replaced matrix orchestration with one explicit B01 job using the previously successful C2 single-job structure, same frozen evaluator, native commands, thresholds and per-profile 12-minute cap. C01 not triggered until B01 reviewed. Root cause unconfirmed; no scientific result or permissions changes. Parent 2b3843b5bb7f1a2eaac97793f20a8c9dea46b69b.


- 2026-12-07 C3 activation diagnosis: both matrix pushes had zero runs; explicit B01 push registered CI47900843049 after 8s, observed queued. Historical matrix successful, official status no incident Dec 7; exact provider cause unconfirmed. No new dispatch, no criteria changes. See evidence/T03-A01-C3-activation-diagnostic.md. Parent 90230542eb832270779bc5a745a6f59431e90d5c.


- 2026-12-07 C3 B01 CI47900843049/job146919924785 success: exact baseline/catalog/replay and two restores, 11 negatives, 6210 steps including suffix, max69252KiB. 14 indexed chunks transferred; clean readback pending. C01 single-profile activation next, no criterion changes. Parent fa9cf8d9ad5d3c639f7ad87337e2f7a5b66ae43c.


- 2026-12-07 C3 C01 CI47905501962/job146928816812 success: exact baseline/catalog/replay and two restores, 11 negatives, 7170 steps. Both profiles 13380 steps, 22 negatives, 30 chunks transferred. Clean exact archive/alias/verdict verification activated, C3/C4 pending. Parent 1a58b323533827eb6995897a66311d04460f5f90.


- 2026-12-07 C3/C4 stored CI47905941404/job146930352591 success: both archives and original verdicts exact, 26 members/30 chunks, 22 negatives and all aliases verified. B01 .42s/66704KiB, C01 .47s/85752KiB; 153s aggregate successful job wall time, all caps met. C1-C4 accepted; T03 restricted final audit ready. Parent 65c2084c1f5c2c4bc6860f68354f09e7869aecb7.


- 2026-12-07 T03 final audit: C1–C4 accepted restricted executable scene library, 28 identities not 28 morphologies; no standalone individual or interactive agent API, no arbitrary cut/PC claim. D003 O1–O10 gaps retained. T04 candidate/reference screen unblocked, prioritize body/scene separation and causal persistent candidate; no native work or integration. Same-author audit. Parent 704927289740e68a7b87d477e3226e541169052d.


- 2026-12-07 T04 candidate screen completed: F/P, G07/G08, D09, V01/V02, F01, K01/B01/T03 and upstream MuJoCo/Composer references compared. Construction currently debits four quanta and forces initial cmd1. Select explicit body/scene separation and command/no-command successor before active-core generalization. No execution/dependency changes, protocol next. Parent e1b70f1a5b258c8096b89addca09ed4532141b3f.


- 2026-12-07 T04-A01 prospective protocol frozen: four B01 rows2/4/9/11, 4080 steps/pass, no-command .06s prefixes, 20 C1 negatives, exact baseline/replay, independent ledger and observation controls, versioned persistence boundary. 12960 trajectory steps planned, no execution. C1 source next; arbitrary placement/restore not claimed. Parent 9399fcf25213c1c2406b2bbaee68ec8e0b0a96b1.


- 2026-12-07 T04-A01 C1 contract source implemented, no native steps or acceptance. Independent exact mapping/rename/alias and 20 negative controls next. Parent 8c0843a24c7949fd962e93713d59bd1ae58db76b.


- 2026-12-07 T04-A01 C1 evaluator and isolated preflight workflow activated; four original and four renamed mappings, 20 negative requests per pass, exact replay and archive, zero native steps planned. Results pending. Parent 5d0294b576faabb8612590acea329345a1c4b126.


- 2026-12-07 T04-A01 C1 CI47909315118/job146942156220 success; four original/four renamed mappings, 20 negatives, exact replay, zero allocations/steps; 3.43/3.45s and max55724KiB. Seven archive chunks transferred; clean stored verification activated. Parent 2168cabffa87ad56af6fd7586dee37191a202d6d.


- 2026-12-08 T04-A01 C1 stored CI47913695649/job146957686974 success (run Dec 7 UTC), seven chunks and exact canonical records verified; .03s/18704KiB. C1 accepted, C2 source ready. No native steps. Parent dc24fe789b73194b6b0c68d9beb7557003900f8f.


- 2026-12-08 T04-A01 C2 minimal successor source implemented using inherited frozen K01 dynamics and B01 contract projection, no legacy Joint constructor call; pure command guard, neutral initialization and copy-only observation. Static only; evaluator and guarded workflow next. Parent d9ceebb7482d8e5dfdb6e5d176bc2a6413dfe49e.


- 2026-12-08 T04-A01 C2 evaluator and isolated workflow activated: four neutral/paid baseline comparisons, 37 native rejections and two synthetic pure guards per pass, one step late setup, original caps and exact replay. No result or acceptance. Parent 2c7764fa81e0a02bdaf8739beb6e3bb079231bb1.


- 2026-12-08 T04-A01 C2 initial CI48071817906/job147496343890 failed exact legacy paid comparison on first row. Static source shows historical choose returns float while successor stored int. R01 stores admitted command as float internally, exact evaluator expectation and first-difference diagnostic; unchanged integer input guard, physics and original caps. Initial failure retained, no C2 acceptance. Parent 2827b10ea28c003abd3773b3b8d234fe16d99a16.


- 2026-12-08 T04-A01 C2 R01 CI48073234464/job147501339000 success; 4/4 neutral/paid, 4 zero, 37 native/2 pure rejections per pass, exact replay; 1.43s each, max62808KiB, one setup step/pass. Eleven chunks transferred; clean stored verification activated. Initial failed run retained, at least one additional setup step. Parent eafeaebffeb28eda01caacdf00827599c2d01b41.


- 2026-12-08 T04-A01 C2 stored CI48073695062/job147502941536 success; eleven chunks, exact original verdict and controls verified, .07s/25464KiB. C2 accepted, C3 source ready. No new native steps. Parent 9c2aabf614859d55f72934ffd5702cf6ead7b32b.


- 2026-12-08 T04-A01 C3 source: bounded public observation/command/single-step callbacks, separate private instrumentation, direct historical Joint and successor workers, explicit command or absence, horizon rejection, canonical streaming trajectory files and member hashes. Static only; independent physical evaluator and guarded first dt workflow next. Parent 0646053e7bc5e78cffad4884291d07d91e1e9ddc.


- 2026-12-08 C3 offline no-command evaluator source: independent local contact/transport/intake/conversion/basal/repair ledger, material inventory, scalar kinetic/elastic/chemical balance, zero motor and three physiology rounds. Reuses historical tolerance; no run or acceptance. Historical B01 evaluator/orchestration/archive next. Parent 581b82645dc626c7c4f1ac5cc95fe321de3b56fa.

- 2026-12-08 D006 approved by user: operational batching by functional capability, automate unchanged checks/archives, prioritize persistent unscripted candidate, active diversity, integral viability and product. D003/GT and frozen C3 gates unchanged; no native execution. Parent 0734b1eee18ad60c1bab04f13116e8040b15051c.

- 2026-12-08 D006 grouped C3 evaluator completion and activation: frozen B01 physical oracle replay and archived semantic verdict, exact paid/absent/zero/replay streams, bounded horizon negatives, independent no-command post-reaction/connector ledgers, byte-checked lossless aliases, reusable packer and readback source. Coarse 4320 steps planned; fine 8640 waits. No result. Parent 91acb5e9b8edcf06a5f34da16f3f7c051b743f71.

- 2026-12-08 C3 coarse CI48082230537/job147533093723 success; 4320 steps, paid and no-command exact replay, 3 basal rounds both owners, eight horizon rejects, residual 1.892816192139435e-05 J; modes 2.76/2.70/2.68/.97s, compare 1.88s, pack .15s, max64952KiB. Ten chunks/25 members transferred, clean stored verification activated. Fine waits. Parent 71877235f6350841fc827d942ee9904546556ddb.

- 2026-12-08 C3 coarse clean CI48082568274/job147534269292 passed exact archive, aliases and original physical verdict; 1.96s/25932KiB. Coarse accepted; sequential fine dt=.0005 activation, 8640 planned steps; evaluator/native sources unchanged. Parent 5f05774ce1247e315bf0df5a3538632321840814.

- 2026-12-08 C3 fine CI48082958832/job147535653042 success; 8640 steps, paid and no-command exact replay, three basal rounds both owners, eight horizon rejects, residual 9.46321611472456e-06 J; modes 6.51/6.19/6.15/1.62s, compare 3.48s, pack .29s, max65188KiB. 19 chunks/25 members transferred, clean stored verification activated. Both native resolutions passed, C3 acceptance/C4 pending. Parent 6b03a2ab887dcab188e9a2a1660c87207abebd8e.

- 2026-12-08 C3 fine clean CI48084201691/job147540125115 success, 3.76s/25992KiB; both archived verdicts verified. C4 resource/persistence audit accepts T04-A01 restrictedly; versioned successor state contract frozen; T04-A02 preregistered fresh early-cut paid/absent/zero restore, 12 restores/48 negatives/8640 planned steps. No fresh restore executed, T04/GT open. Parent e7f3211cedcd0aa9ef627657e4fa5a21aeaf00c3.

- 2026-12-08 T04-A02 persistence implementation: strict namespace/schema/request/source/cursor binding, full early transaction witness, reaction/connector ledger checks without mechanical replay, exact current model/vector reconstruction/readback, actual Scene.advance counter and capture/restore/negative worker. Static only. Original A01 frozen. Evaluator and guarded coarse activation pending. Parent c29f142129c272b821f7d807104880cd011701ec.

- 2026-12-08 T04-A02 grouped evaluator and guarded coarse dispatch: strict 6 restores/24 negatives per dt, real old schema5 witness, native loader count, full byte exact suffix and final/horizon compare, original paid/no-command physical checks, content/suffix aliases and clean readback function. Expanded runtime fingerprints before run. Coarse 2880 steps, fine 5760 after acceptance. No native result. Parent c264da9f30aa2bee49398c4f317f602acbfb3d9e.

- 2026-12-09 A02 coarse CI48092817623/job147570764080 success (executed 2026-12-08): 1480 capture +1400 suffix steps, six exact fresh restores, zero loader advances, 24 negatives, original physical evaluators passed. Times capture4.19/restore4.95/negative5.21/compare2.75/pack.19s, max84404KiB. 12 chunks/43 members stored; clean readback activated. Fine waits. Parent 4587847378acd01d26be401740dfda4db8251bf3.

- 2026-12-09 A02 coarse clean CI48229047052/job148047919167 passed exact archive, aliases, suffixes and original evaluator; 4.25s/84864KiB. Coarse accepted; fine dt=.0005 activated under frozen protocol and unchanged persistence/worker/evaluator. 5760 planned steps; no fine result yet. Parent 3ab82ca6e97133c1fa7a08c0b99575a0a661865e.

- 2026-12-09 A02 fine CI48293189588/job148265700095 success, 5760 steps, six exact restores, 24 negatives, zero loader advances. Times 7.74/8.87/7.49/5.52/.35s, peak145688KiB. 22 chunks/43 members transferred; final readback activated. D007 user-approved reference program, B0 internal/external screen, B1.0 prospective 39600 steps, fixed minimal reference implementation next in independent line. Historical sources/evidence and D003 intact; GT open. Parent a4dc34646faa00d003e83d92c1832113ed77edab.

- 2026-12-09 A02 final clean CI48298170189/job148282992132 A02_STORED_PASS=true, 5.82s/145376KiB; A02 accepted restrictedly, historical sources and results frozen. D007 B1.0 implementation uses T01-C01 Scene and original reaction/build/validate; separate config, live fixed body, local observation, versioned checkpoint, CLI, independent analytic evaluator, replay/resume/negative controls. Coarse workflow activated (13200 planned steps). No reference simulation result. Parent 116d10d67862c1bad7abd65767d4104a4ab3088e.

- 2026-12-09 B1.0 coarse CI48298832527/job148285350637 passed: 13200 steps, four analytic cases, exact replay and fresh restore, ten negatives, residual zero J. 12 archive chunks/46 members transferred; clean stored verification activated, fine waits. Rust documentary screen: defer language/engine changes, profile own-code kernels when diverse workloads justify. Parent 0251875a794dbfb503987ec37d12c62e4d91093c.

- 2026-12-09 B1.0 coarse clean CI48301776585/job148295674330 B1_ARCHIVE_HASH_PASS=true and B1_STORED_PASS=true, .32s/29544KiB; exact complete original verdict and 46 members read back. Coarse accepted; fine activated, dt=.0005, 26400 planned steps, unchanged scientific source/protocol/criteria, expanded frozen guard. Parent ccdbebecefdf8498921cc171acc03aee1af29f17.

- 2026-12-09 B1.0 fine CI48301950548/job148296291425 passed: 26400 steps, four analytic cases identical metabolic outcomes to coarse, exact replay/fresh restore, ten negatives, residual zero J. 21 chunks/46 members transferred; clean stored verification activated. Both resolutions pass; B1.0 acceptance pending. Parent 32b00e78eeeef0e863758238b3e989f201afef74.

- 2026-12-09 B1.0 fine clean CI48332124156/job148403172736 B1_ARCHIVE_HASH_PASS=true, B1_STORED_PASS=true, B1_REFINEMENT_PASS=true; .58s/41488KiB fine readback, 480 exact reaction signatures across resolutions. Both archives verified, 39600 steps, two fresh restores, 20 negatives, restricted B1.0 accepted. B1.1 screened/preregistered: ideal local contact impulse, finite reserve, equal/opposite forces, external donor perturbation; keep baseline unchanged; active persistence gap explicit. No B1.1 execution. Parent ccabf7e764809a55af39c6417f4d41c217aa78c0.

- 2026-12-09 B1.1 grouped source and activation: ActiveBody reuses B1.0 fixed scene, bounded ideal native contact impulse, integer debit/fractional heat, explicit environment impulse, neutral regression, external command guard and active checkpoint rejection; interactive CLI and independent oracle/worker, indexed lossless archive. Coarse 24000 steps planned, fine 48000 waits. Static implementation only, no physical result. Parent 6ae50fe171aa66e077165d3652ce25531b8aa8e1.

- 2026-12-10 B1.1 coarse CI48333561699/job148408310406 (executed Dec 9) passed: 24000 steps, ten trajectories, seven invalid requests, exact frozen B1.0 neutral/zero and replay projections, analytic paid/denied/perturbation outcomes. Max energy residual 1.7763568394002505e-15J, momentum 5.551115123125783e-17Ns. 24 chunks/40 members transferred; clean stored verification activated before fine. Parent 3ac5a1c7de322ac21df99cc8448b66cd470b7cb9.

- 2026-12-10 B1.1 coarse clean CI48575009233/job149253016888 passed both archive hash checks, B1_STORED_PASS=true and B11_STORED_PASS=true; 1.67s/31356KiB. All stored aliases and original verdict reproduced, no new native execution. Coarse accepted restrictedly; fine dt=.0005 activated, 48000 planned steps, unchanged physical runtime/evaluator/protocol, expanded source guard. Parent 9397ae282fde5cf8890af74b8e0856776e1c185a.

- 2026-12-10 B1.1 fine CI48603317413/job149355316069 passed all frozen criteria, 48000 steps; 72000 combined, same terminal and admission outcomes, max energy residual 1.7763568394002505e-15J and momentum 5.551115123125783e-17Ns. 44 chunks/40 members transferred; clean fine readback and exact cross-resolution signature/admission check activated. Parent 1945737b5aecc0ab2f8f345a42d3fb7b092661a8.

- 2026-12-10 B1.1 final clean CI48604808547/job149360682407: archive hashes, original baseline/active verdicts and cross-dt signatures/events/terminal counts exact; 2.65s/53952KiB fine readback. No new native steps. B1.1 accepted restrictedly; B1.2 active persistence/maintenance next. Reconciled stale top-level STATE cursor/date/next_action and completion records. Parent 5a0b2d166a5472652e57f0c40e54ec8ebe2566fe.

- 2026-12-10 B1.2 component selection and preregistration: reuse strict native fixed loader and V01 wear/repair law with no new dependencies; 5 captures/10 restores per dt, 8210 planned steps, 12 negative probes per dt, exact frozen B1.1 prefixes and independent scalar balances. No implementation or execution. Parent a1b67eb8d4313ca214fdb7b6d65f4d24f7c98295.

- 2026-12-10 B1.2 runtime implementation: versioned settled state, temporary copied chemical projection for strict native loader, expanded ledger/receipt validation, optional reused V01 wear/repair law, interactive save/resume and fresh-process capture/restore/negative worker. Static only; independent evaluator and coarse activation next. Parent 353ba722c1dee33a594eb72421b7c9c19736486c.

- 2026-12-10 B1.2 grouped independent scalar oracle and activation: five captures, ten fresh restores, twelve zero-step negative controls, exact frozen B1.1 prefixes, lossless content-addressed archive, public standard free runner. Coarse 2735 planned; fine 5475 waits for stored acceptance. No native result. Parent 36033d6b7a6ffa2b999086d541b8b3f3a36fd8ea.

- 2026-12-10 B1.2 coarse CI48628375059/job149445244822: all frozen criteria passed, 2735 steps, ten fresh exact restores with zero loader advances, twelve negatives, exact predecessor prefixes, scalar wear/repair and energy balance. Terminal wear E0/x116/Q24/I0, wear-push E0/x117/Q18/I1; max energy residual 0J, momentum 5.551115123125783e-17Ns. Times {"capture":1.96,"restore":3.43,"negative":0.3,"COMPARE":0.16,"PACK":0.12}, peak 65656KiB. Four chunks transferred, clean stored readback activated. Parent e654eea5b8bc8c4b22065f188b777280d0991548.

- 2026-12-10 B1.2 coarse clean CI48643461500/job149499045074: both archive hashes and B12_STORED_PASS=true; .26s/31388KiB. No new native steps. Coarse accepted restrictedly; fine dt=.0005 activated under frozen runtime/evaluator/protocol, expanded source guard. 5475 steps planned; no fine result. Parent 4d1776a45ed6d0a12aa604fdcea381e717ad9273.

- 2026-12-10 B1.2 fine CI48643965740/job149500827848: all frozen criteria passed, 5475 steps, ten exact fresh restores with zero loader advances, twelve negatives. 8210 combined; exact terminal/action/ledger summary equality, max energy residual 0J, momentum 5.551115123125783e-17Ns. Times {"capture":1.85,"restore":3.02,"negative":0.24,"COMPARE":0.16,"PACK":0.11}, peak 65732KiB. Seven fine chunks transferred, final clean readback and reaction signature comparison activated. Initial transfer exceeded tool-call limit; split immutable tree preparation, HEAD unchanged until atomic commit. Parent a2fba461fcb6e0464f6453485e09d7a9cf2c150f.

- 2026-12-10 B1.2 final clean CI48645453536/job149506176072: four archive hashes, two B12_STORED_PASS and B12_REFINEMENT_PASS true, .67s/53824KiB; exact reaction signatures/admissions/terminal states, no new native steps. B1.2 and B1 accepted restrictedly; audit records scope and narrower successor config domain. B2 screen next, GT open. Parent 4756942aa0b010a36c4abd7f0e7d0c22c9e8e236.

- 2026-12-10 B2 screen and prospective protocol: reuse G07/native Scene and V01/MaintenanceScene/ActiveBody; generalized template/instance/scene and ledger, four graph descriptions incl reserved combination, 10 captures/15 restores per dt, 23630 planned native steps; no B2 implementation or execution. Parent d7f7bd6cc2f302eb7af26632a32576a83ba6e5c8.

- 2026-12-10 B2 grouped runtime source: graph predicates and namespace prevalidation, common ActiveBody/MaintenanceScene, generalized energy/momentum and fixed recipe restore, CLI/example and isolated worker including 25 negative probes. Static only; evaluator/activation next. Parent 4e5a85fce1636b5c3ee7143e113044b621a700d5.

- 2026-12-10 B2 grouped evaluator and coarse activation: independent geometry/COM/inertia and transport/maintenance recurrence, frozen B1.1/B1.2 prefix checks, exact suffix restore, 25 negatives and held-out D contrast. 7875 steps planned; public standard free runner, unchanged protocol and pinned stack. No result. Parent e0744cf3f87d659f66fd9be4446ca4dc3abe58ab.

- 2026-12-10 B2 coarse CI48649897752/job149522144615: 7875 steps, 15 exact fresh restores, 25 negatives, four exact predecessor prefixes, all frozen scalar criteria and reserved D passed. Finite stock/reserve exhausted in all; wear-push A/B I1, C/D I2, final velocities .05/.0666667/.0666667/.08 m/s; max observed energy residual 0J, momentum 1.1102230246251565e-16Ns. Times {"capture":4.43,"restore":4.65,"negative":0.24,"COMPARE":0.32,"PACK":0.2}, peak 65696KiB. Twelve chunks transferred; clean coarse readback and conditional fine grouped in one workflow with fail-closed sequential steps and unchanged scientific criteria, per D006/D007 and user's renewed instruction to avoid overfragmentation. No fine execution yet verified. Parent f6741126e681924d7b2759615373ab1c560b2fb1.

- 2026-12-10 B2 grouped CI48651578262/job149528133329: coarse stored hash/readback gate passed .49s/31392KiB; fine native passed 15755 steps, 15 exact restores, 25 negatives, total 23630/30/50. Exact terminal/action/ledger/mass/inertia/velocity summaries cross-dt, observed energy residual 0J, momentum max 1.1102230246251565e-16Ns. Times {"capture":5.73,"restore":5.3,"negative":0.19,"COMPARE":0.52,"PACK":0.3}, peak 65512KiB. Fine 21 chunks transferred, final clean readback and signature comparison activated. Parent 7b1613ed57eff529a09bd12e77cf9c675f22f7c8.

- 2026-12-10 B2 final clean CI48653188354/job149533822251: six archive hashes, two B2_STORED_PASS, B2_REFINEMENT_PASS true, 1.38s/53856KiB. B2 restricted exit accepted, no more fixed-geometry variants. B3 component screen and life-cycle protocol next; GT open. Parent a170a9a9c6619fa02891ceb7c5228f21010f47d0.

- 2026-12-10 B3 component screen and preregistration: reuse Scene.grow and V01 plus D09 closure reasoning, no scripted growth, fixed/P and deprivation/recovery, growth then paid actuation and exact B2 projection; 8 captures/13 restores per dt, 14516 steps planned, no B3 execution. Parent f1eb16cfcd2f46c09d35e6b0ecd4d7179f92d8f9.

- 2026-12-10 B3 runtime source: optional independent raw material, local paid growth following common reactions, no deliberate command, strict derived history and recipe restore, active ledger and 20 negative probes. Static implementation only; evaluator next. Parent 6ab22929fc78ade0ad60367438c74ac05c8da5c3.

- 2026-12-10 B3 independent scalar physical/chemical growth and reachability evaluator, exact B2 overlap and guarded public coarse runner activated. 4838 native steps planned, 13 fresh restores, 20 negatives; no result. Parent 2dea898097a5347041aab4cb54b1dc348e60fa90.

- 2026-12-11 B3 CI48655564656/job149542297899 failed at evaluator negative typed input witness after all native modes and case checks. True==1 dictionary comparison; worker rejected integer flag as intended. No verdict/archive; original failure preserved. R01 canonical JSON identity and explicit type assertion only; same frozen runtime/worker/protocol/criteria and free budget, grouped coarse repeat activated. Parent c1c12d3c1e3ee11995217fd4a45fe2e3fbfdd7fe.

- 2026-12-11 B3 R01 coarse CI48762438564/job149905529581: 4838 steps, 13 exact fresh restores, 20 negatives, all frozen scalar criteria and B2 exact projection passed. Plastic growth 2->3kg and relay growth 3->4kg, post-growth impulse velocity .075m/s, irreversible trap fixed/remote at round12 vs P round10, donor x8 in trap, intact recovery and remote counterfactual distinguishable. Max observed energy residual 2.220446049250313e-16J, momentum 1.1102230246251565e-16Ns. Times {"capture":3.45,"restore":4.98,"negative":0.25,"COMPARE":0.23,"PACK":0.15}, peak 65888KiB. Eight chunks transferred; clean coarse readback and conditional fine grouped with unchanged criteria per D006/D007. Parent 085edeb864d0d4a1ae31905365ac536a3c231ef5.

- 2026-12-11 B3 grouped CI48765176887/job149914933025: coarse stored gate passed .33s/23128KiB; fine native passed 9678 steps, 13 restores, 20 negatives, total14516/26/40. Exact terminal/action/growth/reachability/ledger/mass/velocity and basal summaries across dt. Max observed energy residual 2.220446049250313e-16J, momentum 1.1102230246251565e-16Ns. Times {"capture":4.65,"restore":6.38,"negative":0.19,"COMPARE":0.36,"PACK":0.2}, peak 65796KiB. Fourteen fine chunks transferred; final clean readback and full signatures activated. Parent d27440d4ee3cae55b6537ce5b46de2ea47c178df.

- 2026-12-11 B3 final clean CI48766811359/job149920506799: four archive hashes, two B3_STORED_PASS, B3_REFINEMENT_PASS true, .88s/28276KiB. B3 restricted exit accepted; preserve limits and initial failure. No further isolated growth cases. B4 shared scene next; GT open. Parent c0890b27c7f67bd49fe4ed3a3e887acaa5573304.

- 2026-12-11 B4 screen and preregistration: reuse V03/V04 native interaction/shared stock, Scene/V01/B3; explicit priority, diverse common scene, growth/actuation, impact and remote control, exact B3 overlap. 10 captures/15 restores per dt, 15960 planned native steps; no execution. Parent 753a3e3db7b75808d5c193dd2844fb7c17306166.

- 2026-12-11 B4 shared runtime source: native multi-owner scene and explicit serial allocation, local observation/command, growth/actuation, contact and strict derived history restore, worker with 25 negative probes. Static implementation only. Parent fd12754c77e7061bb592b7aba968032906d91e0a.

- 2026-12-11 B4 separate scalar/physical oracle and grouped public coarse runner activated, unchanged protocol. Pre-execution correction to overlap negative witness to overlap two otherwise valid donor-side bodies rather than invalid raw placement; no criteria change. 5320 steps, 15 restores, 25 negatives planned. No native result. Parent 053c488d2469b439e09f40cb9eeed1a2c13be9b5.

- 2026-12-11 B4 CI48829912149/job150141196831 failed preflight source guard before native execution. Compare verified sole guarded path change reference/example_community.json. R01 freezes complete activation commit 8e0bf7cdf2192d39c7af14ffd07d66ff9fca50b8 and explicitly includes worker/evaluator in guard; unchanged runtime, protocol, matrix, thresholds and free budget. Zero initial native steps; no scientific result.

- 2026-12-12 B4 R01 CI48841267187/job150181578498: capture 3.83s, restore 4.70s, negative .24s completed, peak 66408KiB; exact B3 projection failed in archive evaluator, no complete verdict/archive. Static diagnosis and bounded R02: exact predecessor input float representation and first-difference diagnostic, unchanged laws, worker, protocol, and thresholds; freeze new evaluator blob. Correct stale B1.0 active track to B4. See evidence/B4-R01-projection-failure.md. Parent 47678c446f2bfdc775a9657a367ed29d37026151.

- 2026-12-12 B4 R02 CI48970805292/job150620936226: native capture 4.98s, restore 6.26s, negative .25s, peak66492KiB; exact B3 trace passed first 19 rows, step20 boundary_cartesian_N length 3 vs 4. No final verdict/archive. R03 restores B3 pre-growth force instrumentation, checks post-growth forces, strengthens shape invariant and aggregates all case diagnostics; unchanged dynamics, matrix and acceptance. See evidence/B4-R02-boundary-failure.md. Parent 8c90c869e5a86765589060a460216ffa87575d2c.

- 2026-12-12 B4 R03 CI48975049326/job150634470072: all ten cases, 5320 steps, 15 restores and 25 negatives passed, exact B3 overlap restored. Scarce A/B intake 2/1 vs reverse 1/2; shared A growth 2->3kg with paid impulse, B unaffected; impact 117.604N, penetration .0066045m, deficit .590940J, remote zero. Max co-moving E residual 3.33e-15J, P residual 3.33e-16Ns. Times capture4.93/restore6.26/negative.25/COMPARE.44/PACK.18s, peak67032KiB. 11 archive chunks transferred; clean coarse gate and conditional fine grouped. No B4 exit yet. Parent 10bdb6a0ae8d26dd8cd903bb79d4ff51230131c6.

- 2026-12-12 B4 CI48977885761/job150643483945: coarse stored gate passed, fine all ten cases/10640 steps/15 restores/25 negatives passed; exact summary chemistry/growth/actions and impact deltas 0.0033766143188696807m/s, 0.0008488451566277533J. Fine 19 chunks archived; final full signatures and hashes activated. Parent 09f783e06d035f01c41bf2e9123d2a19edde5b37.

- 2026-12-12 B4 final CI48979857143/job150649917225: four archive hashes, two stored passes, full refinement passed, 1.41s/29792KiB, zero native steps. B4 restricted accepted (15960 steps/30 restores/50 negatives across two dt). B5 screen: current two-body cap vs historical V06 N64 target, no transfer assumed; minimal source bundle and grouped new composition/CLI holdout activated, 1920 planned native steps, no result yet. Parent c76982b83216d3aa44ecaf2966bd852bd3753837.

- 2026-12-12 B5 group A CI48983384423/job150661192410 passed 1920 steps, deterministic package, heldout scalar, exact restore and CLI, refinement and tamper negative; 3.73s/65484KiB, pack .07s/18856KiB. 4 archive chunks transferred; clean readback script and scale protocol frozen before implementation. B5/GT open. Parent 8823f92e39a24d33c12cc5fc3f056633922db20d.

- 2026-12-12 B5 scale: complementary fixed co-moving population runtime, isolated worker and independent scalar oracle implemented. Shared native model, geometry-based local donor access, no per-owner donor assignment, exact checkpoint, caller-requested observations. Frozen B4 unchanged. 17860 actual native steps planned, 13 negative probes, two restores, N64 plain median target separate; baseline stored gate before scale. Free one logical CPU, no result yet. Parent 751e55f5f165ef439efa156d423092f1941b6857.

- 2026-12-12 B5 group B CI48986763692/job150671925850: baseline stored passed, population correctness/performance true, 17860 steps/2 restores/13 negatives. N64 median .276426842s (3.62x), N128 .564766220s (1.77x), peak69248KiB. 18 archive chunks transferred. Group fresh scale readback and deterministic product bundle/versioned interface parity; no changes to native sources, actual PC and GT open. Parent 693b4e52c8d11ae96564328fff1bff8426f8d265.

- 2026-12-12 B5 group C CI48987378193/job150673867529: both archive hashes and exact scale stored verdict passed (.47s/36164KiB), group B restricted accepted. Product failed at population/direct config validation, missing D1 id; no product verdict/archive. R01 restores intended frozen fixture identity, adds preflight and per-case diagnostics/failure archive, unchanged native code/interface/matrix/criteria. Parent 1eb2fdf5c271ee08170acdc0a706e47e053b16b0.

## B5 product R01 runner review — 2026-12-12
All three cases passed, deterministic bundle, 1920 native steps, 3 restores, 7 negatives. Full raw archive transferred from log; clean readback activated under unchanged scientific criteria. See evidence/B5-product-runner-review.md. Actual PC and GT open. Base 35ee2847cc1d6014e60768cd4b0d1eb94642ce47.

## B5 product stored acceptance — 2026-12-12
Clean CI48988446464/job150677239233: archive hash, three cases and exact verdict passed; .08s/18072KiB, no new native steps. Combined package accepted restrictedly. Preliminary GT objective coverage and gaps in audits/B5-product.md; next actual-PC benchmark preparation and active community composition screen. B5/GT open. Base a66baa4616b1490eef089e4532a0e2397d9301fb.

## B5 GT gap screen and PC baseline — 2026-12-12
Static comparison identified donor/ledger/growth/persistence constraints and snapshot costs. Reuse common native engine and existing physics, preserve both profiles. PC baseline protocol and driver frozen; hosted smoke activated, actual PC not measured. 6420 planned steps, no new result. See evidence/B5-GT-gap-screen.md and experiments/B5/PC.md. Base 1619db59eeb6b849ceeea9272515f51bb2369a98.

## B5 PC hosted smoke and dynamic protocol — 2026-12-12
CI48989913101/job150681838716 passed 6420 steps, 2.29x N64, 9.42s/66904KiB; raw 10 chunks transferred. Actual PC pending. Dynamic successor protocol frozen for independent multiple growth/actuation clusters, fixed and predecessor controls, heldout shared composition, 9000 planned steps, no result. Base 64cfc624fb6dab2a3faa28c9d9e0536179cf6bc2.

## B5-D runtime source — 2026-12-12
New dynamic_population.py and isolated worker, reuse fixed resource allocation/local observations, native material projection and paid impulse. Preserve frozen profiles. No native run; independent evaluator next. Base 7e326503040b4a81ab025a5a9254d3129466fbad.

## B5-D evaluator and activation — 2026-12-12
Independent scalar oracle, predecessor projection, exact restore and negative checks implemented. Group clean hosted PC smoke readback with conditional coarse run, 3000 planned steps, unchanged protocol. No result. Base 3e824ed370ccb3fd4992f5724f9b59f011e1c3f8.

## B5-D initial failure and R01 — 2026-12-12
CI48993430533/job150692978875 green status misleading: first growth failed missing _build, evaluator failed incomplete trace, conditional shell function swallowed nonzero exit. PC stored pass .26s/27220KiB independently verified. Partial archive transferred; R01 delegates existing builder, propagates status and requires explicit full verdict. Unchanged physics, matrix, evaluator, tolerances, budget. Base c28a1641ce507e11f08d9799fafbed3248164c09.

## B5-D R01 coarse review — 2026-12-12
CI48993858160/job150694341335 actual full verdict passed: 3000 steps, 8 restores, 15 negatives, seven cases, dual independent growth and action, resource/competition controls and predecessor overlap. Capture 3.93s/66380KiB, evaluate .29s, pack .15s. Nine raw archive chunks transferred; clean stored gate and conditional fine activated with unchanged laws/matrix/criteria. Initial failure archive hash and explicit status probe passed. Base f3e52823b102145491c1ed68326d0e1928941c52.

## B5-D fine runner review — 2026-12-12
CI48998045273/job150707834902 coarse stored gate passed .32s/31736KiB; fine full verdict passed 6000 steps, 8 restores, 15 negatives, 7 cases, B4 fine overlap. Compact cross-dt fields exact. Fine capture 5.63s/66316KiB, evaluator .53s, pack .22s; 15 chunks transferred. Final stored refinement activated; no native steps needed. Base 3683ed5b09f67cedcf00bb722596cd69381256ab.

## B5-D restricted acceptance and B5-E preregistration — 2026-12-12
CI48999406888/job150712273966 final both stored verdicts and full exact cross-resolution signatures pass, zero native steps in readback. Accept restricted active scene, 9000 steps, 16 restores, 30 negatives; GT open. Screen G2/B3/B5, reuse wear/repair and native projection; defer ungrounded thermal/hydric coupling. Freeze B5-E repeated local growth, shared life cycle and N64 mixed active performance; no new run. Base 01f75949703b8cf8f9291e382fa8d12196b295ae.

## B5-E lifecycle runtime source — 2026-12-12
New versioned subclass reuses B5-D growth/observation/native/checkpoint and Population wear chemistry, adds ordered raw chain and inventory/ownership validation. Static source only, independent evaluator/worker next. No measured scale or new native result. Base 82c652685bd1679afe6161817c42064ce82635cd.

## B5-E grouped activation — 2026-12-12
Independent analytical recurrence, predecessor trace projection, finite reachability, isolated worker, sampled/plain active benchmark. Coarse 6170 steps then conditional 4500 active steps; unchanged protocol, no result yet. Base 133f74da6bc4ad0db7b9779889924b76b0db7982.

## B5-E coarse and initial scale review — 2026-12-12
CI49001366942/job150718657917 coarse passes 6170/13/27 and 11 cases. Active capture completed, redundant all-fixed intake50 assertion failed; relay analytical26/25 vs direct50/50. Both archives transferred. R01 corrects endpoint only, preserves raw, gates fine on clean coarse and scale correctness. Base ea544fdbfd4f27101fd141aa84a09ce1fea94d41.

## B5-E fine and scale R01 review — 2026-12-12
CI49001861781/job150720257608: coarse stored pass, scale correctness true but median 1.474819401s/1s, performance false. Fine 12340/13/27, 11 cases passed, compact signatures exact. 34 fine archive chunks transferred, final full offline refinement activated. No native rerun of scale; profile next after gate. Base 9966ec806dac8309d507fa89ba9d5be18e32c6bb.


## B5-E final stored acceptance and profiling activation — 2026-12-12
CI49002814817/job150723319973: coarse and fine stored verdicts, full refinement, active R01 correctness true/performance false verified. A/B and C correctness accepted restrictedly; GT open. Frozen N64 profiling protocol and driver activated, 4000 planned native steps, no new result. Base 54ccc97728999ddb7379d2c35e95c3a843524f6a.


## B5-E-P profile review and B5-E-O activation — 2026-12-12
CI49003296144/job150724880121: 4000 steps, exact checkpoints, median .925913282s on different runner; no optimization speedup claimed. Profile record 1.282s inclusive of 2.549s advance, deepcopy 1.696s overlapping. Five archive chunks transferred. Target unused internal records only; same-host paired baseline, frozen coarse/scale acceptance and source-bound candidate activated. No candidate result. Base fc42e2ddd0f58781e63c0f3e9b7afe7570e3c14a.


## B5-E-O grouped runner review — 2026-12-12
CI49004078808/job150727411963: profile stored pass, coarse 6170/13/27 exact semantics; C 4500 steps, paired 3000 baseline steps, exact state and median .917578585 -> .716922348s, 1.279886 speedup, correctness and performance pass. Peak93380KiB. 57 chunks transferred; clean group and fine regression/refinement activated under unchanged criteria. Actual PC and GT open. Base a91dbcfedfbb90ecf2d3f4b2ccc4a2ccd646387c.


## B5-E-O fine runner review — 2026-12-12
CI49022244215/job150786394651: stored group and paired verdict exact, fine 12340/13/27, 11 cases, full original equivalence and refinement passed. 34 chunks transferred; final offline verification activated. See evidence/B5-E-opt-fine-review.md. Base 0e69d489b8996573117f795bab402dcc274ef6a0.


## B5-E-O final stored acceptance and B5-F preregistration — 2026-12-13
CI49025331415/job150796410584 completed final clean stored verification: hashes, coarse and fine original equivalence, paired verdict and full refinement PASS; zero new native steps, peak recorded 64272KiB. Restricted optimization accepted, paired 1.27988559x speedup, 64 mixed active owners. Historical performance failure retained. Reuse existing bundle and host API pattern; freeze B5-F lifecycle packaging/parity matrix 3200 steps, no new physics/dependencies. Actual PC and GT open. Base bba6bece85f7d5d454652a144bc3c562c72df5ab.


## B5-F lifecycle package activation — 2026-12-13
Explicit lifecycle Session/2 facade, deterministic extended allowlist, frozen example, isolated direct/facade/restore probe and independent package evaluator added. Earlier profiles and runtime sources unchanged. Clean extraction and parity grouped with archive hash checks, 3200 planned steps, 24 zero-step negatives, one free CPU and existing dependency pins. Static review only; no native result. Base 564ff0392b8ebf4c098acb1835af0399742e1563.


## B5-F runner review and actual-PC successor protocol — 2026-12-13
CI49115850788/job151085816757 all three cases passed, 3200 steps, 3 restores, 24 negatives; product 3.63s/69452KiB. Full 2-chunk archive transferred, offline verifier and exact package identity check activated. Freeze active actual-PC successor 7700 steps, existing N64 and package parity only, no new physics. GT and actual PC open. Base 247dd8e8dda868b985fa47d6d2c00513bdf734d5.


## B5-F final acceptance and PC lifecycle smoke activation — 2026-12-13
CI49116022191/job151086356314 clean package hashes and exact stored verdict PASS, .02s/16996KiB, zero native steps. Accept restricted product. Reuse frozen active N64 and package parity, implement actual-PC driver with exact package identity and isolated worker substitution, 7700 planned steps, hosted smoke only. Actual PC/GT open. Base cb8cab6043a11915ea5007e705e85ed1e543853d.


## B5 actual-PC lifecycle hosted smoke review and GT triage — 2026-12-13
CI49116500661/job151087867843, 7700 native steps, correctness/performance true, median .724761213s, 10.85s/93108KiB. 38 contiguous archive chunks transferred; clean stored active/product/aggregate verification activated. Documentary GT triage prioritizes repeatable situated actuation/contact renewal over further optimization or speculative physiology. Actual PC remains unmeasured, GT open. Base c8a33999a4557596792bba6bfa610e5204cfd0a4.


## B5 final hosted smoke acceptance and operational migration — 2026-12-13
CI49118837175/job151095221038: archive hashes, exact package, active/product/aggregate stored verdict PASS, zero native steps. Actual PC and GT open. [Final review](evidence/B5-PC-lifecycle-smoke-stored-review.md). User authorized context optimization; exact STATE v1 preserved at operations/archive/2026-12-13/STATE-v1.json; v2 compact, selective rules and project bootstrap revised. [Migration audit](evidence/operational-context-2026-12-13.md). Resume repeatable situated actuation/contact renewal screen per existing GT triage. Base 87adaa7ca3ce2adc93acef1d514623fe62dc98db.


## B5 repeatable situated actuation screen — 2026-12-13
Static [screen](evidence/B5-repeatable-actuation-screen.md) identifies coupled one-shot runtime/checkpoint/energy/contact guards; free separation cannot renew contact. Select bounded native axial successor with explicit finite environment return and independent analytic reference; freeze contract before code, no native step or transfer claim. Actual PC and GT open. Base dc770bae1479f0203d78c9b766fd986176aaddd6.


## B5-R repeatable situated actuation preregistration — 2026-12-13
Frozen experiments/B5/repeatable-actuation-protocol.md: three paid impulses with two bounded, explicitly ledgered external return waveforms, independent discrete scalar oracle, two resolutions, reserved mass/orientation, no-return/no-command/reserve controls, predecessor and restart comparisons, 2637 planned native steps. Numerical near-contact, not impact or autonomous return; no code or execution yet. GT/actual PC open. Base bfeccf51e9e74b61b08c93220192b44147313496.


## B5-R implementation and coarse activation — 2026-12-13
Versioned RepeatablePopulation reuses lifecycle builder and reaction with separate bounded external impulse interface, cumulative ledger/history, exact checkpoint binding, isolated capture and independent scalar evaluator. Frozen 879-step coarse group, predecessor and fresh-process restores, negative probes; workflow preserves traces including failures. No source changes to prior profiles or preregistration. Static source review only; no native result yet. Base 9599a5edd93690fa7fb49b7a9b760d70d70137a1.


## B5-R coarse native review and evidence relay — 2026-12-13
CI49128989835/job151127366224 PASS: 879 steps, 5 exact restores, 20 negatives, 4.23s/66200KiB. P and H three accepted pushes, two numerical renewals; no-return and reserve controls passed. Downloaded artifact verified ZIP/gzip and 63 manifest digests. Read-only same-repo relay and offline stored evaluation activated, no new native steps. Durable archive/fine pending. See evidence/B5-R-coarse-review.md. Base f44a1e6b524967fe577f71b6f6968d2700ad981e.


## B5-R coarse evidence relay and fine activation — 2026-12-13
CI49129446303/job151128832047 exact archive and stored verdict PASS; zero native steps. Commit 12 contiguous chunks and index for original gzip; clean reconstruction gates fine 1758 native steps and paired refinement, unchanged criteria. See evidence/B5-R-coarse-archive-review.md. Base 22e669834a2927aa5df14539506b5720d77733ee.


## B5-R fine native and paired refinement review — 2026-12-13
CI49131444462/job151135221717 clean coarse repository gate PASS; fine 1758 native steps, five restores, 20 negatives, 3.77s/66704KiB. Both resolutions PASS (2637 steps), exact discrete signatures, max position delta 1.3322676295501878e-15m, zero velocity/ledger/gap difference. Fine artifact relay and offline stored refinement activated without native rerun. Restricted acceptance pending permanent stored evidence. See evidence/B5-R-fine-review.md. Base 3651b82ecfa65b1c249abe7bc74e77c2f153c1cb.


## B5-R fine archive relay and final stored activation — 2026-12-13
CI49131690422/job151136018158 PASS, exact both verdicts and paired refinement; 68 fine files, 6602905 raw bytes. Fine archive 19 chunks indexed at ff7c604b3a5378b9da55345b48ac024b45061ea3; final clean repository verification activated, zero native rerun. See evidence/B5-R-fine-archive-review.md.


## B5-R final restricted acceptance and composition priority — 2026-12-13
CI49132370898/job151138217240 PASS: both permanent archives, exact stored verdicts/refinement, zero native steps. Restricted acceptance after 2637 native steps, 40 negatives and 10 restores. Prior profiles and PC bundle unchanged. No repeat of isolated mechanism; next cumulative composition feasibility and preregistration. See audits/B5-R.md and evidence/B5-R-composition-gap.md. Base 6e09a15e24fb946a9ef68d5b270642a5973e2b27.


## B5-C cumulative composition preregistration — 2026-12-13
Static compatibility check: reuse lifecycle growth/reaction/scene and B5-R cumulative actuation and environmental work; E8 initial reserve supports two paid growths and repairs before three actions. Freeze five successor and four overlap predecessor trajectories, nine fresh-process restores per dt, 12165 planned native steps, shared-stock contrast and distinct morphology, exact phase/ledger controls and STOP. No active collision/locomotion or package transfer. No implementation or native run. See experiments/B5/composition-protocol.md. Base bb190e3a15f9d83a6f658d8399180113f2c5a381.


## B5-C common runtime and coarse activation — 2026-12-13
Versioned composition successor reuses lifecycle native scene and reaction with cumulative action and separately attributed environmental ledger; deterministic accepted-history checkpoint validation, isolated worker, standard-library scalar/integer oracle, exact overlap/restart checks and 35 negative probes. Grouped 4055-step coarse workflow with compile preflight and failure archive activated under frozen protocol. Static source review only; no native result yet. No prior profile changes. Base 740c7c81ab85c64452d4af671f9221b38ab1c195.


## B5-C coarse native review and evidence relay — 2026-12-13
CI49133680990/job151142431341 PASS, 4055 steps, 9 restores, 35 negatives; 9.14s/69460KiB. C both organisms attach twice and act three times with finite wear/repair; all controls and predecessor comparisons pass. Original artifact read-only relay and stored evaluator activation; no new native steps. See evidence/B5-C-coarse-review.md. Base f5290d62fb9b9d6dfc94085c74ad08c5aed5aee2.


## B5-C coarse evidence relay and fine activation — 2026-12-13
CI49133926309/job151143212296 PASS, exact stored verdict, 117 files/32746928 bytes. Original gzip 21 indexed chunks committed at ca23dfeff293d4b37a9bc07e61358e539264fdd9; clean repository hash/verdict gates fine 8110 steps and paired refinement, unchanged criteria. See evidence/B5-C-coarse-archive-review.md.


## B5-C fine native and refinement review — 2026-12-13
CI49134655008/job151145495663 PASS, clean coarse gate then fine8110 steps, nine restores,35 negatives;20.20s/68948KiB. Both resolutions agree exactly in discrete outcomes; max position difference1.509903313490213e-13m, return gap2.220446049250313e-16m, zero velocity/ledger difference. Fine artifact relay activated, no native rerun. See evidence/B5-C-fine-review.md. Base 772885a30f8405f0508487369a7b505360bce450.


## B5-C fine archive relay and final stored activation — 2026-12-13
CI49135428475/job151147976310 PASS, exact both verdicts and refinement; 121 fine files, 64746235 raw bytes. Fine archive 40 chunks indexed at ea5567fc6421ab9015ca1f3a585e8a63017d3ce8; final clean repository verification activated, zero native rerun. See evidence/B5-C-fine-archive-review.md.


- 2026-12-13: B5-C final permanent stored acceptance PASS; run 49135798105/job 151149141379; both hashes, exact verdicts and paired refinement; zero native steps. See audits/B5-C.md. Next: cumulative candidate package transfer screen; GT and actual PC open.

- 2026-12-13: B5-CP package transfer selected; reuse B5-F source packer, explicit Session/3, frozen six-case parity protocol, 3720 planned native steps. No new physics or GT claim. See experiments/B5/composition-product-protocol.md.

- 2026-12-13: alignment review and B5-CP implementation grouped with package validation workflow. No new physics. See evidence/B5-CP-alignment-review.md. CI pending.

- 2026-12-13: B5-CP native package validation passed, run 49151374154; 3720 steps, 6 restores, 72 negatives; original artifact manifest and hashes locally verified. Permanent relay activated.

- 2026-12-13: B5-CP relay PASS, run 49154138390; original archive committed in five indexed chunks, permanent readback activated. Local verification assertion corrected in evidence/B5-CP-permanent-archive-review.md.

- 2026-12-13: B5-CP final permanent readback PASS, run 49155037256; restricted Session/3 package accepted, zero new native steps. Next B5-I force-bearing interaction screen; GT/actual PC open.

- 2026-12-13: B5-I bounded growth/paid-actuation-driven rear collision transfer preregistered; no environmental pulses in impact cases, three contrasts plus inherited P, 6777 planned steps. No new native execution.

- 2026-12-13: B5-I successor, independent scalar evaluator, fresh-process worker and coarse grouped workflow committed. Preserves composition source. CI pending; no scientific acceptance.

- 2026-12-13: B5-I R01 validator failure at step30; original hashes and manifest verified locally. R02 correction applies frozen force significance threshold to geometry guard, retains all forces. Original evidence relay before retry. See evidence/B5-I-R01-failure.md.

- 2026-12-13: B5-I R02 coarse PASS, 2259 native steps, seven restores, 15 negatives; force-bearing collision after growth and paid actions. R01 exact archive committed. Fine and refinement workflow activated.

- 2026-12-13: B5-I fine/refinement PASS, run49160353545; 6777 total successful steps, 14 restores, 30 negatives. Coarse archive committed. Grouped fine relay and stored evaluation activated; D007 alignment review prioritizes diversity/viability rather than additional axial fixtures.

- 2026-12-13: B5-I grouped relay PASS run49160549586, both stored criteria and refinement reproduced, zero native steps. Fine archive committed in 45 chunks and final permanent readback activated. B5-G reuse screen selects graph-driven diversity and viability, not further axial collision experiments.

- 2026-12-13: B5-I final permanent stored PASS run49161564740; restricted interaction accepted. B5-G grouped graph-driven diversity/viability protocol frozen, eight new cases, 15690 planned steps, 20 restores, immutable P/I regression via stored evaluator. No new native execution.

- 2026-12-13: B5-G graph-driven successor and independent oracle implemented, grouped stored predecessor/coarse/conditional fine workflow activated. No native acceptance yet; previous sources unchanged.

- 2026-12-13: B5-G R01 all eight coarse cases PASS, 5230 steps/10 restores; aggregate negative harness failure (21 vs 20, four horizon-masked). Original manifest verified locally. R02 preserves original archive and corrects zero-native controls before fine, no physics or frozen criteria changes.

- 2026-12-13: B5-G R02 native and refinement PASS, 15690 steps/20 restores/42 negatives. Original and corrected archives verified locally; 103 coarse nonnegative files unchanged. Exact permanent relay activated; next consolidated product transfer.

- 2026-12-13: B5-G relay run49163697365 PASS, original archive and both stored criteria/refinement reproduced, zero native steps. Permanent 56 chunks committed, final verification activated. Session/4 consolidated product selected, actual PC and GT still open.

- 2026-12-13: B5-G final permanent readback run49165312651 PASS, exact archive and both stored evaluators/refinement; zero new native steps. Restricted generalization accepted; Session/4 B5-GP protocol frozen for 10440 native steps and 12 restores, implementation next. GT/actual PC open.

- 2026-12-13: B5-GP additive Session/4 facade and deterministic bundle v5 implemented, grouped isolated package probe/oracle and frozen CI activated. Prior files untouched. No native or product acceptance yet; next review grouped run.

- 2026-12-13: B5-GP grouped Session/4 product CI run49169131103 PASS, 10440 native steps, 12 restores, 210 negatives; prior bundle hashes and archived parity pass. Exact evidence relay and zero-native stored readback activated; permanent acceptance pending. GT/actual PC open.

- 2026-12-13: B5-GP exact archive relay run49172621688 PASS; 259 files, 11 original chunks, exact bundle rebuild and stored parity/negative reasons, zero native steps. Permanent archive committed and final clean readback activated. GT/actual PC open.

- 2026-12-13: B5-GP final permanent run49174307388 PASS, zero-native exact product/source archive and stored parity. Session/4 restricted accepted. B5-A body-paid bidirectional local acquisition selected after static comparative screen; no new native steps or scope change. Freeze protocol next; GT/actual PC open.

- 2026-12-13: B5-A analytic feasibility and grouped protocol frozen before native implementation. Nine successor/two predecessor trajectories per dt, 20796 planned steps and 18 restores; body-paid signed local impulse, no donor commands, matched wear and deprivation controls. No native execution or acceptance yet. GT/actual PC open.

- 2026-12-13: B5-A additive bounded signed port interaction and replay implementation, isolated worker and scalar oracle committed; grouped coarse/conditional fine CI activated. Frozen endpoint recurrence independently checked pre-native, unchanged protocol and predecessors. No native acceptance yet.

- 2026-12-13: B5-A initial run49177378301 failed before first completed case due to numpy.bool_ capture serialization; original artifact/hash recorded. R01 casts sensor result to Python bool only, verifies original failure ZIP/gzip and unchanged scientific contract before grouped rerun. No scientific conclusion from failure.

- 2026-12-13: B5-A R01 all coarse captures complete, negative harness failed horizon vs intended command; original artifact/hash preserved. R02 recovers exact coarse, selects existing .045 cut for negative controls, then stored evaluator and conditional fine. No runtime or scientific criteria changes; no acceptance yet.

- 2026-12-13: B5-A R02 run49178317948 PASS all 11 cases both dt, 20796 steps, 18 restores, 40 negatives and refinement. No donor-side impulses, four local returns A/H, wear trap and predecessor parity. Exact evidence relay activated, permanent acceptance pending. GT/actual PC open.

- 2026-12-13: B5-A exact archive relay run49178613656 PASS, nested original failures and unchanged coarse traces, exact stored verdicts/refinement, zero native steps. Permanent archive 144 indexed chunks committed; final verification pending. GT/actual PC open.

- 2026-12-14: B5-A permanent clean readback run49178838035 PASS, original failures and unchanged coarse traces, exact stored verdicts/refinement, zero new native steps (3.51s timed, peak156524KiB). Restricted acceptance in audits/B5-A.md; B5-AP additive Session/5 protocol frozen for 26400 native steps/22 restores, preserve prior Session/4 and archived scientific scope. No new native execution; GT/actual PC open.

- 2026-12-14: B5-AP additive Session/5 facade, documented explicit acquisition profile, deterministic builder, isolated probe and streaming archived projection evaluator committed without modifying previous runtimes. Grouped CI run49303958856 activated at 082a135041a19e892565f120192f6c0c1b088516; coarse then fine under frozen limits. No native result or restricted acceptance yet. GT/actual PC open.

- 2026-12-14: B5-AP grouped run49303958856 PASS both dt, 22 cases, 26400 native steps, 22 restores, 322 intended negatives. Exact Session/4 rebuild and original B5-A stored verdicts preserved; new package hash and original artifact recorded. Zero-native lossless relay activated; permanent acceptance pending. GT/actual PC open.

- 2026-12-14: B5-AP relay R00 run49305715016 operational KeyError (stale archive member name). Original ZIP hash and member list passed; no native step. Failure preserved; corrected only member name and activated R01 exact relay at 3f88d6c1978b8add9e54e6e3c8a2895a1bb528af. Scientific result and frozen acceptance unchanged.

- 2026-12-14: B5-AP exact R01 relay run49305922461 PASS, 461 files/5694138 raw bytes; 14 indexed chunks committed, original hashes and both readback verdicts, exact rebuilt bundles and 322 negative reasons verified without native steps. Clean permanent verification activated; restricted product acceptance pending. GT/actual PC open.

- 2026-12-14: B5-AP final permanent run49306327583 PASS, exact prior/new bundles, original archives, both stored verdicts and 322 negative reasons; zero new native steps. Session/5 restricted accepted. B5-V selected finite local repair substrate and explicitly energy-bearing fuel after source review and independent analytic recurrence (not native evidence); grouped 14028-step/10-restore protocol frozen. No scope change, no general death or viability claim; GT/actual PC open.

- 2026-12-14: B5-V additive viability runtime (inherits acquisition native advance, explicit substrate/energy and deterministic replay), isolated worker with 23 zero-step negative predicates per dt, independent event/physical evaluator and frozen grouped CI committed. Run source 50bb43a1b96dda739d1ac385a4971e03cc035d25, run 49316545848. No native results accepted yet. Predecessors unchanged; GT/actual PC open.

- 2026-12-14: B5-V grouped run49316545848 PASS both dt, 18 cases, 14028 steps, 10 restores, 46 intended negatives, exact terminal signatures/refinement. Finite repair substrate and explicit energy-bearing fuel support wear-on paid acquisition in A/H; material closure remains in M/N; no indefinite/general viability claim. Original artifact/hash recorded, exact zero-native relay activated. GT/actual PC open.

- 2026-12-14: B5-V exact relay run49321748560 PASS; 168 files/65105179 raw bytes, 72 original indexed chunks committed atomically; both byte-identical stored verdicts/refinement with zero new native steps. Clean permanent verification activated. Restricted acceptance pending; GT/actual PC open.

- 2026-12-14: B5-V clean permanent run49322151820 PASS; 168-file exact archive and both byte-identical verdicts/refinement; zero new native steps. Restricted finite renewal accepted. Freeze B5-VP Session/6 proportional six-case/6400-step transfer, no full scientific rerun or source change. GT/actual PC open.

- 2026-12-14: B5-VP additive Session/6 facade, deterministic builder and isolated six-case transfer evaluator implemented by adapting Session/5; no scientific runtime changes. Grouped CI configured with prior package identity, archived verdicts, parity, negative controls and caps. Acceptance pending; GT/actual PC open.

- 2026-12-14: B5-VP grouped run49340776066 PASS, six cases/6400 native steps/six restores/100 intended negatives; exact previous package and archived B5-V verdicts. Original artifact/hash recorded. Zero-native permanent relay activated; final acceptance pending. GT/actual PC open.

- 2026-12-14: B5-VP exact relay run49341195847 PASS; 141 files/2320290 raw bytes, seven original indexed chunks committed atomically. Both stored product verdicts and package rebuilds passed with zero native steps. Clean permanent verification activated; GT/actual PC open.

- 2026-12-14: B5-VP clean permanent run49358387364 PASS, original 141-file archive, exact Session/5 and /6 builds, both readback verdicts, zero native steps. Restricted Session/6 accepted. B5-M combined geometry/shared stock/maintenance selected; independent scalar six-cycle feasibility at two dt passes Y5 direct and Y6 relay mass3/5, Y5 mass5 denied braking negative preserved; native evidence and force-bearing recovery feasibility pending. GT/actual PC open.

- 2026-12-14: B5-M independent scalar preflight nine cases at both dt, including active mixed geometry/coexistence, shared finite donor priority swap, matched material/energy/no-action controls. B5-G rear-impact recovery beyond local actuator range shown analytically for prior bounded case; defer force-bearing recovery without waiving GT. Freeze B5-M 26214-step/12-restore grouped protocol before implementation; zero new native steps.

- 2026-12-14: B5-M additive CombinedMaintenancePopulation, isolated worker, separate scalar oracle and grouped conditional fine workflow implemented from frozen protocol; inherited renewal law and prior runtime/package unchanged. 26214 planned native steps, 12 restores, 29 intended malformed controls per resolution; native acceptance pending. Force-bearing recovery remains explicitly outside matrix.

- 2026-12-14: B5-M native grouped run49361468630 PASS, 18 cases/26214 steps/12 restores/58 negatives and refinement, exact Session/6 identity. Mixed active P and finite shared priority swap C/Q match predictions; material and energetic failure controls retained. Original artifact/hash recorded, streaming zero-native permanent relay activated. Restricted acceptance pending; force-bearing recovery/GT/actual PC open.

- 2026-12-14: B5-M exact relay job151916349326 PASS; original 179-file/167166127-byte scientific archive, 170 chunks, unchanged Session/6, both stored verdicts and refinement PASS, zero new native steps. Original archive committed and clean verification activated; restricted acceptance pending.

- 2026-12-14: B5-M clean permanent run49363721235 PASS; original archive, exact Session/6, both stored verdicts and refinement, zero new native steps (6.31s/34232KiB). Restricted combined capability accepted; freeze proportional additive B5-MP Session/7 transfer (15360 planned steps/9 restores) before implementation. Force-bearing recovery/growth composition/GT/actual PC open.

- 2026-12-14: B5-MP additive Session/7 facade, deterministic builder, isolated probe, separate archived projection evaluator and grouped conditional coarse/fine workflow implemented under frozen contract. Six immutable profile mappings; prior reference bytes unchanged, 15360 planned steps, 9 restores and 160 intended negative checks. CI activated; no new accepted native results. GT/actual PC/force-bearing recovery/growth composition open.

- 2026-12-14: Correct B5-MP metadata arithmetic only: 16 common negatives × 9 prefixes + 5 multi-owner checks + 2 cross-profile checks = 151, not 160. Frozen protocol, probe, evaluator, matrix and implementation source 2001916791d63a4104fcf43e2bf62ee0e06cf2ad unchanged; no acceptance criterion or test removed.

- 2026-12-14: B5-MP run49369271432 PASS, 15360 steps/9 restores/151 negatives, exact predecessor and original scientific stored proof, direct/facade parity. 31.89s/71816KiB. Preserve original artifact identifiers; activate exact zero-native permanent relay. Restricted Session/7 acceptance pending.

- 2026-12-20: B5-MP restricted acceptance, clean stored run 50640611444 PASS, zero native steps, 1.08s/34292KiB. Next substantive physical recovery/growth gap screen; GT and actual PC open.

- 2026-12-22: User anticipates using GPT-6.2 Sol Instant for subsequent research turns. This is a prospective operational note, not verified model provenance or a change to scientific criteria, permissions, gates or evidence requirements. Keep deterministic checks and explicit uncertainty; record actual model only when known.

- 2026-12-22: Freeze B5 recovery/growth analytic reach screen before calculation; no native execution or acceptance. Existing signed local actuation and growth prioritized over new law.

- 2026-12-22: Execute frozen nine-case analytic recovery/growth screen; restricted ideal feasibility PASS. No native steps. Sequential compliant-contact feasibility next.

- 2026-12-22: B5-RG-S frozen e77c015f7fbbd856f0043c614db2239fedbbc61e, 18/18 finite-contact proxy cases PASS, 17280 scalar steps, no native steps. Max command gap .00182313 m, maximum rear penetration .00012227 m, post-brake minimum .404 s; preserve all code/results. Growth packet adaptation reviewed. Preregister native calibration N0 db18a129f3a1021d7d397860372258994957ea47; no product or GT acceptance. Native implementation additive, compiled locally; CI pending.
