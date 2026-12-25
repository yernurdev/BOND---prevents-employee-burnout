# Backend

One Go service ([ADR-004](../../docs/adr/ADR-004-one-go-service.md)). How to start it: [README](../../README.md#first-start).

## Database

Migrations are in [`db/migrations`](db/migrations) and run when the backend starts. To change the database, add a file with the next number. Do not edit a migration that is already in `main`: databases that have it will not run it again.

With `SEED_TEST_USERS=true` the backend also adds test accounts. The password is public, so keep it `false` on any server with data of real people.

| E-mail | Role | Password |
| :--- | :--- | :--- |
| `employee@bond.test` | employee | `bond-test` |
| `manager@bond.test` | manager | `bond-test` |

## Tests

The database tests create an empty database, run the migrations in it and drop it. Without `TEST_DATABASE_URL` they are skipped.

```bash
export TEST_DATABASE_URL='postgres://USER:PASSWORD@localhost:5432/bond_db'   # values from .env
go test ./...
```
