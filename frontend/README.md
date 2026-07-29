# React + Vite

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react) uses [Oxc](https://oxc.rs)
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react-swc) uses [SWC](https://swc.rs/)

## React Compiler

The React Compiler is not enabled on this template because of its impact on dev & build performances. To add it, see [this documentation](https://react.dev/learn/react-compiler/installation).

## Expanding the ESLint configuration

If you are developing a production application, we recommend using TypeScript with type-aware lint rules enabled. Check out the [TS template](https://github.com/vitejs/vite/tree/main/packages/create-vite/template-react-ts) for information on how to integrate TypeScript and [`typescript-eslint`](https://typescript-eslint.io) in your project.
# Frontend Module (frontend/)

React-based user interface enabling responsive upload, dashboard visualization, and report configuration.

## Directory Responsibilities
- Render the main user interface with responsive layouts (desktop & mobile).
- Handle drag-and-drop file upload interactions.
- Communicate with the FastAPI backend endpoints to upload files and fetch dashboard data.
- Draw interactive data visualization charts (bar, pie, summary metrics).

## File Mapping
- `package.json`: Manages npm package dependencies and build scripts.
- `index.html`: Entry-point HTML file.
- `src/main.jsx`: Mounts the React application.
- `src/App.jsx`: Root component coordinating navigation between Upload and Dashboard.
- `src/components/Upload.jsx`: Drag-and-drop file submission component with upload progress.
- `src/components/Dashboard.jsx`: Layout displaying metrics, filters, and records table.
- `src/components/Charts.jsx`: Component using a charting library (e.g., Plotly or lightweight charting wrapper) to visualize metrics.
- `src/styles/style.css`: General layout, color definitions, and standard styles.
- `src/styles/responsive.css`: CSS media queries for full mobile compatibility.
