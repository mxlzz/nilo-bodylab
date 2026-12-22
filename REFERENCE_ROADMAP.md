# BodyLab — plan operativo de referencia (D007)
2026-12-09. Vigente para ejecución; ROADMAP.md histórico mantiene requisitos/gates. D003 intacto. Objetivo: software funcional que construya y mantenga cuerpos físicamente diversos para Nilo y sus habitantes; no una sola especie.

| Campaña | Artefacto y criterio de salida | Correspondencia |
|---|---|---|
| B0 | Evidencia previa conservada, A02 cerrada cuando readback pase, selección basada en capacidad/coste/licencia. No nuevo gate administrativo. | T01–T03, T04-A01/A02 |
| B1 | Referencia ejecutable que avanza por pasos causales, metabolismo sostenido con recursos y privación, observaciones locales, actuador externo con coste y sin política, estado persistente. Versiones mínimas acumulativas, comparación con controles y horizonte basado en agotamiento, no .06s. | T04, O1/O3/O5/O6/O10 |
| B2 | Plantillas, instancias y escena independientes, al menos dos geometrías activas funcionalmente diferentes y combinación reservada con leyes comunes. | T02/T03 transferidos, T04, O2/O6/O9 |
| B3 | Crecimiento/daño/reparación/desarrollo dentro de vida, controles fijo/P y privación, pérdida irreversible de mantenimiento integral bajo operaciones declaradas; sin contador. Persistencia después de cambios. | T04, O3/O4/O5/O7 |
| B4 | Coexistencia real de cuerpos activos diversos, recursos finitos y contacto, aislamiento, perturbaciones y coste medido. | T04/T05, O8/O9 |
| B5 | Paquete reproducible e interfaces versionadas con sustitutos, dominio PC explícito validado, generalización reservada, candidato Nilo y auditoría GT contra todos O1–O10. No integración efectiva sin autorización. | T05/T06/T07, O9/O10/GT |

B1.0 primer corte de entrega: base rígida planar ya ejecutada T01-C01, intérprete V01-A01a y compilador G07, sin controlador de metas ni cronograma de crecimiento/actuación. Sustituir el driver experimental por interfaz de vida de pasos y observación, separación declarativa del cuerpo y ambiente, cuatro contrastes de recursos y reserva inicial con horizonte de agotamiento. Reusar estado nativo para restauración fija si resulta aplicable; no afirmar compatibilidad con schema5/A02. B1.1: acción externa con trabajo/energía y perturbación física, sin temporizador de fixture (comparar K01 primitives/otras arquitecturas); B1.2: integrar persistencia y daño/mantenimiento según brecha; B1 no se acepta hasta cumplir salida. P crecimiento y X posteriormente; no escoger morfología final. Las versiones no son gates de mera administración y pueden agruparse en un mismo ciclo. No repetir bancos completos históricos si no cambian mecanismos. D005/D006 vigentes.

2026-12-09: B0 A02 final readback passed; B1.0 executable source/CLI and grouped evaluator implemented. Coarse runner activated, acceptance pending. No further legacy expansion.

2026-12-09: B1.0 coarse runner passed all frozen criteria; lossless archive committed and clean readback activated before fine. [Rust screen](evidence/D007-rust-screen.md): retain Python/MuJoCo, revisit own-code kernels when measured need exists; no new gate or dependency.

2026-12-09: B1.0 coarse archived acceptance confirmed in clean runner; fine activation under frozen protocol, B1.0 remains open.

2026-12-09: B1.0 fine runner passed, 39600 total steps, both resolutions reproduce analytic outcomes. Fine archive committed and clean readback activated before B1.0 final acceptance.

2026-12-09: [B1.0 acceptance](audits/B1.0.md) after exact complete archive and reaction refinement checks; first functional reference accepted within co-moving fixed-body domain. [B1.1 protocol](experiments/B1.1/protocol.md) introduces ideal local contact impulse and external perturbation without new morphology/motor/dependencies; B1.2 must validate active-state persistence and remaining maintenance gap. No B1.1 run yet.

2026-12-09: B1.1 reference/active.py and interactive run_active.py, isolated worker and scalar evaluator implemented; coarse activated. B1.0 source unchanged; no accepted actuation yet. Active-state persistence deferred explicitly to B1.2.

2026-12-10: B1.1 coarse runner passed all frozen criteria; archive committed and clean verification activated before fine. Active checkpoint remains B1.2 gap.

2026-12-10: B1.1 coarse stored verification passed; fine activated under frozen protocol and exact original runtime/evaluator. B1.1 remains open until both archived resolutions and signature/admission agreement verified.

2026-12-10: B1.1 fine runner passed; 72000 total native steps, exact neutral and replay controls, both terminal/admission outcomes match. Fine evidence committed, clean readback and cross-resolution signature comparison activated before B1.1 acceptance.

2026-12-10: [B1.1 restricted acceptance](audits/B1.1.md), both archives and cross-dt agreement verified. B1.2 active persistence and remaining maintenance gap next; B1/GT open.

2026-12-10: [B1.2 screen](evidence/B1.2-component-screen.md) and [preregistered grouped protocol](experiments/B1.2/protocol.md): active checkpoint and finite operation-induced wear/repair, frozen predecessor comparator. No run yet.

2026-12-10: B1.2 successor runtime, interactive checkpoint CLI and isolated worker implemented. Evaluator and guarded run next; no native result.

2026-12-10: B1.2 grouped independent oracle and guarded public coarse runner activated, 2735 planned steps. No acceptance yet.

2026-12-10: B1.2 coarse passed all criteria; lossless evidence transferred, clean verification activated before fine. B1 remains open.

2026-12-10: B1.2 coarse archive clean readback passed; fine resolution activated under unchanged scientific source and protocol. B1.2/B1 remain open until final evidence.

2026-12-10: B1.2 fine native run passed; both resolutions agree in terminal states, actions and ledger. Fine archive committed; full clean readback and reaction-signature comparison before B1.2/B1 acceptance.

2026-12-10: [B1.2 acceptance](audits/B1.2.md) and [B1 exit audit](audits/B1.md): both resolutions and archives verified. B1 accepted within tested fixed-body domain; B2 active diversity next, preserve fixed comparator and active persistence/maintenance; GT open.

2026-12-10: [B2 screen](evidence/B2-component-screen.md) and [grouped protocol](experiments/B2/protocol.md) frozen before implementation. Active structural/functional diversity and held-out composition, preserve B1 overlap, no new dependencies. No B2 result.

2026-12-10: B2 declarative body runtime, interactive CLI and isolated worker implemented; scalar evaluator and native validation next. No result yet.

2026-12-10: B2 independent scalar evaluator and guarded free coarse run activated, 7875 planned steps. No acceptance yet.

2026-12-10: B2 coarse native run passed all frozen criteria including held-out composition. Archive committed; coarse clean readback and conditional fine grouped in one workflow (fine only after gate success), avoiding administrative turns without reducing evidence. B2 remains open.

2026-12-10: B2 grouped coarse readback and fine passed, all native criteria and exact cross-dt summary agreement. Fine archive committed; final clean readback/refinement before closing B2 and advancing B3. No additional fixed morphology variants planned.

2026-12-10: [B2 restricted capability acceptance](audits/B2.md), both archived resolutions and full signatures verified. B3 life-cycle campaign next; no further fixed geometry expansion without evidence of need.

2026-12-10: [B3 screen](evidence/B3-component-screen.md) and [grouped life-cycle protocol](experiments/B3/protocol.md) frozen. Reuse paid native material incorporation, finite wear/repair and closure reasoning; no scripted growth, no new dependencies. Implementation next; no result.

2026-12-10: B3 developing body runtime and interactive CLI/worker implemented; local growth and dynamic-state persistence, no execution yet.

2026-12-10: B3 grouped independent physical/chemical and closure evaluator implemented; coarse validation activated, 4838 planned steps. No B3 result.

2026-12-11: [B3 initial failure](evidence/B3-initial-coarse-failure.md) retained; typed negative witness evaluator correction only, unchanged physical campaign repeated once. No acceptance yet.

2026-12-11: B3 R01 coarse passed all criteria. Archive committed; clean coarse readback and conditional fine grouped without reducing evidence. B3 remains open.

2026-12-11: B3 coarse stored and fine passed; exact cross-dt summary agreement, fine archive committed; final clean verification before closing B3 and advancing coexistence.

2026-12-11: [B3 restricted acceptance](audits/B3.md), both archived resolutions and full life-cycle signatures verified. B4 coexistence next; no more isolated growth expansion without discriminating need.

2026-12-11: [B4 screen](evidence/B4-component-screen.md) and [grouped coexistence protocol](experiments/B4/protocol.md) frozen; shared stock, growth/actuation and native impact, explicit allocation/ownership. Implementation next, no result.

2026-12-11: B4 shared runtime and CLI/worker implemented, independent evaluator and coarse validation next; no execution yet.

2026-12-11: B4 grouped scalar oracle and native collision impulse checks implemented; free coarse validation activated. No B4 result.

2026-12-11: B4 initial preflight rejected added example file; source guard corrected, no native result, frozen grouped validation reactivated.

2026-12-12: [B4 R01 projection failure and R02](evidence/B4-R01-projection-failure.md): native modes completed, exact predecessor check failed. Static input representation correction and first-difference diagnostic; unchanged scientific matrix/criteria and frozen runtime/worker. Coarse R02 activated, B4/GT remain open.

2026-12-12: [B4 R02 failure and R03](evidence/B4-R02-boundary-failure.md): first 19 predecessor rows exact; growth-step instrumentation mismatch. Correct observation boundary and add aggregate case diagnostics, no scientific relaxation. R03 coarse activated; B4/GT remain open.

2026-12-12: [B4 coarse R03 runner review](evidence/B4-coarse-runner-review.md): all ten scenarios and exact predecessor, 5320 native steps, 15 restores and 25 negatives passed. Archive transferred; clean readback and conditional fine grouped under unchanged criteria. B4/GT remain open.

2026-12-12: [B4 fine runner review](evidence/B4-fine-runner-review.md): coarse stored and fine native passed; summary refinement passed, fine archive transferred; final clean full-signature validation activated before B4 acceptance.

2026-12-12: [B4 restricted acceptance](audits/B4.md), full archived signatures and refinement passed. [B5 screen](evidence/B5-component-screen.md) and [package/holdout protocol](experiments/B5/protocol.md): deterministic source bundle, heldout new composition and CLI exact restart; grouped baseline activated. Shared scale transfer, PC and GT open.

2026-12-12: [B5 baseline runner review](evidence/B5-baseline-review.md) passed package and heldout both dt; archive committed. [B5 scale protocol](experiments/B5/scale-protocol.md) preregisters shared multi-donor resource profile, independent oracle and N64 performance threshold; implement and group archive readback with conditional scale. B4 profile retained, GT open.

2026-12-12: B5 scale runtime, isolated worker and scalar evaluator implemented; clean baseline readback and grouped conditional scale activated. Current population profile fixed and co-moving, not equivalent to B4 growth/actuation/impact. No result yet.

2026-12-12: [B5 population runner review](evidence/B5-scale-review.md) passed correctness and N64 throughput. Archive transferred; [product protocol](experiments/B5/product-protocol.md) groups final readback, explicit host facade and reproducible combined package. Dynamic and population profiles remain distinct; actual PC/GT open.

2026-12-12: [scale stored acceptance and product R01](evidence/B5-product-R01.md): scale archive and full verdict confirmed; product initial example config failure retained, corrected missing D1 identity and added frozen-case preflight. Product/PC/GT still open.

2026-12-12: [B5 product R01 runner review](evidence/B5-product-runner-review.md): all three cases passed, deterministic bundle and exact facade parity. Complete archive transferred; clean stored verification activated before restricted package acceptance. Actual PC and GT remain open.

2026-12-12: [B5 restricted product acceptance and GT gap triage](audits/B5-product.md): clean stored parity and package verified. B5/GT remain open; next reproducible actual-PC benchmark preparation and discriminating active-community composition screen. No integration.

2026-12-12: [B5 GT gap screen](evidence/B5-GT-gap-screen.md) selects incremental active shared composition over cap removal or engine rewrite. [PC baseline instructions](experiments/B5/PC.md) and protocol/driver prepared, hosted smoke activated; actual PC pending. Next smoke review and dynamic successor preregistration.

2026-12-12: [hosted PC baseline smoke](evidence/B5-PC-smoke-review.md) passed; actual PC pending. [Group D protocol](experiments/B5/dynamic-protocol.md) frozen before code, bounded common-scene active composition and controls. Next successor implementation and grouped smoke readback/coarse validation.

2026-12-12: [B5-D successor source](evidence/B5-dynamic-source.md) and isolated worker implemented, prior profiles unchanged. Independent evaluator and grouped smoke readback/coarse runner next; no native result.

2026-12-12: [B5-D grouped activation](evidence/B5-dynamic-activation.md): independent evaluator and guarded PC smoke readback/conditional coarse native validation activated; no result yet.

2026-12-12: [B5-D initial failure and R01](evidence/B5-dynamic-initial-failure.md). PC hosted archive accepted; initial dynamic capture incomplete despite green CI. Bounded adapter/status correction and same coarse matrix activated; no scientific acceptance.

2026-12-12: [B5-D R01 coarse review](evidence/B5-dynamic-coarse-review.md) all seven scenarios passed. Archive transferred; clean coarse readback gates conditional fine under unchanged protocol. GT/actual PC open.

2026-12-12: [B5-D fine review](evidence/B5-dynamic-fine-review.md) both resolutions pass, coarse stored accepted, compact cross-dt fields exact. Fine archive transferred; final full stored refinement before restricted acceptance. Next functional gap: active scale and physiological composition, not further isolated axial fixtures.

2026-12-12: [B5-D restricted acceptance](audits/B5-dynamic.md), full stored refinement PASS. [B5-E gap screen](evidence/B5-E-gap-screen.md) and [grouped lifecycle/active scale protocol](experiments/B5/lifecycle-protocol.md) frozen: repeated paid local incorporation, shared wear/repair/closure and N64 measured active workload. Next runtime/evaluator; GT and actual PC open.

2026-12-12: [B5-E runtime source](evidence/B5-E-runtime-source.md) implemented on accepted B5-D, evaluator/worker and grouped validation next. No native result.

2026-12-12: [B5-E evaluator activation](evidence/B5-E-evaluator-activation.md), grouped coarse correctness and conditional active scale, no result yet.

2026-12-12: [B5-E coarse and initial scale review](evidence/B5-E-coarse-and-scale-initial-review.md), coarse passed, active evaluator failed endpoint; R01 offline and conditional fine activated. No scale acceptance.

2026-12-12: [B5-E fine and scale R01 review](evidence/B5-E-fine-and-scale-R01-review.md): coarse stored/fine and active N64 correctness passed; performance failed (0.678x real time). Fine archive transferred, full stored refinement activated; next bounded profiling, no change to threshold. Actual PC/GT open.

2026-12-12: [B5-E restricted correctness acceptance](audits/B5-E.md); active N64 performance failed. [Frozen profile protocol](experiments/B5/lifecycle-profile-protocol.md) activated; actual PC and GT open.

2026-12-12: [B5-E profile review](evidence/B5-E-profile-review.md); variable hosted performance, unused witness construction identified. [Bounded optimization protocol](experiments/B5/lifecycle-optimization-protocol.md) with unchanged physics, grouped coarse and paired scale activated. Actual PC and GT open.

2026-12-12: [B5-E-O group](evidence/B5-E-opt-group-review.md) exact coarse and paired active performance pass. Conditional fine and refinement activated; actual PC and GT open.

2026-12-12: [B5-E-O fine review](evidence/B5-E-opt-fine-review.md): clean group and fine regression passed, full signatures exact. Fine archive transferred; final offline verification activated. Product and actual PC/GT open.

2026-12-13: [B5-E-O restricted acceptance](audits/B5-E-O.md), final clean archived verification PASS. [B5-F lifecycle package protocol](experiments/B5/lifecycle-product-protocol.md) frozen before implementation; reuse product bundle/facade and exact direct/restart parity. No further optimization absent measured need. Actual PC/GT open.

2026-12-13: B5-F lifecycle package source and grouped extracted parity runner activated; existing API/runtime unchanged. No native result. Actual PC/GT open.

2026-12-13: [B5-F runner review](evidence/B5-F-runner-review.md) PASS; complete archive transferred, final offline readback activated. [Actual-PC lifecycle protocol](experiments/B5/pc-lifecycle-protocol.md) frozen, reuse existing active-scale and extracted package tests. Actual PC/GT open.

2026-12-13: [B5-F restricted product acceptance](audits/B5-F.md), final stored parity and package verified. Actual-PC lifecycle driver and hosted smoke activated under frozen protocol; 7700 planned steps. No actual PC or GT claim.

2026-12-13: [Hosted lifecycle PC smoke review](evidence/B5-PC-lifecycle-smoke-review.md) PASS; full archive transferred, final offline verification activated. [GT preliminary triage](evidence/GT-capability-gap-triage.md) identifies repeatable situated actuation/contact renewal as priority for mechanism screen. Actual PC/GT open; no new physics experiment yet.

2026-12-13: [Hosted lifecycle final stored acceptance](evidence/B5-PC-lifecycle-smoke-stored-review.md), exact frozen active/product/aggregate PASS, zero native steps; actual PC and GT open. Next bounded mechanism screen for repeatable situated paid actuation/contact renewal; no new physics protocol yet.

2026-12-13: [Repeatable actuation screen](evidence/B5-repeatable-actuation-screen.md) completed; select bounded native physical contact renewal with ledgered external perturbation, no reset or policy. Next preregistration; no new native experiment yet. Actual PC/GT open.


2026-12-13: [B5-R restricted acceptance](audits/B5-R.md), both permanent archive checks and exact refinement PASS. [Composition gap](evidence/B5-R-composition-gap.md) prioritizes bounded cumulative lifecycle/repeatable successor rather than additional isolated axial variation. GT and actual PC open.

2026-12-20: [B5-MP restricted acceptance](audits/B5-MP.md), Session/7 exact permanent readback PASS. Next force-bearing recovery/growth composition mechanism screen; actual PC/GT open.

2026-12-22: [Recovery/growth analytic screen](evidence/B5-recovery-growth-analytic.md) executed; sequential finite-contact feasibility next, no native acceptance.
