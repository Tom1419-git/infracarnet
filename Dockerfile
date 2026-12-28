FROM python:3.13-alpine
RUN apk add --no-cache git tzdata \
 && adduser -D -u 1000 carnet \
 && install -d -o carnet -g carnet -m 700 /donnees
COPY infracarnet /app/infracarnet
COPY bin /app/bin
RUN ln -s /app/bin/infracarnet /usr/local/bin/infracarnet
ENV INFRACARNET_DIR=/donnees INFRACARNET_ADRESSE=0.0.0.0 INFRACARNET_PORT=8765
USER carnet
VOLUME /donnees
EXPOSE 8765
HEALTHCHECK --interval=30s --timeout=5s --start-period=5s CMD wget -q -O /dev/null http://127.0.0.1:8765/sante
CMD ["infracarnet", "web", "--init"]
