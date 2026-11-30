# G03-A01 — Preregistro: unión estructural localizada con transferencia física
2026-11-30. G.03, O1/O3/R1,R3,R6; banco analítico instrumental anterior a ensayo de backend. H1: en unión rígida instantánea inelástica de dos discos libres planos, proyectar al movimiento rígido común conserva masa y momentos lineal/angular y cierra energía mediante disipación explícita; preservar velocidad/rotación del receptor no garantiza esos balances. H0: proyección no satisface referencia o control ingenuo indistinguible en casos de transferencia. No es hipótesis de vida ni de motor definitivo.
## Frontera y ley
Dos discos uniformes con centros separados por 2 m, radios 1 m, masas mA=2 kg, mB=1 kg, inercia propia I_i=m_i*r_i^2/2; plano sin gravedad ni fuerzas externas durante evento; ambos son materia existente en sistema ampliado (receptor y entorno). Contacto tangente exacto; no penetración ni movimiento instantáneo de centros. Unión ideal irreversible, energía de construcción b=.25 J debitada de reserva del receptor, contabilizada como calor adicional (ley sintética, no química ni energía de enlace modelada). No hay coste si rechazo. Transferir disco exterior a receptor; no crear masa. Estado rígido agregado M=mA+mB, C=sum(m_i*x_i)/M, I=sum(I_i+m_i*|x_i-C|^2), P=sum(m_i*v_i), L=sum(I_i*w_i+(x_i-C)×m_i*v_i), V=P/M, w=L/I. K0=sum(.5*m_i*|v_i|^2+.5*I_i*w_i²); K1=.5*M*|V|²+.5*I*w². Q=K0-K1+b, no clipping. Ledger: K0+R0 = K1+R1+Q; Q>=b (tolerancia). Momento angular sobre origen global también contrastado. Control ingenuo copia vA,wA al compuesto con COM nuevo, contabiliza el mismo débito y calcula residual; no ajustar para ocultar fallos. Este modelo no pretende simular el impacto previo ni la cinética de unión.
## Casos deterministas congelados
A=(0,0), B=(2,0) salvo remoto B=(3,0). R0=1 J salvo sin energía R0=0. Velocidades (vx,vy); w rad/s.
| id | vA | vB | wA,wB | referencia V,w, pérdida K |
|---|---|---|---|---|
| rest | 0,0 | 0,0 | 0,0 | (0,0),0,0 |
| translate | 1,2 | 1,2 | 0,0 | (1,2),0,0 |
| normal | 1,0 | -1,0 | 0,0 | (1/3,0),0,4/3 |
| tangent | 0,0 | 0,3 | 0,0 | (0,1),24/25,27/25 |
| corotate | 0,-2/3 | 0,4/3 | 1,1 | (0,0),1,0 |
| remote | 0,0 | 0,0 | 0,0 | rechazo por separación |
| no-energy | 0,0 | 0,0 | 0,0 | rechazo por R0 |
| unavailable | 0,0 | 0,0 | 0,0 | rechazo por material exterior no disponible |
Los tres rechazos deben conservar estado completo, sin débito. Contacto: distancia <=rA+rB y >=rA+rB (tolerancia 1e-12 m); no resolver penetración en banco. Material no disponible significa disco no autorizable para incorporación (sigue en entorno, no se borra).
## Métricas y criterios
Referencia explícita para aceptación M=3 kg,C=(2/3,0)m,I=25/6 kg m²; R1=.75J; P y L sobre origen, K y Q; geometría dos discos sin teletransporte. Tolerancia absoluta 1e-12 en cada magnitud SI de escala O(1): doble precisión, decenas de operaciones, margen >1000 eps; no extrapolable a motores dinámicos. C1 cinco aceptados coinciden con V,w,pérdida,K,geometría/inercia y ledger de referencia, masa/exterior contabilizados; C2 P,L global, energía y Q>=b; C3 tres negativos inmutables; C4 ingenuo conserva en reposo/traslación y viola al menos momento en normal y tangencial, registrar residuales (si conserva accidentalmente energía no salva criterio); C5 repetición determinista exacta de salida científica. Sin tuning, una réplica de cálculo no es muestra independiente. Ninguna inferencia sobre rendimiento del mundo. 
## Ejecución
Python stdlib únicamente o JS stdlib equivalente, fijar implementación antes de ejecución; CPU gratuito, un proceso, <10 s y <128 MiB objetivo instrumental por corrida, timeout 10 s en runner si disponible, registrar entorno y tiempo/RSS reales o declarar métrica inaccesible. Guardar código/config (matriz en código), salida completa, hash y versión/entorno; comparar con referencias preregistradas. Si sólo entorno sin RSS disponible, no declarar C de rendimiento; repetir en runner con instrumentación antes de concluir coste. Evaluador separado del mecanismo, autoevaluación no independiente; fallo no implica descartar toda familia. 
