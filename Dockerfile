FROM texlive/texlive:latest AS tex_builder
RUN tlmgr install latexmk

FROM pandoc/core:latest AS pandoc_builder

FROM python:3.13.2-alpine

RUN apk add --no-cache bash

RUN apk add texlive-full

WORKDIR /file-conversion-service

COPY --from=pandoc_builder /usr/local/bin/pandoc /usr/local/bin/pandoc
COPY ./requirements.txt /file-conversion-service/requirements.txt

RUN pip install --no-cache-dir --upgrade -r /file-conversion-service/requirements.txt

COPY .env /file-conversion-service/.env
COPY ./app /file-conversion-service/app

EXPOSE 8000

CMD ["fastapi", "run", "app/main.py", "--port", "8000"]
