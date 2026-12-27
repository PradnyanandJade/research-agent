# Frontend

The React and TypeScript app is in `frontend/`. It provides sign-in, research
task creation, task progress, source and agent activity views, and a report
library.

## Requirements

- Node.js and npm
- A running API and Keycloak instance
- A configured Keycloak realm, clients, and user

## Configure Keycloak

1. Start local Keycloak from the repository root:

   ```powershell
   docker compose up -d keycloak
   ```

   The current Compose file uses `admin` / `admin` for its bootstrap admin.
   This is for local development only; change it before using the service in a
   shared or production environment.

2. Create the `research-agent` realm.
3. Create an API client with client ID `research-agent-api` to identify the API
   audience.
4. Create the frontend client `research-agent-frontend` as a **public** client:
   enable Standard Flow, keep client authentication off, and use PKCE with
   `S256`.
5. Add `http://localhost:5173/*` as a valid redirect URI and
   `http://localhost:5173` as a web origin for the frontend client.
6. Add an **Audience** protocol mapper to the frontend client's dedicated scope.
   Set **Included Client Audience** to `research-agent-api` and enable **Add to
   access token**. The API validates this audience.
7. Create a Keycloak user and set their password.

The frontend is a browser app and must not contain a client secret.

## Configure and run

Copy `frontend/.env.example` to `frontend/.env` and adjust the URLs or IDs if
your local setup differs:

```dotenv
VITE_API_URL=http://localhost:8000
VITE_KEYCLOAK_URL=http://localhost:8080
VITE_KEYCLOAK_REALM=research-agent
VITE_KEYCLOAK_CLIENT_ID=research-agent-frontend
```

Then run:

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`. The frontend uses the Keycloak access token as a
bearer token for API requests and refreshes it when needed.

Create and preview a production build with:

```powershell
npm run build
npm run preview
```

The API allows the local Vite origins by default. For another frontend origin,
add it to the backend's `CORS_ORIGINS` setting.
