# Truco Anotador - MVP

Anotador de Truco Argentino con gestión de torneos para tu círculo de amigos en Rosario.

## Estructura del Proyecto

```
truco-anotador/
├── backend/           # FastAPI + SQLAlchemy
│   ├── app/
│   │   ├── main.py    # Entry point
│   │   ├── models.py  # Modelos de BD
│   │   ├── schemas.py # Pydantic schemas
│   │   ├── database.py
│   │   └── routers/
│   │       ├── users.py
│   │       ├── matches.py
│   │       ├── tournaments.py
│   │       └── export.py
│   └── requirements.txt
├── frontend/          # React + Tailwind (próximamente)
└── docker-compose.yml
```

## Endpoints Disponibles

### Usuarios
- `POST /users/` - Crear usuario
- `GET /users/` - Listar usuarios
- `GET /users/{id}` - Obtener usuario

### Partidas
- `POST /matches/` - Crear partida
- `GET /matches/` - Listar partidas
- `GET /matches/{id}` - Detalle de partida
- `PATCH /matches/{id}/score` - Actualizar puntos
- `POST /matches/{id}/hands` - Registrar mano (envido/truco)

### Torneos
- `POST /tournaments/` - Crear torneo (genera bracket automáticamente)
- `GET /tournaments/` - Listar torneos
- `GET /tournaments/{id}/bracket` - Ver bracket
- `POST /tournaments/{id}/start` - Iniciar torneo

### Exportación
- `GET /export/matches/{id}/csv` - Exportar partida a CSV
- `GET /export/users/{id}/history/csv` - Historial de usuario a CSV

## Inicio Rápido

### Con Docker (recomendado)
```bash
cd truco-anotador
docker-compose up -d
```

La API estará en: http://localhost:8000
Docs interactivas: http://localhost:8000/docs

### Sin Docker
```bash
# 1. Crear base de datos PostgreSQL
createdb truco_anotador

# 2. Instalar dependencias
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 3. Configurar .env
cp .env.example .env

# 4. Ejecutar
uvicorn app.main:app --reload
```

## Ejemplo de Uso

### Crear usuarios
```bash
curl -X POST http://localhost:8000/users/ \
  -H "Content-Type: application/json" \
  -d '{"username": "juan", "email": "juan@rosario.com"}'
```

### Crear partida
```bash
curl -X POST http://localhost:8000/matches/ \
  -H "Content-Type: application/json" \
  -d '{
    "target_score": 30,
    "players": [
      {"user_id": 1, "team": "nosotros"},
      {"user_id": 2, "team": "ellos"}
    ]
  }'
```

### Sumar puntos
```bash
curl -X PATCH http://localhost:8000/matches/1/score \
  -H "Content-Type: application/json" \
  -d '{"team": "nosotros", "points": 3}'
```

### Crear torneo (8 jugadores)
```bash
curl -X POST http://localhost:8000/tournaments/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Torneo del Bar",
    "player_ids": [1, 2, 3, 4, 5, 6, 7, 8]
  }'
```

## Análisis con Pandas

```python
import pandas as pd

# Cargar partida exportada
df = pd.read_csv('truco_match_1_20260306.csv')

# Análisis básico
print(df.describe())

# Evolución del score
df[['cumulative_nosotros', 'cumulative_ellos']].plot()

# Distribución de envido ganado
df['envido_winner'].value_counts()
```

## Próximos Pasos

1. Frontend React con Tailwind
2. WebSockets para partidas en tiempo real
3. Estadísticas avanzadas
4. PWA para uso offline