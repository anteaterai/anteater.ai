# anteater.ai
 
**An AI-powered software debugging assistant**

anteater.ai is a web-based debugging project designed to help developers
identify programming issues, generate corrected implementations, and
produce supporting documentation. Users submit a description of a coding
issue together with their source code and programming language. The
application passes that information to a backend workflow powered by
existing Python-based AI agents.

## Features

-   **Code issue submission:** Describe the problem and provide the code
    that needs debugging.
-   **Programming language selection:** Choose the language associated
    with the submitted code.
-   **AI-assisted analysis:** The Analyst agent examines the issue and
    identifies potential bugs.
-   **Iterative code fixing:** The Fixer agent works through a
    refinement and validation loop.
-   **Generated documentation:** The Documenter agent produces an
    explanation and supporting documentation.
-   **Results interface:** View the corrected code, explanation,
    documentation, and available findings in the React interface.
-   **Project materials:** The website can also present project
    documentation, team information, and a demonstration video.

## Technology Stack

  Component                    Technology
  ---------------------------- ---------------------------------------------------
  Frontend                     React.js
  Frontend development/build   Vite
  Backend API                  Node.js and Express
  AI agent implementation      Python
  Agent framework              Google Agent Development Kit (Google ADK)
  Language model API           Google Gemini API
  Python API layer             FastAPI (if used for the deployed agent endpoint)
  Hosting                      Render (planned/deployment configuration)

## Agent Workflow

The intended debugging workflow uses the project's existing agents:

1.  **Analyst Agent** --- Reviews the user's issue and source code to
    identify potential bugs and code problems.
2.  **Fixer Agent (LoopAgent)** --- Attempts to correct the code and
    repeat the project's validation/refinement process, subject to the
    configured iteration limit.
3.  **Documenter Agent** --- Produces documentation and an explanation
    of the resulting implementation.

The Node.js backend receives requests from the React application and
communicates with the Python agent service. The Python service uses the
configured Google Gemini API credentials when invoking Gemini through
Google ADK.

## Application Flow

1.  The user opens the anteater.ai website.
2.  The user enters an issue description, selects a programming
    language, and submits source code.
3.  React sends the information to the Node.js/Express API.
4.  Express forwards the request to the Python agent API.
5.  The Python workflow runs the Analyst, Fixer, and Documenter agents.
6.  The agent service returns the debugging results to Express.
7.  React displays the corrected implementation, explanation,
    documentation, and any returned findings.

## Project Structure

The exact directory layout may vary depending on how the frontend and
Python agents are organized. A possible layout is:

``` text
anteater-ai/
├── public/
│   ├── project-plan.pdf
│   └── team-photo.webp
├── src/
│   ├── App.jsx
│   ├── main.jsx
│   └── styles.css
├── server/
│   ├── index.js
│   └── agentAdapter.js
├── agents/
│   ├── main.py
│   ├── requirements.txt
│   └── ... existing Google ADK agent modules ...
├── index.html
├── package.json
├── vite.config.js
└── README.md
```

This is an illustrative structure. Update it to reflect the actual files
and folders in the repository.

## Prerequisites

Install the following before running the application locally:

-   Node.js and npm
-   Python 3
-   The Python dependencies required by the existing agents
-   A Google Gemini API key configured for the Python agent environment

## Local Development

### 1. Clone the repository

``` bash
git clone https://github.com/anteaterai/anteater.ai.git
cd anteater.ai
```

Replace the placeholders with the repository URL and directory name.

### 2. Install the Node.js dependencies

From the directory containing the frontend `package.json`, run:

``` bash
npm install
```

### 3. Install the Python dependencies

Move into the Python agent directory and install its dependencies:

``` bash
cd agents
pip install -r requirements.txt
```

Use the actual path to the Python requirements file if your repository
is organized differently.

### 4. Configure environment variables

Configure the variables required by the services. For example:

**Python agent service:**

``` env
GOOGLE_API_KEY=your_google_gemini_api_key
AGENT_API_KEY=your_private_service_secret
```

**Node.js backend:**

``` env
AGENT_SERVICE_URL=http://localhost:8000
AGENT_API_KEY=your_private_service_secret
PORT=3001
```

The `AGENT_SERVICE_URL` is the address of the Python agent API; it is
not the Google API key. The `GOOGLE_API_KEY` authenticates the Python
application with Google's Gemini API. The internal `AGENT_API_KEY` is a
separate secret used to protect communication between the Node.js and
Python services.

Create local `.env` files as appropriate for each service. Do not commit
`.env` files, API keys, or other secrets to GitHub.

### 5. Start the Python agent API

If the Python service exposes a FastAPI application named `app` in
`main.py`, start it with:

``` bash
uvicorn main:app --reload --port 8000
```

The API should expose the endpoint expected by the Node.js adapter.
Confirm the actual endpoint and request/response format in the Python
implementation.

### 6. Start the React and Node.js application

In the frontend/backend project directory, run:

``` bash
npm run dev
```

Open the local Vite address shown in the terminal, typically:

``` text
http://localhost:5173
```

The development server should proxy API requests to the Express server
according to the project's Vite configuration.

## API Integration

The frontend communicates with the Express backend through an endpoint
such as:

``` text
POST /api/debug
```

A typical request contains:

``` json
{
  "issue": "Describe the programming issue",
  "code": "Paste the source code here",
  "language": "JavaScript"
}
```

The Express backend forwards the request to the Python agent service.
The exact Python endpoint and response schema must match the
implementation in `server/agentAdapter.js` and the Python API.

A possible response format for the frontend is:

``` json
{
  "fixedCode": "Corrected source code",
  "explanation": "Explanation of the identified issue and correction",
  "documentation": "Generated documentation",
  "lintPassed": true,
  "iterations": 1,
  "issues": [
    {
      "severity": "error",
      "message": "Description of a detected issue",
      "line": 3
    }
  ]
}
```

The fields above describe the expected integration contract for the UI;
adapt them if the existing agents return a different structure.

## Deployment

The application can be deployed as two services on a hosting platform
such as Render:

### Web application service

The Node.js service hosts the Express API and the built React frontend.

Typical build command:

``` bash
npm install && npm run build
```

Typical start command:

``` bash
npm start
```

Configure the production environment variables, including the deployed
Python service URL and the shared internal service secret.

### Python agent service

Deploy the Python API as a separate web service.

Typical build command:

``` bash
pip install -r requirements.txt
```

Typical start command:

``` bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```

Configure `GOOGLE_API_KEY` and the internal service secret in the
hosting provider's environment settings. Keep credentials out of source
control.

The hosting configuration must match the repository's actual root
directories, entry-point filenames, and service architecture. Free
hosting plans may have sleep, resource, and usage limitations.

## Security Considerations

-   Never expose the Google Gemini API key in frontend code.
-   Do not commit API keys, passwords, or `.env` files to GitHub.
-   Protect the Python agent endpoint with authentication.
-   Validate incoming request data and limit request sizes.
-   Do not execute arbitrary user-submitted code directly on the web
    server.
-   If code execution or testing is part of the agent workflow, use an
    isolated environment with appropriate timeouts and resource limits.
-   Avoid logging API keys or sensitive submitted source code.

## Project Documentation and Demonstration

The website may include additional project presentation materials, such
as:

-   The project plan PDF
-   Team image or project credits
-   Project demonstration video

Update the asset filenames and links in the frontend if these materials
change.

## Troubleshooting

  -----------------------------------------------------------------------
  Problem                             Things to check
  ----------------------------------- -----------------------------------
  Frontend cannot reach the backend   Confirm the Express server is
                                      running and the frontend API
                                      URL/proxy is correct.

  Node.js cannot reach the Python     Check `AGENT_SERVICE_URL`, the
  service                             deployed Python service status, and
                                      the endpoint path.

  Python returns an authentication    Confirm the Node.js and Python
  error                               `AGENT_API_KEY` values match.

  Gemini authentication fails         Check that `GOOGLE_API_KEY` is set
                                      in the Python service environment
                                      and is valid.

  Agent response is missing fields    Ensure the Python response matches
                                      the schema expected by
                                      `agentAdapter.js` and React.

  Deployment fails                    Review the hosting logs, build
                                      command, start command, root
                                      directory, and dependency files.
  -----------------------------------------------------------------------

## Project Status

This README describes the intended application architecture and setup
based on the project implementation discussed by the team. Confirm the
actual agent entry points, API contract, directory structure, and
deployment settings against the current repository before treating the
example commands as final.

------------------------------------------------------------------------

**anteater.ai --- AI-assisted debugging, code correction, and
documentation.**
