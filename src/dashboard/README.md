# Web dashboard

React + TypeScript + Vite app with separate pages for employees, team leads and HR. It gets all data from the gateway.

Architecture: [section 3.3](../../docs/architecture.md#33-web-dashboard-react--typescript--vite). Design: [prototype](https://bond-ui-prototype.vercel.app/), its colors are in [`src/styles.css`](src/styles.css) and [`src/theme.ts`](src/theme.ts).

## Run

`make up` starts the built dashboard together with the backend at http://localhost:5173 ([README](../../README.md#first-start)). To change the code, stop that container and run the development server (Node.js 20.19+):

```bash
make setup                       # from the repository root
docker compose stop dashboard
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

## Login

The test accounts are in [src/backend/README.md](../backend/README.md#database). The token is kept in `sessionStorage`: a reload does not sign the user out, closing the tab does. It is valid for 15 minutes, then the page gets a new one with the refresh cookie (7 days). A new tab signs in from the same cookie. Signing out closes all tabs.

Hiding a page from a role is only for convenience. The backend checks every request.

## Pages

The pages: **My day** (one day in 5-minute bars), **Trend** (7 or 30 days of one signal) **Your data** (what is collected, stop collecting, download as CSV or JSON, delete) and **Team** for managers and HR (averages of at least 5 people). "Usual" is the range of your own last 28 days, shown from 5 days on. It is simple statistics in [`src/data/usual.ts`](src/data/usual.ts), not the risk level of the ML module.

The pages ask `GET /me/trend` and `GET /me/windows` once a minute, so a new batch is visible within 60 seconds (NFR-08).

| My day says                        | When                                                     |
| :--------------------------------- | :------------------------------------------------------- |
| Welcome to BOND                    | No data at all, with the steps to start the agent        |
| Nothing recorded                   | The server has nothing for this day                      |
| Not enough data                    | Less than one hour of usable windows (FR-10)             |
| BOND is learning your usual rhythm | Fewer than 5 earlier days with enough data (FR-11)       |
| A usual day                        | Every signal is within the usual range                   |
| You corrected more than usual, ... | The signal that changed most, and up to two more (FR-30) |

An open tab checks for a new version of the dashboard when you come back to it and reloads itself.

If the server stops answering, the last numbers stay on the screen with a note. A test checks that the interface has no medical words (NFR-18).

## Checks

```bash
npm test
npm run lint     # ESLint, Prettier, TypeScript
npm run build
```
