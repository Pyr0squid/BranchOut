# Makefile for Postgres Docker setup (dockerd)

# Default target
.DEFAULT_GOAL := up

# Start container in background (detached)
up:
	docker compose up -d

# Stop container (keep volumes)
down:
	docker compose down

# Reset database (delete volumes and start fresh)
reset:
	docker compose down -v
	docker compose up -d

# Connect to the database interactively
psql:
	docker compose exec db psql -U groupuser -d branch_out

# Apply init.sql manually to a running container
apply-init:
	docker compose exec -T db psql -U groupuser -d branch_out < ./init.sql

# Show help
help:
	@echo "Available make commands:"
	@echo "  up          - Start the Postgres container in detached mode"
	@echo "  down        - Stop the Postgres container"
	@echo "  reset       - Stop container, delete volumes, and start fresh"
	@echo "  psql        - Connect interactively to the Postgres database"
	@echo "  apply-init  - Apply init.sql to the running database manually"
	@echo "  help        - Show this help message"
