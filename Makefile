.PHONY: up down logs build frontend backend

COMPOSE=docker-compose

up:
	$(COMPOSE) up --build

down:
	$(COMPOSE) down

logs:
	$(COMPOSE) logs -f --tail=200

build:
	$(COMPOSE) up --build --no-start

frontend:
	$(COMPOSE) up --build frontend

backend:
	$(COMPOSE) up --build backend

