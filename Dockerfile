FROM python:3.15.2-slim

# 2. Configurar variables para optimizar Python dentro del contenedor
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 3. Definir la carpeta de trabajo interna del contenedor
WORKDIR /code

# 4. Copiar e instalar dependencias primero (aprovecha la caché de capas)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Copiar el código de la API, el motor en src/ y los datos
COPY ./app /code/app
COPY ./src /code/src
COPY ./data /code/data

# 6. Exponer el puerto de FastAPI / Uvicorn
EXPOSE 8000

# 7. Arrancar la aplicación accesible desde fuera del contenedor
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]