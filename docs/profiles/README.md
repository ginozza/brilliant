# Perfiles

| Identificador | Uso | Flujo inicial |
|---|---|---|
| engineering | Software y sistemas | explore |
| ai-ml | Modelos y evaluación | evaluate |
| founder | Emprendimiento | idea |
| operations | Operaciones y negocio | profitability |
| creator-studio | Vídeo | storyboard |
| personal-finance | Presupuesto personal | budget |
| research-lab | Investigación | literature |
| productivity | Planificación | weekly |
| design-studio | Marca, UI y dirección visual | system |
| automation | Flujos y eventos | automate |

Consulta el contrato efectivo con `brilliant profiles inspect engineering`. Lista procedimientos con `brilliant workflows list`. Los flujos de diseño y estrategia son instrucciones especializadas para generar propuestas con un modelo o guiar trabajo manual. Los comandos de dominio se pueden usar aunque el perfil no esté activo.

Prueba `brilliant profiles register stats examples/profile.json`, `brilliant profiles install stats` y `brilliant profiles enable stats`. El manifiesto define agentes como nombre y objetivo separados por barra vertical, y flujos como identificador, índices de agentes desde cero separados por comas y objetivo. Solo se concede read-context. Se admiten dependencies con restricciones PEP 440, conflicts y compatibility para la versión de Brilliant. Los nombres y flujos deben ser únicos. Al desactivar un perfil con `brilliant profiles disable stats` se excluye de ejecuciones. `brilliant --approve profiles remove stats` retira su habilidad conservando el registro. Los proyectos dependientes impiden retirarlo.
