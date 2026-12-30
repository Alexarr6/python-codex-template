# Context7 opcional para Codex

La plantilla funciona sin MCP. Este directorio es un ejemplo inactivo. Al exportarlo
con `--context7` solo se copian estas instrucciones y [el fragmento TOML](config.toml).
No instala herramientas, no inicia conexiones y no cambia tu configuración.

## Activación por usuario

1. Consulta `codex mcp list` y revisa los complementos activos. Si ya tienes Context7,
   reutilízalo y evita registrar otro servidor.
2. Si quieres usar una clave existente, facilita la variable `CONTEXT7_API_KEY` al
   proceso de Codex mediante tu gestor de secretos. No imprimas su valor ni lo
   guardes en el repositorio. La aplicación de escritorio puede tener un entorno
   distinto del terminal.
3. Con Codex cerrado, incorpora solo la tabla de [config.toml](config.toml) a tu
   `~/.codex/config.toml`, o al fichero de usuario de tu `CODEX_HOME` personalizado.
   Conserva el resto de la configuración. No dupliques la tabla. El ejemplo limita
   la conexión a las dos herramientas de documentación.
4. Abre otra sesión. Comprueba el registro con `codex mcp get context7` y verifica
   la conexión pidiendo una consulta pública, por ejemplo sobre el parámetro
   `tmp_path` de pytest. El registro por sí solo no demuestra que la autenticación
   funcione. Para revertirlo, retira únicamente la tabla que añadiste.

Si prefieres OAuth, usa esta alternativa **en lugar** del fragmento anterior,
siempre que tu cliente admita el flujo y no haya otra entrada de Context7.

```bash
codex mcp add context7 --url https://mcp.context7.com/mcp/oauth
codex mcp login context7
```

Si el primer comando ya completó el inicio de sesión, omite el segundo. No hace falta
activar Context7 para ejecutar las pruebas ni la CI. Usa fuentes oficiales si la
consulta no está disponible. Envía únicamente preguntas genéricas sobre bibliotecas
públicas. No envíes código, rutas, trazas ni datos privados.

Referencias de [Context7 para Codex](https://context7.com/docs/clients/codex) y
[configuración de MCP en Codex](https://developers.openai.com/codex/mcp/).
