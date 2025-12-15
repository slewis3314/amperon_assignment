run-docker:
	docker-compose up --build

stop-docker:
	docker compose down --volumes