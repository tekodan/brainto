# Recurso: Stack de IA y Modelos

- **Modelo Principal:** `gemini-3.5-flash-lite` (vía proveedor Gemini) por eficiencia y velocidad.
- **Modelo Secundario / Delegación:** `gemini-3.1-flash-lite`.
- **Fallback / Proveedores alternativos:**
  - OpenRouter (`deepseek/deepseek-v4.1-flash-1017`).
  - Custom Baudi (`baudi:latest` @ `100.118.172.23:11434/v1`).
  - Custom Qwen (`qwen3.5-2b` @ `127.0.0.1:8080/v1` vía rkllama).
- **Regla de Gasto:** Máximo $2 USD/día.
