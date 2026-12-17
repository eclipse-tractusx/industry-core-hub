<!--
Eclipse Tractus-X - Industry Core Hub

Copyright (c) 2026 LKS Next
Copyright (c) 2025 Contributors to the Eclipse Foundation

See the NOTICE file(s) distributed with this work for additional
information regarding copyright ownership.

This work is made available under the terms of the
Creative Commons Attribution 4.0 International (CC-BY-4.0) license,
which is available at
https://creativecommons.org/licenses/by/4.0/legalcode.

SPDX-License-Identifier: CC-BY-4.0
-->

# Local Deployment with Docker Compose

The [`docker-compose.yml`](docker-compose.yml) in this directory starts the infrastructure the Industry Core Hub needs for local development:

| Service | Container | Port | Purpose |
|---|---|---|---|
| `postgres` | `local_postgres` | `5432` | Metadata databases (`ichub`, `manufacturerichub`) and the Keycloak database |
| `pgadmin` | `local_pgadmin` | `5050` | Web UI to inspect the databases |
| `keycloak-init` | `local_keycloak_init` | - | One-shot job that prepares the `ICHub` realm and its users |
| `keycloak` | `local_keycloak` | `8080` | Identity provider (IAM) for the frontend and backend |

## Prerequisites

- Docker installed on your machine.
- Docker Compose (`docker compose` or `docker-compose`).

## Start the Stack

From this directory:

```bash
docker compose up -d
```

Check that the containers are running:

```bash
docker ps
```

The first start of Keycloak can take about a minute. Follow its logs until the realm import finishes:

```bash
docker logs -f local_keycloak
```

## Default Credentials

> [!WARNING]
> These are development defaults. Change them before exposing any of these services outside your machine.

### Industry Core Hub user (IAM)

The `keycloak-init` job imports the `ICHub` realm with one user. Use it to log in to the Industry Core Hub frontend for the first time:

| Field | Value |
|---|---|
| Realm | `ICHub` |
| Username | `ichub-admin` |
| Password | `changeme` |
| BPN attribute | `BPNL000000000000` |

The user is read from `keycloak.ichubRealm.users` in [`charts/industry-core-hub/values-keycloak.yaml`](../../../charts/industry-core-hub/values-keycloak.yaml), the same values the Helm chart uses. To change the password or add users, edit that file and recreate the stack (see [Reset](#reset)).

### Keycloak administration console

- URL: <http://localhost:8080>
- Username: `admin`
- Password: `admin`

Override them with the `KEYCLOAK_ADMIN` and `KEYCLOAK_ADMIN_PASSWORD` environment variables before running `docker compose up`.

### PostgreSQL

| Field | Value |
|---|---|
| Host | `localhost` |
| Port | `5432` |
| Databases | `ichub`, `manufacturerichub` |
| Username | `user` |
| Password | `password` |

Connect with `psql` (optional):

```bash
psql -h localhost -U user -d ichub
```

### pgAdmin

- URL: <http://localhost:5050>
- Email: `admin@admin.com`
- Password: `admin`

To add the database in pgAdmin, register a server with host `postgres` (the service name inside the Docker network), port `5432`, username `user` and password `password`.

## Reset

The realm is imported only when Keycloak starts with an empty database. To apply changes to the realm users, remove the volumes and start again:

```bash
docker compose down -v
docker compose up -d
```

This deletes all data stored in PostgreSQL.

## NOTICE

This work is licensed under the [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/legalcode).

- SPDX-License-Identifier: CC-BY-4.0
- SPDX-FileCopyrightText: 2026 LKS Next
- SPDX-FileCopyrightText: 2025 Contributors to the Eclipse Foundation
- Source URL: https://github.com/eclipse-tractusx/industry-core-hub
