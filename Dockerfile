FROM python:3.10-slim

WORKDIR /app

RUN apt-get update \
    && apt-get install -y \
       build-essential \
       default-libmysqlclient-dev \
       pkg-config \
       curl \
       unzip \
    && pip install --upgrade pip

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

COPY ./entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

ENTRYPOINT ["/entrypoint.sh"]
