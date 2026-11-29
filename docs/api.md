# Vôlei+ - API Contract Documentation

**Version:** 0.1.0  
**Base URL:** `http://localhost:8000/api/v1`  
**Authentication:** OAuth2 Password Bearer (JWT)  
**Content-Type:** `application/json`  
**OpenAPI Spec:** [openapi.json](../openapi.json)

---

## Table of Contents

1. [Authentication](#authentication)
2. [Teams (Equipes)](#teams-equipes)
3. [Athletes (Atletas)](#athletes-atletas)
4. [Trainings (Treinos)](#trainings-treinos)
5. [Attendance (Presença)](#attendance-presença)
6. [Evaluations (Avaliações)](#evaluations-avaliações)
7. [Health & Root](#health--root)
8. [Data Models](#data-models)
9. [Error Responses](#error-responses)
10. [Business Rules](#business-rules)

---

## Authentication

All authenticated endpoints require a **Bearer token** in the `Authorization` header:

```
Authorization: Bearer <access_token>
```

### Token Flow

1. **Register** → Creates account, returns user info (no auto-login)
2. **Login** → Returns JWT `access_token` (type: `bearer`)
3. **Use token** in subsequent requests
4. **Logout** → Client-side only (discard token)

### Endpoints

#### POST `/auth/register` — Register Coach (RF-01)

**Description:** Cadastra novo treinador

**Request Body:**
```json
{
  "name": "string (1-150 chars)",
  "email": "string (email format)",
  "password": "string (8-100 chars)"
}
```

**Responses:**
| Status | Description |
|--------|-------------|
| 201 | User created successfully |
| 422 | Validation error |

**Response (201):**
```json
{
  "id": 1,
  "name": "João Silva",
  "email": "joao@test.com",
  "role": "coach",
  "is_active": true,
  "created_at": "2026-01-15T10:30:00Z",
  "updated_at": "2026-01-15T10:30:00Z"
}
```

---

#### POST `/auth/login` — Login & Get Token (RF-02)

**Description:** Login e geração de token JWT

**Request Body:**
```json
{
  "email": "string (email format)",
  "password": "string"
}
```

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | Login successful, returns token |
| 401 | Invalid credentials |
| 422 | Validation error |

**Response (200):**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

---

#### GET `/auth/me` — Get Current User

**Description:** Retorna dados do usuário logado

**Headers:** `Authorization: Bearer <token>`

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | User data |
| 401 | Unauthorized (missing/invalid token) |

**Response (200):** Same as register response.

---

#### POST `/auth/logout` — Logout

**Description:** Logout (client-side: apenas descarta o token)

**Headers:** `Authorization: Bearer <token>`

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | OK (empty response) |

---

## Teams (Equipes)

All endpoints require authentication.

### GET `/teams` — List Teams (RF-06)

**Description:** Lista equipes do treinador

**Headers:** `Authorization: Bearer <token>`

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | Array of teams with athlete count |
| 401 | Unauthorized |

**Response (200):**
```json
[
  {
    "id": 1,
    "name": "Vôlei UFT",
    "category": "adulto",
    "coach_id": 1,
    "is_active": true,
    "created_at": "2026-01-15T10:30:00Z",
    "updated_at": "2026-01-15T10:30:00Z",
    "athletes_count": 12
  }
]
```

---

### POST `/teams` — Create Team (RF-05)

**Description:** Cria nova equipe

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "name": "string (1-150 chars)",
  "category": "string (1-50 chars)"
}
```

**Responses:**
| Status | Description |
|--------|-------------|
| 201 | Team created |
| 422 | Validation error |

**Response (201):**
```json
{
  "id": 1,
  "name": "Vôlei UFT",
  "category": "adulto",
  "coach_id": 1,
  "is_active": true,
  "created_at": "2026-01-15T10:30:00Z",
  "updated_at": "2026-01-15T10:30:00Z"
}
```

---

### GET `/teams/{team_id}` — Get Team

**Description:** Busca equipe por ID

**Headers:** `Authorization: Bearer <token>`

**Path Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| team_id | integer | Yes | Team ID |

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | Team data |
| 404 | Not found (or not owned by coach) |
| 422 | Validation error |

---

### PUT `/teams/{team_id}` — Update Team (RF-05)

**Description:** Atualiza equipe

**Headers:** `Authorization: Bearer <token>`

**Path Parameters:** `team_id` (integer, required)

**Request Body:**
```json
{
  "name": "string (1-150 chars, optional)",
  "category": "string (1-50 chars, optional)",
  "is_active": "boolean (optional)"
}
```

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | Updated team |
| 404 | Not found |
| 422 | Validation error |

---

### DELETE `/teams/{team_id}` — Delete/Inactivate Team (RF-05, RN-06)

**Description:** Exclui ou inativa equipe. **RN-06:** Se a equipe tiver treinos registrados, ela é **inativada** (não excluída) para preservar o histórico.

**Headers:** `Authorization: Bearer <token>`

**Path Parameters:** `team_id` (integer, required)

**Responses:**
| Status | Description |
|--------|-------------|
| 204 | Success (no content) |
| 404 | Not found |
| 422 | Validation error |

---

## Athletes (Atletas)

All endpoints require authentication.

### POST `/athletes` — Create Athlete (RF-07, RF-09, RN-01)

**Description:** Cadastra atleta em uma equipe. **RN-01:** Um atleta pertence a uma equipe por vez (pode ser movido entre equipes do mesmo treinador via update).

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "team_id": 1,
  "name": "string (1-150 chars)",
  "birth_date": "string (date format: YYYY-MM-DD)",
  "position": "string (max 50 chars, optional)"
}
```

**Responses:**
| Status | Description |
|--------|-------------|
| 201 | Athlete created |
| 400/404 | Team not found or not owned by coach |
| 422 | Validation error |

**Response (201):**
```json
{
  "id": 1,
  "team_id": 1,
  "name": "Maria Santos",
  "birth_date": "2000-05-15",
  "position": "ponteiro",
  "is_active": true,
  "created_at": "2026-01-15T10:30:00Z",
  "updated_at": "2026-01-15T10:30:00Z"
}
```

---

### GET `/athletes` — List Athletes (RF-08, RF-10 optional)

**Description:** Lista atletas das equipes do treinador

**Headers:** `Authorization: Bearer <token>`

**Query Parameters:**
| Name | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| team_id | integer | No | - | Filtrar por equipe |
| active_only | boolean | No | true | Apenas atletas ativos |
| search | string | No | - | Buscar por nome |

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | Array of athletes |
| 401 | Unauthorized |
| 422 | Validation error |

**Response (200):**
```json
[
  {
    "id": 1,
    "team_id": 1,
    "name": "Maria Santos",
    "birth_date": "2000-05-15",
    "position": "ponteiro",
    "is_active": true,
    "created_at": "2026-01-15T10:30:00Z",
    "updated_at": "2026-01-15T10:30:00Z"
  }
]
```

---

### GET `/athletes/{athlete_id}` — Get Athlete with Details

**Description:** Busca atleta com detalhes (contagens, percentual de presença)

**Headers:** `Authorization: Bearer <token>`

**Path Parameters:** `athlete_id` (integer, required)

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | Athlete with attendance/evaluation counts and percentage |
| 404 | Not found (or not owned by coach) |
| 422 | Validation error |

**Response (200):**
```json
{
  "id": 1,
  "team_id": 1,
  "name": "Maria Santos",
  "birth_date": "2000-05-15",
  "position": "ponteiro",
  "is_active": true,
  "created_at": "2026-01-15T10:30:00Z",
  "updated_at": "2026-01-15T10:30:00Z",
  "attendances_count": 15,
  "evaluations_count": 3,
  "attendance_percentage": 85.5
}
```

---

### GET `/athletes/{athlete_id}/profile` — Get Athlete Profile (RF-23)

**Description:** Perfil completo do atleta para tela de evolução

**Headers:** `Authorization: Bearer <token>`

**Path Parameters:** `athlete_id` (integer, required)

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | Complete profile with team, attendances, evaluations |
| 404 | Not found |
| 422 | Validation error |

**Response (200):**
```json
{
  "id": 1,
  "team_id": 1,
  "name": "Maria Santos",
  "birth_date": "2000-05-15",
  "position": "ponteiro",
  "is_active": true,
  "created_at": "2026-01-15T10:30:00Z",
  "updated_at": "2026-01-15T10:30:00Z",
  "team": { "id": 1, "name": "Vôlei UFT", ... },
  "attendances": [{ "training_id": 1, "athlete_id": 1, "present": true, ... }],
  "evaluations": [{ "athlete_id": 1, "pass_rating": 4, "serve_rating": 3, ... }]
}
```

---

### PUT `/athletes/{athlete_id}` — Update Athlete (RF-08)

**Description:** Atualiza atleta. **RN-01:** Pode mover atleta para outra equipe do mesmo treinador alterando `team_id`.

**Headers:** `Authorization: Bearer <token>`

**Path Parameters:** `athlete_id` (integer, required)

**Request Body:**
```json
{
  "name": "string (1-150 chars, optional)",
  "birth_date": "string (date, optional)",
  "position": "string (max 50 chars, optional)",
  "is_active": "boolean (optional)",
  "team_id": "integer (optional)"
}
```

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | Updated athlete |
| 404 | Not found |
| 422 | Validation error |

---

### DELETE `/athletes/{athlete_id}` — Deactivate Athlete (RN-05)

**Description:** Inativa atleta. **RN-05:** Atletas inativados mantêm histórico, mas não aparecem na chamada (lista com `active_only=true`).

**Headers:** `Authorization: Bearer <token>`

**Path Parameters:** `athlete_id` (integer, required)

**Responses:**
| Status | Description |
|--------|-------------|
| 204 | Success (athlete marked inactive) |
| 404 | Not found |
| 422 | Validation error |

---

## Trainings (Treinos)

All endpoints require authentication.

### POST `/trainings` — Create Training (RF-12)

**Description:** Registra novo treino

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "team_id": 1,
  "date": "string (date format: YYYY-MM-DD)",
  "theme": "string (1-200 chars)",
  "notes": "string (optional)"
}
```

**Responses:**
| Status | Description |
|--------|-------------|
| 201 | Training created |
| 400/404 | Team not found or not owned by coach |
| 422 | Validation error |

**Response (201):**
```json
{
  "id": 1,
  "team_id": 1,
  "date": "2026-01-20",
  "theme": "Fundamentos de passe",
  "notes": "Foco em recepção",
  "created_at": "2026-01-15T10:30:00Z",
  "updated_at": "2026-01-15T10:30:00Z"
}
```

---

### GET `/trainings` — List Trainings (RF-14)

**Description:** Lista treinos das equipes do treinador em ordem cronológica

**Headers:** `Authorization: Bearer <token>`

**Query Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| team_id | integer | No | Filtrar por equipe |

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | Array of trainings (chronological) |
| 401 | Unauthorized |
| 422 | Validation error |

---

### GET `/trainings/{training_id}` — Get Training with Attendance Summary

**Description:** Busca treino com resumo de presença

**Headers:** `Authorization: Bearer <token>`

**Path Parameters:** `training_id` (integer, required)

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | Training with attendance counts |
| 404 | Not found |
| 422 | Validation error |

**Response (200):**
```json
{
  "id": 1,
  "team_id": 1,
  "date": "2026-01-20",
  "theme": "Fundamentos de passe",
  "notes": "Foco em recepção",
  "created_at": "2026-01-15T10:30:00Z",
  "updated_at": "2026-01-15T10:30:00Z",
  "attendances_count": 12,
  "present_count": 10
}
```

---

### PUT `/trainings/{training_id}` — Update Training (RF-13)

**Description:** Atualiza treino

**Headers:** `Authorization: Bearer <token>`

**Path Parameters:** `training_id` (integer, required)

**Request Body:**
```json
{
  "date": "string (date, optional)",
  "theme": "string (1-200 chars, optional)",
  "notes": "string (optional)"
}
```

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | Updated training |
| 404 | Not found |
| 422 | Validation error |

---

### DELETE `/trainings/{training_id}` — Delete Training (RF-13)

**Description:** Exclui treino

**Headers:** `Authorization: Bearer <token>`

**Path Parameters:** `training_id` (integer, required)

**Responses:**
| Status | Description |
|--------|-------------|
| 204 | Success |
| 404 | Not found |
| 422 | Validation error |

---

## Attendance (Presença)

All endpoints require authentication.

### POST `/attendances` — Register Attendance (RF-15, RN-02)

**Description:** Registra presença de um atleta em um treino. **RN-02:** Um atleta tem no máximo um registro de presença por treino (upsert - atualiza se já existe).

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "training_id": 1,
  "athlete_id": 1,
  "present": true
}
```

**Responses:**
| Status | Description |
|--------|-------------|
| 201 | Attendance registered/updated |
| 400/404 | Training/athlete not found or not owned by coach |
| 422 | Validation error |

**Response (201):**
```json
{
  "id": 1,
  "training_id": 1,
  "athlete_id": 1,
  "present": true,
  "created_at": "2026-01-20T15:30:00Z",
  "updated_at": "2026-01-20T15:30:00Z"
}
```

---

### POST `/attendances/bulk` — Bulk Register Attendance (RF-15, RF-16, RNF-01)

**Description:** Registra presença em lote (chamada) - mobile first. **RN-02:** Upsert para cada atleta.

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "training_id": 1,
  "attendances": [
    { "training_id": 1, "athlete_id": 1, "present": true },
    { "training_id": 1, "athlete_id": 2, "present": false },
    { "training_id": 1, "athlete_id": 3, "present": true }
  ]
}
```

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | Bulk result with counts |
| 400/404 | Training not found or not owned by coach |
| 422 | Validation error |

**Response (200):**
```json
{
  "training_id": 1,
  "saved": 2,
  "updated": 1
}
```

---

### GET `/attendances/training/{training_id}` — List Training Attendances

**Description:** Lista presenças de um treino

**Headers:** `Authorization: Bearer <token>`

**Path Parameters:** `training_id` (integer, required)

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | Array of attendance records |
| 404 | Not found |
| 422 | Validation error |

---

### PUT `/attendances/{training_id}/athletes/{athlete_id}` — Update Attendance (RF-17)

**Description:** Corrige presença já registrada

**Headers:** `Authorization: Bearer <token>`

**Path Parameters:**
| Name | Type | Required | Description |
|------|------|----------|-------------|
| training_id | integer | Yes | Training ID |
| athlete_id | integer | Yes | Athlete ID |

**Request Body:**
```json
{
  "present": false
}
```

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | Updated attendance |
| 404 | Not found |
| 422 | Validation error |

---

### GET `/attendances/athlete/{athlete_id}/stats` — Get Athlete Attendance Stats (RF-18)

**Description:** Estatísticas de presença do atleta - percentual por período

**Headers:** `Authorization: Bearer <token>`

**Path Parameters:** `athlete_id` (integer, required)

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | Attendance statistics |
| 404 | Not found |
| 422 | Validation error |

---

## Evaluations (Avaliações)

All endpoints require authentication.

### POST `/evaluations` — Create Evaluation (RF-19, RN-03)

**Description:** Registra avaliação de fundamentos. **RN-03:** Notas de avaliação seguem escala 1 a 5 (inteiros).

**Headers:** `Authorization: Bearer <token>`

**Request Body:**
```json
{
  "athlete_id": 1,
  "pass_rating": 4,
  "serve_rating": 3,
  "attack_rating": 4,
  "block_rating": 2,
  "defense_rating": 3,
  "notes": "string (optional)"
}
```

**Constraints:** All ratings must be integers between 1 and 5 inclusive.

**Responses:**
| Status | Description |
|--------|-------------|
| 201 | Evaluation created |
| 400/404 | Athlete not found or not owned by coach |
| 422 | Validation error (rating out of range) |

**Response (201):**
```json
{
  "id": 1,
  "athlete_id": 1,
  "evaluator_id": 1,
  "pass_rating": 4,
  "serve_rating": 3,
  "attack_rating": 4,
  "block_rating": 2,
  "defense_rating": 3,
  "notes": "Bom progresso no passe",
  "date": "2026-01-20T15:30:00Z",
  "created_at": "2026-01-20T15:30:00Z",
  "updated_at": "2026-01-20T15:30:00Z"
}
```

---

### GET `/evaluations/athlete/{athlete_id}` — List Athlete Evaluations (RF-21)

**Description:** Lista histórico de avaliações do atleta

**Headers:** `Authorization: Bearer <token>`

**Path Parameters:** `athlete_id` (integer, required)

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | Array of evaluations |
| 404 | Not found |
| 422 | Validation error |

---

### GET `/evaluations/athlete/{athlete_id}/evolution` — Get Athlete Evolution (RF-24)

**Description:** Dados para gráfico de evolução do atleta

**Headers:** `Authorization: Bearer <token>`

**Path Parameters:** `athlete_id` (integer, required)

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | Evolution data for charts |
| 404 | Not found |
| 422 | Validation error |

**Response (200):**
```json
{
  "athlete_id": 1,
  "athlete_name": "Maria Santos",
  "evaluations": [
    {
      "date": "2026-01-20T15:30:00Z",
      "pass_rating": 4,
      "serve_rating": 3,
      "attack_rating": 4,
      "block_rating": 2,
      "defense_rating": 3,
      "average": 3.2
    }
  ],
  "attendance_percentage": 85.5
}
```

---

### PUT `/evaluations/{evaluation_id}` — Update Evaluation (RF-22)

**Description:** Atualiza avaliação

**Headers:** `Authorization: Bearer <token>`

**Path Parameters:** `evaluation_id` (integer, required)

**Request Body:**
```json
{
  "pass_rating": 5,
  "serve_rating": 3,
  "attack_rating": 4,
  "block_rating": 2,
  "defense_rating": 3,
  "notes": "string (optional)"
}
```

**Responses:**
| Status | Description |
|--------|-------------|
| 200 | Updated evaluation |
| 404 | Not found |
| 422 | Validation error (rating out of range) |

---

### DELETE `/evaluations/{evaluation_id}` — Delete Evaluation (RF-22)

**Description:** Exclui avaliação

**Headers:** `Authorization: Bearer <token>`

**Path Parameters:** `evaluation_id` (integer, required)

**Responses:**
| Status | Description |
|--------|-------------|
| 204 | Success |
| 404 | Not found |
| 422 | Validation error |

---

## Health & Root

No authentication required.

### GET `/` — Root

**Description:** Health check / info básica

**Response (200):**
```json
{
  "name": "Vôlei+",
  "version": "0.1.0",
  "status": "running",
  "docs": "/docs"
}
```

---

### GET `/health` — Health Check

**Description:** Health check para monitoramento

**Response (200):**
```json
{
  "status": "healthy"
}
```

---

## Data Models

### UserCreate
| Field | Type | Constraints |
|-------|------|-------------|
| name | string | 1-150 chars |
| email | string | email format |
| password | string | 8-100 chars |

### UserResponse
| Field | Type |
|-------|------|
| id | integer |
| name | string |
| email | string |
| role | string ("coach") |
| is_active | boolean |
| created_at | datetime |
| updated_at | datetime |

### Token
| Field | Type |
|-------|------|
| access_token | string |
| token_type | string ("bearer") |

### TeamCreate / TeamUpdate
| Field | Type | Constraints |
|-------|------|-------------|
| name | string | 1-150 chars |
| category | string | 1-50 chars |
| is_active | boolean | optional (update only) |

### TeamResponse / TeamWithAthletes
| Field | Type |
|-------|------|
| id | integer |
| name | string |
| category | string |
| coach_id | integer |
| is_active | boolean |
| created_at | datetime |
| updated_at | datetime |
| athletes_count | integer (TeamWithAthletes only) |

### AthleteCreate
| Field | Type | Constraints |
|-------|------|-------------|
| team_id | integer | required |
| name | string | 1-150 chars |
| birth_date | string | date (YYYY-MM-DD) |
| position | string | max 50 chars, optional |

### AthleteUpdate
| Field | Type | Constraints |
|-------|------|-------------|
| name | string | 1-150 chars, optional |
| birth_date | string | date, optional |
| position | string | max 50 chars, optional |
| is_active | boolean | optional |
| team_id | integer | optional (RN-01: move between coach's teams) |

### AthleteResponse
| Field | Type |
|-------|------|
| id | integer |
| team_id | integer |
| name | string |
| birth_date | string (date) |
| position | string or null |
| is_active | boolean |
| created_at | datetime |
| updated_at | datetime |

### AthleteWithDetails (extends AthleteResponse)
| Field | Type |
|-------|------|
| attendances_count | integer |
| evaluations_count | integer |
| attendance_percentage | number or null |

### AthleteProfile (extends AthleteResponse)
| Field | Type |
|-------|------|
| team | TeamResponse or null |
| attendances | AttendanceResponse[] |
| evaluations | EvaluationResponse[] |

### TrainingCreate
| Field | Type | Constraints |
|-------|------|-------------|
| team_id | integer | required |
| date | string | date (YYYY-MM-DD) |
| theme | string | 1-200 chars |
| notes | string | optional |

### TrainingUpdate
| Field | Type | Constraints |
|-------|------|-------------|
| date | string | date, optional |
| theme | string | 1-200 chars, optional |
| notes | string | optional |

### TrainingResponse
| Field | Type |
|-------|------|
| id | integer |
| team_id | integer |
| date | string (date) |
| theme | string |
| notes | string or null |
| created_at | datetime |
| updated_at | datetime |

### TrainingWithAttendance (extends TrainingResponse)
| Field | Type |
|-------|------|
| attendances_count | integer |
| present_count | integer |

### AttendanceCreate
| Field | Type | Constraints |
|-------|------|-------------|
| training_id | integer | required |
| athlete_id | integer | required |
| present | boolean | required |

### AttendanceUpdate
| Field | Type | Constraints |
|-------|------|-------------|
| present | boolean | optional |

### AttendanceResponse
| Field | Type |
|-------|------|
| id | integer |
| training_id | integer |
| athlete_id | integer |
| present | boolean |
| created_at | datetime |
| updated_at | datetime |

### AttendanceBulkCreate
| Field | Type | Constraints |
|-------|------|-------------|
| training_id | integer | required |
| attendances | AttendanceCreate[] | required |

### AttendanceBulkResponse
| Field | Type |
|-------|------|
| training_id | integer |
| saved | integer |
| updated | integer |

### EvaluationCreate
| Field | Type | Constraints |
|-------|------|-------------|
| athlete_id | integer | required |
| pass_rating | integer | 1-5 |
| serve_rating | integer | 1-5 |
| attack_rating | integer | 1-5 |
| block_rating | integer | 1-5 |
| defense_rating | integer | 1-5 |
| notes | string | optional |

### EvaluationUpdate
| Field | Type | Constraints |
|-------|------|-------------|
| pass_rating | integer | 1-5, optional |
| serve_rating | integer | 1-5, optional |
| attack_rating | integer | 1-5, optional |
| block_rating | integer | 1-5, optional |
| defense_rating | integer | 1-5, optional |
| notes | string | optional |

### EvaluationResponse
| Field | Type |
|-------|------|
| id | integer |
| athlete_id | integer |
| evaluator_id | integer |
| pass_rating | integer |
| serve_rating | integer |
| attack_rating | integer |
| block_rating | integer |
| defense_rating | integer |
| notes | string or null |
| date | datetime |
| created_at | datetime |
| updated_at | datetime |

### EvaluationSummary (for charts)
| Field | Type |
|-------|------|
| date | datetime |
| pass_rating | integer |
| serve_rating | integer |
| attack_rating | integer |
| block_rating | integer |
| defense_rating | integer |
| average | number |

### AthleteEvolution (RF-24)
| Field | Type |
|-------|------|
| athlete_id | integer |
| athlete_name | string |
| evaluations | EvaluationSummary[] |
| attendance_percentage | number or null |

---

## Error Responses

All endpoints may return these standard error formats:

### 401 Unauthorized
```json
{
  "detail": "Not authenticated"
}
```

### 404 Not Found
```json
{
  "detail": "Recurso não encontrado"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "field_name"],
      "msg": "Field required",
      "type": "missing"
    }
  ]
}
```

### 400 Business Rule Violation
```json
{
  "detail": "Descrição da regra violada (ex: Email já cadastrado)"
}
```

---

## Business Rules Summary

| Code | Rule | Enforced At |
|------|------|-------------|
| **RN-01** | Um atleta pertence a uma equipe por vez. Pode ser movido entre equipes do mesmo treinador via `PUT /athletes/{id}`. | Athlete create/update |
| **RN-02** | Um atleta tem no máximo um registro de presença por treino. `POST /attendances` e `POST /attendances/bulk` fazem **upsert**. | Attendance create/bulk |
| **RN-03** | Notas de avaliação seguem escala 1 a 5 (inteiros). Validação no schema `EvaluationCreate`/`EvaluationUpdate`. | Evaluation create/update |
| **RN-04** | Treinador só acessa suas equipes/atletas/avaliações/treinos. Isolamento por `coach_id` em todas as queries. | All endpoints (auth middleware) |
| **RN-05** | Atletas inativados mantêm histórico, mas não aparecem na chamada (`active_only=true`). `DELETE /athletes/{id}` marca `is_active=false`. | Athlete delete, list with filter |
| **RN-06** | Exclusão de equipe com treinos registrados vira inativação (preserva histórico). `DELETE /teams/{id}` verifica treinos antes. | Team delete |

---

## Frontend Integration Guide

### API Client (frontend/src/services/api.js)

The frontend should use the base URL and include the Authorization header:

```javascript
const API_BASE = '/api/v1';

// After login, store token
localStorage.setItem('token', response.data.access_token);

// For authenticated requests
const headers = {
  'Authorization': `Bearer ${localStorage.getItem('token')}`,
  'Content-Type': 'application/json'
};
```

### Recommended Endpoints by Feature

| Feature | Endpoints |
|---------|-----------|
| **Auth** | `POST /auth/register`, `POST /auth/login`, `GET /auth/me` |
| **Teams** | `GET /teams`, `POST /teams`, `PUT /teams/{id}`, `DELETE /teams/{id}` |
| **Athletes** | `GET /athletes`, `POST /athletes`, `GET /athletes/{id}`, `GET /athletes/{id}/profile`, `PUT /athletes/{id}`, `DELETE /athletes/{id}` |
| **Trainings** | `GET /trainings`, `POST /trainings`, `GET /trainings/{id}`, `PUT /trainings/{id}`, `DELETE /trainings/{id}` |
| **Attendance** | `POST /attendances`, `POST /attendances/bulk`, `GET /attendances/training/{id}`, `PUT /attendances/{training_id}/athletes/{athlete_id}`, `GET /attendances/athlete/{id}/stats` |
| **Evaluations** | `POST /evaluations`, `GET /evaluations/athlete/{id}`, `GET /evaluations/athlete/{id}/evolution`, `PUT /evaluations/{id}`, `DELETE /evaluations/{id}` |

### Mobile-First Considerations (RNF-01)

- **Bulk attendance** (`POST /attendances/bulk`) is optimized for mobile check-in flows
- **Athlete profile** (`GET /athletes/{id}/profile`) returns all data needed for evolution screen in one call
- **Evolution endpoint** (`GET /evaluations/athlete/{id}/evolution`) returns chart-ready data

---

## Development

### Run Locally
```bash
cd src
uvicorn app.main:app --reload --port 8000
```

### Interactive Docs
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### OpenAPI Spec
- JSON: http://localhost:8000/openapi.json
- This file: `docs/openapi.json` (generated from `app.openapi()`)

---

## Version History

| Version | Date | Changes |
|---------|------|---------|
| 0.1.0 | 2026-01-15 | Initial API contract with all M1-M3 endpoints |

---

*Generated from FastAPI OpenAPI schema. For the raw OpenAPI 3.1.0 specification, see [openapi.json](../openapi.json).*
# Contrato da API Vôlei+

**Versão do rascunho:** 0.2 · **Base:** `http://localhost:8000/api/v1`  
**Estado:** alinhado às rotas e schemas da branch `backend`; aguarda aprovação de Flavio e Gustavo antes de ser considerado contrato fechado.

Todas as rotas funcionais exigem `Authorization: Bearer <access_token>`, exceto cadastro e login. Os corpos e respostas usam JSON. Datas são strings ISO 8601 (`YYYY-MM-DD`); timestamps incluem fuso horário.

## Autenticação

| Método e rota         | Entrada                           | Resposta                                               | Observações                                               |
| --------------------- | --------------------------------- | ------------------------------------------------------ | --------------------------------------------------------- |
| `POST /auth/register` | `{ "name", "email", "password" }` | `201` com usuário                                      | Senha com 8–100 caracteres. Cadastro não cria token.      |
| `POST /auth/login`    | `{ "email", "password" }`         | `200` com `{ "access_token", "token_type": "bearer" }` | Token JWT. Credenciais inválidas: `401`.                  |
| `GET /auth/me`        | —                                 | `200` com usuário autenticado                          | Requer bearer token.                                      |
| `POST /auth/logout`   | —                                 | `200` com `{ "message" }`                              | O cliente descarta o token; o servidor não mantém sessão. |

Usuário: `id`, `name`, `email`, `role`, `is_active`, `created_at`, `updated_at`.

## Equipes

| Método e rota             | Entrada                                          | Resposta                                               |
| ------------------------- | ------------------------------------------------ | ------------------------------------------------------ |
| `POST /teams`             | `{ "name", "category" }`                         | `201` equipe criada                                    |
| `GET /teams`              | —                                                | Lista das equipes do treinador, com `athletes_count`   |
| `GET /teams/{team_id}`    | —                                                | Equipe                                                 |
| `PUT /teams/{team_id}`    | Campos opcionais `name`, `category`, `is_active` | Equipe atualizada                                      |
| `DELETE /teams/{team_id}` | —                                                | `204`; exclui ou inativa conforme as regras do serviço |

Equipe: `id`, `name`, `category`, `coach_id`, `is_active`, `created_at`, `updated_at`.

## Atletas

| Método e rota                                     | Entrada                                                                   | Resposta                                                                                           |
| ------------------------------------------------- | ------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| `POST /athletes`                                  | `{ "team_id", "name", "birth_date", "position?" }`                        | `201` atleta criado                                                                                |
| `GET /athletes?team_id=&active_only=true&search=` | Filtros opcionais                                                         | Lista de atletas                                                                                   |
| `GET /athletes/{athlete_id}`                      | —                                                                         | Atleta com contagens e percentual de presença                                                      |
| `GET /athletes/{athlete_id}/profile`              | —                                                                         | Perfil com equipe, presenças e avaliações; a implementação atual ainda retorna essas listas vazias |
| `PUT /athletes/{athlete_id}`                      | Campos opcionais `name`, `birth_date`, `position`, `is_active`, `team_id` | Atleta atualizado                                                                                  |
| `DELETE /athletes/{athlete_id}`                   | —                                                                         | `204`; inativa o atleta e preserva o histórico                                                     |

## Treinos

| Método e rota                     | Entrada                                    | Resposta                      |
| --------------------------------- | ------------------------------------------ | ----------------------------- |
| `POST /trainings`                 | `{ "team_id", "date", "theme", "notes?" }` | `201` treino criado           |
| `GET /trainings?team_id=`         | `team_id` opcional                         | Lista cronológica             |
| `GET /trainings/{training_id}`    | —                                          | Treino com resumo de presença |
| `PUT /trainings/{training_id}`    | Campos opcionais `date`, `theme`, `notes`  | Treino atualizado             |
| `DELETE /trainings/{training_id}` | —                                          | `204`                         |

## Presenças

| Método e rota                                          | Entrada                                                                          | Resposta                                |
| ------------------------------------------------------ | -------------------------------------------------------------------------------- | --------------------------------------- |
| `POST /attendances`                                    | `{ "training_id", "athlete_id", "present" }`                                     | `201` presença criada/atualizada        |
| `POST /attendances/bulk`                               | `{ "training_id", "attendances": [{ "training_id", "athlete_id", "present" }] }` | `{ "training_id", "saved", "updated" }` |
| `GET /attendances/training/{training_id}`              | —                                                                                | Lista de presenças do treino            |
| `PUT /attendances/{training_id}/athletes/{athlete_id}` | `{ "present" }`                                                                  | Presença corrigida                      |
| `GET /attendances/athlete/{athlete_id}/stats`          | —                                                                                | Estatísticas de presença                |

O serviço faz upsert para evitar duplicidade por atleta e treino.

## Avaliações e evolução

| Método e rota                                     | Entrada                                                                                                        | Resposta                                     |
| ------------------------------------------------- | -------------------------------------------------------------------------------------------------------------- | -------------------------------------------- |
| `POST /evaluations`                               | `{ "athlete_id", "pass_rating", "serve_rating", "attack_rating", "block_rating", "defense_rating", "notes?" }` | `201` avaliação criada                       |
| `GET /evaluations/athlete/{athlete_id}`           | —                                                                                                              | Histórico do atleta                          |
| `GET /evaluations/athlete/{athlete_id}/evolution` | —                                                                                                              | Série de avaliações e percentual de presença |
| `PUT /evaluations/{evaluation_id}`                | Campos opcionais de nota e `notes`                                                                             | Avaliação atualizada                         |
| `DELETE /evaluations/{evaluation_id}`             | —                                                                                                              | `204`                                        |

Cada nota deve ser um inteiro de 1 a 5. Avaliação: `id`, `athlete_id`, `evaluator_id`, cinco notas, `notes`, `date`, `created_at`, `updated_at`.

## Erros e validação

| Código | Uso                                                                          |
| ------ | ---------------------------------------------------------------------------- |
| `400`  | Regra de negócio recusou a operação                                          |
| `401`  | Token ausente/inválido ou credenciais inválidas                              |
| `403`  | Perfil sem permissão                                                         |
| `404`  | Registro inexistente ou fora do escopo do treinador                          |
| `422`  | Corpo ou parâmetros inválidos; `detail` contém a lista de campos e mensagens |

Formato comum: `{ "detail": "mensagem" }`. Para validação do FastAPI, `detail` é uma lista com `loc`, `msg` e `type` por campo.

## Pontos a confirmar entre os dois lados

- Aprovar o contrato antes da integração das telas.
- Completar o conteúdo de `/athletes/{athlete_id}/profile` para retornar o histórico real.
- Confirmar se `GET /attendances/athlete/{athlete_id}/stats` terá filtros de período; hoje não recebe parâmetros.
- Confirmar se o logout continuará sendo apenas no cliente.
