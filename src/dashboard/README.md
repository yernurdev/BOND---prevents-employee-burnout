# Web dashboard

React + TypeScript + Vite app with separate pages for employees, team leads and HR. It gets all data from the gateway.

Architecture: [section 3.3](../../docs/architecture.md#33-web-dashboard-react--typescript--vite). Design: [prototype](https://bond-ui-prototype.vercel.app/), its colors are in [`src/styles.css`](src/styles.css) and [`src/theme.ts`](src/theme.ts).

## Run

Needs Node.js 20.19+. The backend must run ([README](../../README.md#first-start)).

```bash
make setup                       # from the repository root
cd src/dashboard && npm run dev  # http://localhost:5173
```

The address of the API is `VITE_API_BASE_URL` in the `.env` of the repository root.

## Structure

| Path          | What is there                                                                        |
| :------------ | :----------------------------------------------------------------------------------- |
| `src/App.tsx` | Pages and their addresses                                                            |
| `src/api`     | Requests to the gateway. Every failure is an `ApiError` with the code of the backend |
| `src/layout`  | Navigation bar around the pages                                                      |
| `src/pages`   | One file per page                                                                    |

## Checks

```bash
npm test
npm run lint     # ESLint, Prettier, TypeScript
npm run build
```
