up:
	docker compose up --build

down:
	docker compose down

frontend-build:
	cd frontend && npm run build
