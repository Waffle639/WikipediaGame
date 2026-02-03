# Wikipedia Game

Un proyecto de Python para interactuar con artículos de Wikipedia.

## Instalación

1. Clona el repositorio:
```bash
git clone <url-del-repositorio>
cd WikipediaGame
```

2. Crea y activa el entorno virtual:
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
```

3. Instala las dependencias (si las hay):
```bash
pip install -r requirements.txt
```

## Uso

Ejecuta el script principal con una URL de Wikipedia:
```bash
python app\scriptear.py <url-de-wikipedia>
```

Ejemplo:
```bash
python app\scriptear.py https://es.wikipedia.org/wiki/El_hobito
```

## Estructura del Proyecto

```
WikipediaGame/
├── app/
│   ├── __init__.py
│   └── scriptear.py
├── .gitignore
└── README.md
```

## Autor

Jofre
