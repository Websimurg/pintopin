# Pintopin AI Orchestrator

Pintopin provides a FastAPI-based orchestration layer that combines the capabilities of multiple AI providers (e.g., Bolt, Windsurf, MiniMax) into a single endpoint. The project is designed to help non-technical builders assemble complex multi-agent flows while still being able to extend functionality when needed.

## Features
- Provider abstraction that normalizes chat and tool-calling requests across Bolt DIY/Bolt New, Windsurf, and MiniMax-like services.
- Workflow manager for chaining multiple agents together with shared context and tool execution.
- FastAPI app exposing routes for interactive chat, workflow execution, and provider capability discovery.
- Opinionated orchestrator flow that blends Bolt, Windsurf, and MiniMax perspectives into a single project blueprint.
- Mock fallbacks when provider API keys are not configured so the interface can still be explored locally.

## Getting Started

1. **Install dependencies**
   ```bash
   pip install -e .[dev]
   ```

2. **Configure environment variables**

   Create a `.env` file or export the following variables before running the server:
   - `BOLT_API_KEY`
   - `WINDSURF_API_KEY`
   - `MINIMAX_API_KEY`

   The application will automatically fall back to deterministic mock responders when keys are absent.

3. **Run the API server**
   ```bash
   uvicorn pintopin.main:app --reload
   ```

4. **Explore the API**
   Visit `http://localhost:8000/docs` for the interactive Swagger UI. From there you can:
   - Discover provider capabilities (`/providers`)
   - Initiate a multi-provider chat session (`/chat`)
   - Execute a workflow definition with chained steps (`/workflow/run`)
   - Generate an AI-orchestrated product blueprint (`/orchestrate/project`)

## Development

- Run the formatting/type checks (none configured yet) and the test suite:
  ```bash
  pytest
  ```

- Extend providers by implementing new classes in `pintopin/providers/`.
- Add tools and complex orchestrations inside `pintopin/workflows/`.

## License

MIT
