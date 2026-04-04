FROM python:3.9
ENV UNBUFFERED 1

WORKDIR /app

RUN pip install "setuptools<70" wheel

COPY requirements.txt /app/

RUN pip install --no-build-isolation -r requirements.txt

COPY . /app/

EXPOSE 8000

ENTRYPOINT python -m debugpy --listen 0.0.0.0:9087 manage.py runserver 0.0.0.0:8000